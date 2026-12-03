"""
Retrieval-Augmented Generation (RAG) Service for MIRA.
Unified pipeline used by both /api/v1/chat/ and /api/v1/ask.
"""
import os
import time
from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from app.core.config import settings
from app.core.constants import LEGAL_CATEGORIES
from app.core.logging import logger
from app.core.prompts import LEGAL_RAG_SYSTEM_PROMPT, OCR_DOCUMENT_ANALYSIS_PROMPT
from app.database.qdrant import get_qdrant_client, is_qdrant_configured
from app.schemas.chat import ChatResponse, CitationDetail
from app.services.embedding_service import get_embedding_service, EmbeddingService
from app.services.llm_service import get_llm_service, LLMService
from app.services.legal_service import get_legal_service


# Master list of valid legal categories for normalization & validation
KNOWN_LEGAL_CATEGORIES = list(dict.fromkeys(LEGAL_CATEGORIES + [
    "Land Inventory, Acquisition & Compensation",
    "Fixation & Remission of Rent",
    "Miscellaneous & Rule Making",
    "Abolition of Jimidari & Land Systems",
    "Compulsory Savings & Debt Provisions",
    "Land Use, Planning & Plotting",
]))

# Phrases indicating the LLM rejected an off-topic / non-land-law query
_OFF_TOPIC_MARKERS = (
    "does not directly relate",
    "general statement",
    "outside my area of expertise",
    "specialize in nepal's land laws",
    "specialize in nepal’s land laws",
)


def classify_issue(query: str) -> str:
    """Classifies the primary legal issue from the user query."""
    q = query.lower()
    if any(w in q for w in ("boundary", "fence", "wall", "border")):
        return "Boundary Dispute"
    if "encroach" in q:
        return "Encroachment"
    if any(w in q for w in ("rent", "kut", "pay", "tenant", "tenancy", "moha", "mohi")):
        return "Tenancy / Rent Dispute"
    if any(w in q for w in ("inherit", "father", "son", "partition", "share", "fraction")):
        return "Inheritance / Land Partition"
    if any(w in q for w in ("register", "registration", "malpot", "lalpurja")):
        return "Land Registration"
    if any(w in q for w in ("transfer", "deed", "buy", "sell")):
        return "Land Transfer"
    if any(w in q for w in ("survey", "measure", "map", "kitta")):
        return "Survey Dispute"
    if any(w in q for w in ("ceiling", "limit", "excess", "hadbandi")):
        return "Land Ceiling Limit"
    return "General Land Inquiry"


def _strip_legacy_language_suffix(query: str) -> tuple[str, Optional[str]]:
    """
    Strips any legacy frontend language suffix from query so vector search embeds only the clean question.
    Returns (clean_query, detected_language_override).
    """
    marker = "(IMPORTANT:"
    if marker in query:
        clean_part, tail = query.split(marker, 1)
        lang_override = "ne" if "nepali" in tail.lower() else None
        return clean_part.strip(), lang_override
    return query.strip(), None


def _normalize_history(history: Optional[List[Any]]) -> List[Dict[str, str]]:
    """Normalizes ChatMessage models or dicts into clean {role, content} dicts."""
    if not history:
        return []
    normalized: List[Dict[str, str]] = []
    for item in history[-10:]:
        if isinstance(item, dict):
            role = item.get("role")
            content = item.get("content")
        else:
            role = getattr(item, "role", None)
            content = getattr(item, "content", None)
        if role in {"user", "assistant"} and isinstance(content, str) and content.strip():
            normalized.append({"role": role, "content": content.strip()})
    return normalized


