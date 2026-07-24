"""
Retrieval-Augmented Generation (RAG) Service for BhumiSetu.
"""
import json
from typing import List, Dict, Any, Optional
from fastapi import HTTPException
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from app.core.config import settings
from app.core.constants import COLLECTION_NAME, SIMILARITY_THRESHOLD, LEGAL_CATEGORIES
from app.core.logging import logger
from app.core.prompts import LEGAL_RAG_SYSTEM_PROMPT, OCR_DOCUMENT_ANALYSIS_PROMPT
from app.database.qdrant import get_qdrant_client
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


class RAGService:
    """
    Service executing vector search over Qdrant, context formatting, and LLM answer generation.
    """

    def __init__(
        self,
        qdrant_client: Optional[QdrantClient] = None,
        embedding_service: Optional[EmbeddingService] = None,
        llm_service: Optional[LLMService] = None
    ):
        self.qdrant_client = qdrant_client or get_qdrant_client()
        self.embedding_service = embedding_service or get_embedding_service()
        self.llm_service = llm_service or get_llm_service()
        self.legal_service = get_legal_service()

    def _validate_legal_category(self, category: Optional[str]) -> Optional[str]:
        """
        Validates and normalizes category input.
        Ignores Swagger placeholders ('string'), empty strings, and unknown categories.

        Args:
            category: Raw category string input.

        Returns:
            Optional[str]: Validated canonical category string, or None if invalid/empty/placeholder.
        """
        if not category:
            return None

        clean_cat = category.strip()
        if not clean_cat or clean_cat.lower() in {"string", "none", "null", "undefined", "default"}:
            return None

        # 1. Exact case-insensitive match
        for valid_cat in KNOWN_LEGAL_CATEGORIES:
            if clean_cat.lower() == valid_cat.lower():
                return valid_cat

        # 2. Substring/partial match (e.g. "Tenancy Rights" -> "Tenancy Rights & Protection")
        for valid_cat in KNOWN_LEGAL_CATEGORIES:
            if clean_cat.lower() in valid_cat.lower() or valid_cat.lower() in clean_cat.lower():
                return valid_cat

        return None

    def _execute_vector_search(
        self,
        query_vector: List[float],
        top_k: int,
        query_filter: Optional[Filter] = None
    ) -> List[Dict[str, Any]]:
        """
        Executes vector search against Qdrant collection using query_points or search methods.

        Args:
            query_vector: Dense embedding vector.
            top_k: Max results limit.
            query_filter: Optional Qdrant Filter object.

        Returns:
            List[Dict[str, Any]]: Retrieved payloads with similarity score.
        """
        hits = []
        if hasattr(self.qdrant_client, "query_points"):
            response = self.qdrant_client.query_points(
                collection_name=COLLECTION_NAME,
                query=query_vector,
                limit=top_k,
                query_filter=query_filter
            )
            hits = getattr(response, "points", response)
        elif hasattr(self.qdrant_client, "search"):
            hits = self.qdrant_client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_vector,
                limit=top_k,
                query_filter=query_filter
            )

        results = []
        for hit in hits:
            payload = getattr(hit, "payload", {}) or {}
            payload["score"] = float(getattr(hit, "score", 0.0))
            results.append(payload)

        return results

    async def retrieve_context(
        self,
        query: str,
        top_k: int = 5,
        legal_category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieves relevant legal sections from Qdrant using dense vector embedding similarity.
        Includes validation, optional category filtering, and automatic fallback search.

        Args:
            query: User's search query string.
            top_k: Maximum number of contexts to retrieve.
            legal_category: Optional category filter.

        Returns:
            List[Dict[str, Any]]: Relevant payload objects with similarity scores.
        """
        logger.info(f"Searching collection '{COLLECTION_NAME}'")

        valid_category = self._validate_legal_category(legal_category)
        if valid_category:
            logger.info(f"Category filter: {valid_category}")
        else:
            logger.info("Category filter ignored")

        query_vector = self.embedding_service.encode(query)
        results = []

        try:
            # 1. Primary search (with valid category filter if provided)
            query_filter = None
            if valid_category:
                query_filter = Filter(
                    must=[
                        FieldCondition(
                            key="legal_category",
                            match=MatchValue(value=valid_category)
                        )
                    ]
                )

            results = self._execute_vector_search(query_vector, top_k, query_filter)

            # 2. Automatic Fallback: If filtered search yields 0 results, retry without filter
            if not results and valid_category:
                logger.warning(f"Filter returned 0 results for '{valid_category}'. Retrying without category filter...")
                results = self._execute_vector_search(query_vector, top_k, query_filter=None)
                if results:
                    logger.info(f"Retrieved {len(results)} sections after fallback")

        except Exception as e:
            logger.warning(
                f"Qdrant vector search encountered error ({e}). Falling back to JSON text search."
            )
            fallback_sections = self.legal_service.search_sections_text(query, top_k=top_k)
            for sec in fallback_sections:
                results.append({
                    "id": getattr(sec, "id", ""),
                    "section_number": getattr(sec, "section_number", ""),
                    "title": getattr(sec, "title", ""),
                    "page_number": getattr(sec, "page_number", 1),
                    "original_text": getattr(sec, "original_text", ""),
                    "plain_summary": getattr(sec, "plain_summary", ""),
                    "legal_category": getattr(sec, "legal_category", ""),
                    "score": 0.85
                })

        logger.info(f"Retrieved {len(results)} sections")
        return results

    async def answer_query(
        self,
        query: str,
        top_k: int = 5,
        legal_category: Optional[str] = None
    ) -> ChatResponse:
        """
        Executes full RAG workflow: retrieval, context assembly, LLM synthesis, citation extraction.

        Args:
            query: User question.
            top_k: Number of sections to retrieve.
            legal_category: Optional category filter.

        Returns:
            ChatResponse: Complete response with answer, citations, and context metadata.
        """
        logger.info("Retrieving legal sections...")
        contexts = await self.retrieve_context(
            query=query,
            top_k=top_k,
            legal_category=legal_category
        )
        logger.info(f"Retrieved {len(contexts)} legal sections")

        # Debug: Print retrieved contexts using logger
        logger.info(
            "Retrieved Context:\n%s",
            json.dumps(contexts, indent=2, ensure_ascii=False)
        )

        # Build context string for LLM prompt
        logger.info("Building Gemini prompt")
        context_str_list = []
        citations: List[CitationDetail] = []

        for ctx in contexts:
            sec_num = ctx.get("section_number", "")
            title = ctx.get("title", "")
            summary = ctx.get("plain_summary", "")
            orig_text = ctx.get("original_text", "")
            page_num = ctx.get("page_number", 1)

            context_str_list.append(
                f"[Section {sec_num}: {title} (Page {page_num})]\n"
                f"Summary: {summary}\n"
                f"Original Text: {orig_text}\n"
            )

            citations.append(
                CitationDetail(
                    section_number=str(sec_num),
                    title=str(title),
                    page_number=int(page_num),
                    score=ctx.get("score"),
                    legal_category=ctx.get("legal_category"),
                    original_text=(
                        orig_text[:250] + "..."
                        if len(orig_text) > 250
                        else orig_text
                    ),
                )
            )

        assembled_context = (
            "\n---\n".join(context_str_list)
            if context_str_list
            else "No matching legal sections found in database."
        )

        user_prompt = (
            f"Question:\n{query}\n\n"
            f"Retrieved Legal Context:\n{assembled_context}"
        )

        debug_info = None
        import time
        start_time = time.time()
        try:
            logger.info("Calling Groq API")
            if not self.llm_service.api_key:
                raise RuntimeError("GROQ_API_KEY is not set.")
            answer = await self.llm_service.generate_response(
                system_prompt=LEGAL_RAG_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                raise_on_error=True
            )
            latency_ms = int((time.time() - start_time) * 1000)
            logger.info("Groq response received successfully")
            logger.info("Provider: Groq")
            logger.info(f"Model: {self.llm_service.model}")
            logger.info(f"Latency: {latency_ms}ms")
            logger.info("HTTP Status: 200")
            logger.info("Fallback: No")
            
            debug_info = {
                "groq_used": True,
                "fallback_used": False
            }
        except Exception as e:
            import traceback
            logger.error("Groq API call failed")
            logger.error(traceback.format_exc())
            logger.warning("Using fallback synthesizer.")
            
            debug_info = {
                "groq_used": False,
                "fallback_used": True,
                "error": str(e)
            }
            answer = self.llm_service._synthesize_fallback(LEGAL_RAG_SYSTEM_PROMPT, user_prompt)

        # Correctly indented Citations debug print block
        print("\n========== CITATIONS ==========")
        print(json.dumps(
            [citation.model_dump() for citation in citations],
            indent=2,
            ensure_ascii=False
        ))
        print("================================\n")

        # If the generated answer indicates the query is unrelated, clear citations
        final_citations = citations
        final_contexts = contexts
        
        q_lower = query.lower()
        is_related = any(w in q_lower for w in ["ceiling", "limit", "rent", "kut", "tenant", "tenancy", "dispute", "guthi", "lalpurja", "malpot", "land", "reform", "deed", "ownership", "prop", "inherit", "share", "survey"])
        
        if (
            not is_related or
            "does not directly relate" in answer or
            "general statement" in answer or
            "outside my area of expertise" in answer or
            "specialize in Nepal's land laws" in answer
        ):
            final_citations = []
            final_contexts = []

        return ChatResponse(
            query=query,
            answer=answer,
            citations=final_citations,
            context_used=final_contexts,
            debug_info=debug_info,
        )

    async def ask_query(
        self,
        query: str,
        history: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Executes the specialized ask RAG pipeline with step-by-step logging and fallback.
        """
        # Step 1: Log Received question
        logger.info("Received question")

        # Step 2: Generate embedding
        logger.info("Generating embedding...")
        try:
            query_vector = self.embedding_service.encode(query)
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise HTTPException(
                status_code=500,
                detail="Embedding generation failed."
            )

        # Step 3: Search Qdrant
        logger.info("Searching Qdrant...")
        results = []
        qdrant_failed = False
        try:
            results = self._execute_vector_search(query_vector, top_k=5, query_filter=None)
        except Exception as e:
            logger.error(f"Qdrant vector search failed: {e}")
            qdrant_failed = True

        # Step 4: Fallback search if zero vector matches or Qdrant failed
        if not results or qdrant_failed:
            if qdrant_failed:
                logger.info("Attempting fallback text search...")
            else:
                logger.warning("No vector matches found")
                logger.info("Attempting fallback text search...")
            
            try:
                fallback_sections = self.legal_service.search_sections_text(query, top_k=5)
                results = []
                for sec in fallback_sections:
                    results.append({
                        "id": getattr(sec, "id", ""),
                        "section_number": getattr(sec, "section_number", ""),
                        "title": getattr(sec, "title", ""),
                        "page_number": getattr(sec, "page_number", 1),
                        "original_text": getattr(sec, "original_text", ""),
                        "plain_summary": getattr(sec, "plain_summary", ""),
                        "legal_category": getattr(sec, "legal_category", ""),
                        "score": 0.85
                    })
            except Exception as e:
                logger.error(f"Fallback text search failed: {e}")

        # Check if no legal sections exist
        if not results:
            logger.warning("No legal sections found in both vector and text searches.")
            raise HTTPException(
                status_code=404,
                detail="No relevant legal provisions found."
            )

        logger.info(f"Retrieved {len(results)} sections")

        # Step 5: Construct RAG prompt
        logger.info("Building prompt...")
        context_blocks = []
        citations = []
        for ctx in results:
            sec_num = ctx.get("section_number", "")
            title = ctx.get("title", "")
            orig_text = ctx.get("original_text", "")
            page_num = ctx.get("page_number", 1)

            context_blocks.append(
                f"Context\n"
                f"Section Number: {sec_num}\n"
                f"Title: {title}\n"
                f"Original Text: {orig_text}"
            )

            citations.append({
                "section_number": str(sec_num),
                "title": str(title),
                "page_number": int(page_num),
                "score": ctx.get("score"),
                "legal_category": ctx.get("legal_category"),
                "original_text": orig_text
            })

        assembled_context = "\n---\n".join(context_blocks)

        user_prompt = (
            "Context\n"
            f"{assembled_context}\n\n"
            "Question\n"
            f"{query}\n\n"
            "Instructions\n"
            "Explain in simple language.\n"
            "Identify:\n"
            "• Rights\n"
            "• Responsibilities\n"
            "• Relevant authority\n"
            "• Recommended next step\n\n"
            "Never invent laws.\n"
            "Only answer using the provided context.\n"
            "If context is insufficient,\n"
            "explicitly state that."
        )

        # Step 6: Send to Gemini
        logger.info("Calling Gemini...")
        try:
            answer = await self.llm_service.generate_response(
                system_prompt=LEGAL_RAG_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                raise_on_error=True
            )
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise HTTPException(
                status_code=500,
                detail="LLM generation failed."
            )

        # Step 7 / 8: Format output
        logger.info("Returning response")
        return {
            "query": query,
            "answer": answer,
            "citations": citations,
            "context_used": results,
            "prompt_length": len(user_prompt),
            "retrieved_section_ids": [str(ctx.get("id") or ctx.get("section_number", "")) for ctx in results]
        }


    async def analyze_ocr_document(self, extracted_text: str) -> str:
        """
        Executes Module 1: OCR Legal Document Analysis.
        Analyzes raw text, detects language, highlights rights/responsibilities,
        and cites relevant Articles of the Constitution of Nepal.
        """
        land_keywords = ["land", "ceiling", "tenancy", "moha", "kitta", "lalpurja", "malpot", "plot", "कित्ता", "जग्गा", "भूमि"]
        t_lower = extracted_text.lower()
        concerns_land = any(w in t_lower for w in land_keywords)

        system_prompt = OCR_DOCUMENT_ANALYSIS_PROMPT
        if concerns_land:
            try:
                retrieved = await self.retrieve_context(query=extracted_text, top_k=2)
                context_hint = "\n".join([f"Section {c.get('section_number')}: {c.get('title')}\n{c.get('plain_summary')}" for c in retrieved])
                user_prompt = (
                    f"Uploaded Document Text:\n{extracted_text}\n\n"
                    f"Additional Land Context Hint:\n{context_hint}"
                )
            except Exception:
                user_prompt = f"Uploaded Document Text:\n{extracted_text}"
        else:
            user_prompt = f"Uploaded Document Text:\n{extracted_text}"

        try:
            logger.info("Calling Groq/Gemini for OCR Document Analysis...")
            if not self.llm_service.api_key:
                raise RuntimeError("GROQ_API_KEY is not set.")
            answer = await self.llm_service.generate_response(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                raise_on_error=True
            )
        except Exception as e:
            logger.error(f"OCR Document Analysis failed: {e}")
            answer = self.llm_service._synthesize_fallback_ocr(extracted_text, concerns_land)

        return answer


def get_rag_service() -> RAGService:
    """Factory dependency for RAGService."""
    return RAGService()