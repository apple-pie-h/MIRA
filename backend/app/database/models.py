"""
SQLAlchemy database models for persistence (query history, upload logs, user feedback).
"""

import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class QueryLog(Base):
    """
    Model for recording user queries and system answers.
    """

    __tablename__ = "query_logs"

    id = Column(String(36), primary_key=True)
    query = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    legal_category = Column(String(100), nullable=True)
    citations = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class DocumentUpload(Base):
    """
    Model for uploaded document records.
    """

    __tablename__ = "document_uploads"

    id = Column(String(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    extracted_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