class RAGService:
    """
    Unified service executing vector search over Qdrant Cloud, context formatting,
    conversation history handling, and Groq LLM answer generation.
    """

    def __init__(
        self,
        qdrant_client: Optional[QdrantClient] = None,
        embedding_service: Optional[EmbeddingService] = None,
        llm_service: Optional[LLMService] = None,
    ):
        self._qdrant_client = qdrant_client
        self.embedding_service = embedding_service or get_embedding_service()
        self.llm_service = llm_service or get_llm_service()
        self.legal_service = get_legal_service()

    @property
    def qdrant_client(self) -> QdrantClient:
        if self._qdrant_client is None:
            self._qdrant_client = get_qdrant_client()
        return self._qdrant_client

    @property
    def collection_name(self) -> str:
        return settings.QDRANT_COLLECTION

    def _validate_legal_category(self, category: Optional[str]) -> Optional[str]:
        """Validates and normalizes category input."""
        if not category:
            return None

        clean_cat = category.strip()
        if not clean_cat or clean_cat.lower() in {"string", "none", "null", "undefined", "default"}:
            return None

        for valid_cat in KNOWN_LEGAL_CATEGORIES:
            if clean_cat.lower() == valid_cat.lower():
                return valid_cat

        for valid_cat in KNOWN_LEGAL_CATEGORIES:
            if clean_cat.lower() in valid_cat.lower() or valid_cat.lower() in clean_cat.lower():
                return valid_cat

        return None

    def _execute_vector_search(
        self,
        query_vector: List[float],
        top_k: int,
        query_filter: Optional[Filter] = None,
    ) -> List[Dict[str, Any]]:
        """Executes dense vector search against the configured Qdrant Cloud collection."""
        hits = []
        if hasattr(self.qdrant_client, "query_points"):
            response = self.qdrant_client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                limit=top_k,
                query_filter=query_filter,
            )
            hits = getattr(response, "points", response)
        elif hasattr(self.qdrant_client, "search"):
            hits = self.qdrant_client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=query_filter,
            )

        results: List[Dict[str, Any]] = []
        for hit in hits:
            payload = dict(getattr(hit, "payload", {}) or {})
            payload["score"] = float(getattr(hit, "score", 0.0))
            results.append(payload)
        return results

    def _fallback_json_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Keyword search over local land_act.json for non-production fallback or empty vector results."""
        fallback_sections = self.legal_service.search_sections_text(query, top_k=top_k)
        results: List[Dict[str, Any]] = []
        for sec in fallback_sections:
            results.append({
                "id": getattr(sec, "id", ""),
                "section_number": getattr(sec, "section_number", ""),
                "title": getattr(sec, "title", ""),
                "page_number": getattr(sec, "page_number", 1),
                "original_text": getattr(sec, "original_text", ""),
                "plain_summary": getattr(sec, "plain_summary", ""),
                "legal_category": getattr(sec, "legal_category", ""),
                "score": 0.85,
            })
        return results

    async def retrieve_context(
        self,
        query: str,
        top_k: int = 5,
        legal_category: Optional[str] = None,
    ) -> tuple[List[Dict[str, Any]], str]:
        """
        Retrieves relevant legal sections from Qdrant Cloud.
        In production, Qdrant Cloud connection/configuration failures raise HTTP 503 rather than
        silently falling back to a local database.
        Returns (results, retrieval_source).
        """
        clean_query, _ = _strip_legacy_language_suffix(query)
        valid_category = self._validate_legal_category(legal_category)
        is_prod = settings.ENVIRONMENT.strip().lower() == "production"

        try:
            query_vector = self.embedding_service.encode(clean_query)
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate query embedding.",
            )

        query_filter = None
        if valid_category:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="legal_category",
                        match=MatchValue(value=valid_category),
                    )
                ]
            )

        results: List[Dict[str, Any]] = []
        retrieval_source = "qdrant_cloud"

        if not is_qdrant_configured() and self._qdrant_client is None:
            if is_prod:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Vector database (Qdrant Cloud) is not configured in production.",
                )
            logger.warning("Qdrant Cloud is not configured; using land_act.json text search in development.")
            results = self._fallback_json_search(clean_query, top_k=top_k)
            return results, "json_fallback"

        try:
            logger.info(f"Searching Qdrant collection '{self.collection_name}'...")
            results = self._execute_vector_search(query_vector, top_k, query_filter)
            if not results and valid_category:
                logger.warning(f"Filter '{valid_category}' yielded 0 hits; retrying unfiltered.")
                results = self._execute_vector_search(query_vector, top_k, query_filter=None)
        except Exception as e:
            logger.error(f"Qdrant Cloud search failed: {e}")
            if is_prod:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"Vector database (Qdrant Cloud) search failed: {e}",
                )
            logger.warning("Falling back to land_act.json text search in non-production environment.")
            results = self._fallback_json_search(clean_query, top_k=top_k)
            retrieval_source = "json_fallback"

        if not results:
            logger.info("Qdrant returned 0 vector matches; checking land_act.json text search.")
            results = self._fallback_json_search(clean_query, top_k=top_k)
            if results:
                retrieval_source = "json_fallback"

        return results, retrieval_source

    def _build_retrieval_summary(self, query: str, results: List[Dict[str, Any]]) -> str:
        """Builds a structured retrieval summary highlighting primary vs secondary/penalty sections."""
        detected_issue = classify_issue(query)
        confidence_val = results[0].get("score") if (results and results[0].get("score") is not None) else 0.0
        confidence_str = f"{confidence_val:.2f}"

        primary_lines = []
        secondary_lines = []
        q_lower = query.lower()

        for idx, ctx in enumerate(results):
            sec_num = ctx.get("section_number", "")
            title = ctx.get("title", "")
            is_penalty = any(w in (title or "").lower() for w in ["penalty", "punishment", "fine", "offence", "imprison"])

            if idx < 2 and not is_penalty:
                primary_lines.append(f"Section {sec_num} - {title}")
            else:
                note = ""
                if is_penalty:
                    if "boundary" in (title or "").lower() or "boundary" in q_lower:
                        note = " (Only relevant if boundary markers were intentionally altered)"
                    elif "ceiling" in (title or "").lower() or "ceiling" in q_lower:
                        note = " (Only relevant if land ceiling limits are exceeded)"
                    else:
                        note = " (Only relevant if legal provisions are violated)"
                secondary_lines.append(f"Section {sec_num} - {title}{note}")

        blocks = [
            f"Detected Issue: {detected_issue}",
            f"Top Match Score: {confidence_str}",
        ]
        if primary_lines:
            blocks.append("Primary Retrieved Sections:")
            blocks.extend(primary_lines)
        if secondary_lines:
            blocks.append(
                "Secondary Retrieved Section:" if len(secondary_lines) == 1 else "Secondary Retrieved Sections:"
            )
            blocks.extend(secondary_lines)

        return "\n".join(blocks)

    async def run_rag_pipeline(
        self,
        query: str,
        history: Optional[List[Any]] = None,
        top_k: int = 5,
        legal_category: Optional[str] = None,
        language: Optional[str] = "en",
    ) -> ChatResponse:
        """
        Single canonical RAG pipeline shared by /api/v1/chat/, /api/v1/ask, and VoiceService.
        """
        if not query or not query.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query cannot be empty or whitespace.",
            )

        clean_query, lang_override = _strip_legacy_language_suffix(query)
        effective_lang = (lang_override or language or "en").strip().lower()
        normalized_history = _normalize_history(history)

        retrieval_start = time.time()
        results, retrieval_source = await self.retrieve_context(
            query=clean_query,
            top_k=top_k,
            legal_category=legal_category,
        )
        retrieval_time = time.time() - retrieval_start

        if not results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No relevant legal provisions found in the knowledge base.",
            )

        logger.info(f"Retrieved {len(results)} legal sections via {retrieval_source}")

        retrieval_summary = self._build_retrieval_summary(clean_query, results)

        context_blocks = []
        citations: List[CitationDetail] = []
        for ctx in results:
            sec_num = ctx.get("section_number", "")
            title = ctx.get("title", "")
            plain_summary = ctx.get("plain_summary", "")
            orig_text = ctx.get("original_text", "")
            page_num = ctx.get("page_number", 1)

            context_blocks.append(
                f"[Section {sec_num}: {title} (Page {page_num})]\n"
                f"Summary: {plain_summary}\n"
                f"Original Text: {orig_text}"
            )

            citations.append(
                CitationDetail(
                    section_number=str(sec_num),
                    title=str(title),
                    page_number=int(page_num or 1),
                    score=ctx.get("score"),
                    legal_category=ctx.get("legal_category"),
                    original_text=(
                        orig_text[:400] + "..." if len(orig_text) > 400 else orig_text
                    ),
                )
            )

        assembled_context = "\n---\n".join(context_blocks)
        language_instruction = (
            "\n\nLanguage Requirement: Respond entirely in Nepali using Devanagari script. "
            "Translate headings and explanations naturally into clear Nepali, while keeping exact statutory section numbers."
            if effective_lang == "ne"
            else "\n\nLanguage Requirement: Respond in clear, plain English."
        )

        user_prompt = (
            f"{retrieval_summary}\n\n"
            f"Retrieved Legal Context:\n{assembled_context}\n\n"
            f"User Question:\n{clean_query}"
            f"{language_instruction}"
        )

        generation_start = time.time()
        try:
            answer = await self.llm_service.generate_response(
                system_prompt=LEGAL_RAG_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                raise_on_error=True,
                history=normalized_history,
                temperature=0.2,
                max_tokens=1200,
            )
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"LLM generation failed: {str(e)}",
            )
        generation_time = time.time() - generation_start

        answer_lower = answer.lower()
        final_citations = citations
        final_results = results
        if any(marker in answer_lower for marker in _OFF_TOPIC_MARKERS):
            final_citations = []
            final_results = []

        debug_mode = os.getenv("DEBUG", "false").lower() == "true"
        debug_info: Optional[Dict[str, Any]] = {
            "groq_used": True,
            "fallback_used": False,
            "model": self.llm_service.model,
            "retrieval_source": retrieval_source,
        }
        if debug_mode:
            debug_info.update({
                "retrieval_time": float(retrieval_time),
                "generation_time": float(generation_time),
                "retrieved_section_ids": [str(ctx.get("id") or ctx.get("section_number", "")) for ctx in results],
                "prompt_length": int(len(user_prompt)),
                "number_of_citations": int(len(final_citations)),
            })

        return ChatResponse(
            query=clean_query,
            answer=answer,
            citations=final_citations,
            context_used=final_results,
            debug_info=debug_info,
        )

    async def answer_query(
        self,
        query: str,
        top_k: int = 5,
        legal_category: Optional[str] = None,
        history: Optional[List[Any]] = None,
        language: Optional[str] = "en",
    ) -> ChatResponse:
        """Executes the unified RAG workflow."""
        return await self.run_rag_pipeline(
            query=query,
            history=history,
            top_k=top_k,
            legal_category=legal_category,
            language=language,
        )

    async def ask_query(
        self,
        query: str,
        history: Optional[List[Dict[str, Any]]] = None,
        top_k: int = 5,
        legal_category: Optional[str] = None,
        language: Optional[str] = "en",
    ) -> ChatResponse:
        """Alias executing the same unified RAG workflow."""
        return await self.run_rag_pipeline(
            query=query,
            history=history,
            top_k=top_k,
            legal_category=legal_category,
            language=language,
        )

    async def analyze_ocr_document(self, extracted_text: str) -> str:
        """
        Executes Module 1: OCR Legal Document Analysis.
        Analyzes raw text, detects language, highlights rights/responsibilities,
        and cites relevant Articles of the Constitution of Nepal.
        """
        land_keywords = [
            "land", "ceiling", "tenancy", "moha", "kitta", "lalpurja",
            "malpot", "plot", "कित्ता", "जग्गा", "भूमि"
        ]
        t_lower = extracted_text.lower()
        concerns_land = any(w in t_lower for w in land_keywords)

        system_prompt = OCR_DOCUMENT_ANALYSIS_PROMPT
        if concerns_land:
            try:
                retrieved, _ = await self.retrieve_context(query=extracted_text[:1000], top_k=2)
                context_hint = "\n".join(
                    [f"Section {c.get('section_number')}: {c.get('title')}\n{c.get('plain_summary')}" for c in retrieved]
                )
                user_prompt = (
                    f"Uploaded Document Text:\n{extracted_text}\n\n"
                    f"Additional Land Context Hint:\n{context_hint}"
                )
            except Exception:
                user_prompt = f"Uploaded Document Text:\n{extracted_text}"
        else:
            user_prompt = f"Uploaded Document Text:\n{extracted_text}"

        try:
            logger.info("Calling Groq for OCR Document Analysis...")
            if not self.llm_service.api_key:
                raise RuntimeError("GROQ_API_KEY is not set.")
            answer = await self.llm_service.generate_response(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                raise_on_error=True,
            )
        except Exception as e:
            logger.error(f"OCR Document Analysis failed: {e}")
            answer = self.llm_service._synthesize_fallback_ocr(extracted_text, concerns_land)

        return answer


def get_rag_service() -> RAGService:
    """Factory dependency for RAGService."""
    return RAGService()
