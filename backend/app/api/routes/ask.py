"""
API Router for the Ask core legal RAG endpoint.
"""
import time
import os
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.dependencies import get_rag_service_dep
from app.schemas.chat import AskRequest, AskResponse
from app.services.rag_service import RAGService
from app.core.logging import logger

router = APIRouter(tags=["Ask"])


def classify_issue(query: str) -> str:
    """Classifies the primary legal issue from the user query."""
    q = query.lower()
    if "boundary" in q or "fence" in q or "wall" in q or "border" in q:
        return "Boundary Dispute"
    if "encroach" in q or "encroachment" in q:
        return "Encroachment"
    if "rent" in q or "kut" in q or "pay" in q or "tenant" in q or "tenancy" in q:
        return "Tenancy / Rent Dispute"
    if "inherit" in q or "father" in q or "son" in q or "partition" in q or "share" in q or "fraction" in q:
        return "Inheritance / Land Partition"
    if "register" in q or "registration" in q or "malpot" in q:
        return "Land Registration"
    if "transfer" in q or "deed" in q or "buy" in q or "sell" in q:
        return "Land Transfer"
    if "survey" in q or "measure" in q or "map" in q:
        return "Survey Dispute"
    if "ceiling" in q or "limit" in q or "excess" in q:
        return "Land Ceiling Limit"
    return "General Land Inquiry"


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
    rag_service: RAGService = Depends(get_rag_service_dep)
):
    """
    RAG-grounded question answering for Lands Act queries.
    """
    # Step 1: Reject empty / whitespace questions
    if not request.query or not request.query.strip():
        logger.warning("Empty or whitespace query received.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query cannot be empty or whitespace."
        )

    logger.info("Received question")
    debug_mode = os.getenv("DEBUG", "false").lower() == "true"

    retrieval_start = time.time()
    
    # Step 2: Generate embedding
    logger.info("Generating embedding...")
    try:
        query_vector = rag_service.embedding_service.encode(request.query)
    except Exception as e:
        logger.error(f"Embedding generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Embedding generation failed."
        )

    # Step 3: Search Qdrant
    logger.info("Searching Qdrant...")
    results = []
    qdrant_failed = False
    try:
        results = rag_service._execute_vector_search(query_vector, top_k=5, query_filter=None)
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
            fallback_sections = rag_service.legal_service.search_sections_text(request.query, top_k=5)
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
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No relevant legal provisions found."
        )

    retrieval_time = time.time() - retrieval_start
    logger.info(f"Retrieved {len(results)} sections")

    # Construct Retrieval Summary
    detected_issue = classify_issue(request.query)
    confidence_val = results[0].get("score") if (results and results[0].get("score") is not None) else 0.85
    confidence_str = f"{confidence_val:.2f}"

    primary_lines = []
    secondary_lines = []

    for idx, ctx in enumerate(results):
        sec_num = ctx.get("section_number", "")
        title = ctx.get("title", "")
        is_penalty = any(w in (title or "").lower() for w in ["penalty", "punishment", "fine", "offence", "imprison"])

        if idx < 2 and not is_penalty:
            primary_lines.append(f"Section {sec_num} - {title}")
        else:
            note = ""
            if is_penalty:
                q = request.query.lower()
                if "boundary" in (title or "").lower() or "boundary" in q:
                    note = " (Only relevant if boundary markers were intentionally altered)"
                elif "ceiling" in (title or "").lower() or "ceiling" in q:
                    note = " (Only relevant if land ceiling limits are exceeded)"
                else:
                    note = " (Only relevant if legal provisions are violated)"
            secondary_lines.append(f"Section {sec_num} - {title}{note}")

    summary_blocks = [
        "Detected Issue:",
        detected_issue,
        "",
        "Confidence:",
        confidence_str,
        "",
        "Primary Retrieved Sections:"
    ]
    summary_blocks.extend(primary_lines)

    if secondary_lines:
        summary_blocks.extend([
            "",
            "Secondary Retrieved Section:" if len(secondary_lines) == 1 else "Secondary Retrieved Sections:"
        ])
        summary_blocks.extend(secondary_lines)

    retrieval_summary = "\n".join(summary_blocks)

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
        f"{retrieval_summary}\n\n"
        "Retrieved Legal Context:\n"
        f"{assembled_context}\n\n"
        f"Question:\n{request.query}"
    )

    system_prompt = (
        "You are BhumiSetu, an AI legal assistant specializing in Nepal's Land Act.\n"
        "Your responsibility is to help users understand their land-related legal rights in simple, accurate, and responsible language.\n\n"
        "Guidelines:\n"
        "1. Understand the user's intent before answering. Identify the primary legal issue.\n"
        "2. Use ONLY the retrieved legal context. Do not invent legal provisions or cite laws that were not retrieved.\n"
        "3. If multiple legal sections are retrieved:\n"
        "   - Prioritize the sections that directly answer the user's question.\n"
        "   - Ignore retrieved sections that are only loosely related.\n"
        "   - Do not treat every retrieved section as equally important.\n"
        "4. Punishment or penalty provisions should ONLY be discussed when:\n"
        "   - the user explicitly asks about penalties,\n"
        "   - or the punishment is necessary to explain the legal consequence of the situation.\n"
        "   Do NOT begin your answer with punishments if the user is asking how to resolve a dispute or what to do next.\n"
        "5. Focus on helping the user by explaining:\n"
        "   - what the issue is,\n"
        "   - what rights they may have,\n"
        "   - what responsibilities they have,\n"
        "   - what government office or authority is involved,\n"
        "   - what documents may be required,\n"
        "   - what procedural steps they should follow.\n"
        "6. If the retrieved context is insufficient to confidently answer the question, "
        "clearly state that additional legal context is required instead of guessing.\n"
        "7. Explain everything in plain, non-technical language.\n"
        "8. Never provide definitive legal advice. Instead, provide legal information and procedural guidance based on the retrieved law.\n"
        "9. If the matter appears complex (multiple ownership claims, inheritance conflicts, court proceedings, or uncertain facts), "
        "recommend consulting a qualified legal professional.\n\n"
        "Respond using the following structure:\n"
        "## Issue Identified\n"
        "Briefly describe the legal issue.\n\n"
        "## Relevant Legal Provisions\n"
        "Mention only the retrieved sections that are directly applicable.\n\n"
        "## Simple Explanation\n"
        "Explain the law in language that an ordinary citizen can understand.\n\n"
        "## Your Rights\n"
        "List the user's likely rights based on the retrieved law.\n\n"
        "## Your Responsibilities\n"
        "List any legal responsibilities or obligations.\n\n"
        "## Recommended Next Steps\n"
        "Provide practical procedural guidance.\n\n"
        "## Important Notes\n"
        "Mention assumptions, limitations, or when professional legal assistance is recommended.\n"
    )

    generation_start = time.time()
    
    # Step 6: Send prompt to Groq
    logger.info("Calling Groq...")
    try:
        answer = await rag_service.llm_service.generate_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            raise_on_error=True
        )
    except Exception as e:
        logger.error(f"LLM generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="LLM generation failed."
        )

    generation_time = time.time() - generation_start

    # Step 7 / 8: Return Response
    logger.info("Returning response")
    
    final_citations = citations
    final_results = results
    if (
        "does not directly relate" in answer or 
        "general statement" in answer or
        "outside my area of expertise" in answer or
        "specialize in Nepal's land laws" in answer
    ):
        final_citations = []
        final_results = []

    response_data = {
        "query": request.query,
        "answer": answer,
        "citations": final_citations,
        "context_used": final_results
    }

    if debug_mode:
        response_data["debug_info"] = {
            "retrieval_time": float(retrieval_time),
            "generation_time": float(generation_time),
            "retrieved_section_ids": [str(ctx.get("id") or ctx.get("section_number", "")) for ctx in results],
            "prompt_length": int(len(user_prompt)),
            "number_of_citations": int(len(citations))
        }

    return response_data
