"""
Pydantic schemas for Chat and RAG endpoints.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the sender: 'user', 'assistant', or 'system'")
    content: str = Field(..., description="Content of the message")


class CitationDetail(BaseModel):
    section_number: str
    title: str
    page_number: int
    score: Optional[float] = None
    legal_category: Optional[str] = None
    original_text: Optional[str] = None


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User question or legal prompt")
    history: Optional[List[ChatMessage]] = Field(default=[], description="Previous conversation history")
    top_k: Optional[int] = Field(default=5, ge=1, le=20, description="Number of legal context sections to retrieve")
    legal_category: Optional[str] = Field(default=None, description="Filter by legal category")
    language: Optional[str] = Field(default="en", description="Response language code ('en' or 'ne')")


class ChatResponse(BaseModel):
    query: str
    answer: str
    citations: List[CitationDetail]
    context_used: List[Dict[str, Any]]
    debug_info: Optional[Dict[str, Any]] = None


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User question or legal prompt")
    history: Optional[List[Dict[str, Any]]] = Field(default=[], description="Previous conversation history")
    top_k: Optional[int] = Field(default=5, ge=1, le=20, description="Number of legal context sections to retrieve")
    legal_category: Optional[str] = Field(default=None, description="Filter by legal category")
    language: Optional[str] = Field(default="en", description="Response language code ('en' or 'ne')")


class AskResponse(BaseModel):
    query: str
    answer: str
    citations: List[CitationDetail]
    context_used: List[Dict[str, Any]]
    debug_info: Optional[Dict[str, Any]] = None
