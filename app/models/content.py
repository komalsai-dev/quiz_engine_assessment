"""
SQLAlchemy models for content sources and chunks
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Source(Base):
    """PDF document metadata model"""
    
    __tablename__ = "sources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255), nullable=False)
    grade = Column(Integer, nullable=False)
    subject = Column(String(100), nullable=False)
    topic = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    content_chunks = relationship("ContentChunk", back_populates="source", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Source(id={self.id}, filename={self.filename}, grade={self.grade}, subject={self.subject})>"


class ContentChunk(Base):
    """Processed text segments model"""
    
    __tablename__ = "content_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id = Column(UUID(as_uuid=True), ForeignKey("sources.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text_content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relationships
    source = relationship("Source", back_populates="content_chunks")
    quiz_questions = relationship("QuizQuestion", back_populates="content_chunk", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ContentChunk(id={self.id}, source_id={self.source_id}, index={self.chunk_index})>"
