"""
SQLAlchemy models for quiz questions
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.database import Base
import enum


class QuestionType(enum.Enum):
    MCQ = "MCQ"
    TRUE_FALSE = "TRUE_FALSE"
    FILL_BLANK = "FILL_BLANK"


class DifficultyLevel(enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuizQuestion(Base):
    """Generated quiz questions model"""
    
    __tablename__ = "quiz_questions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chunk_id = Column(UUID(as_uuid=True), ForeignKey("content_chunks.id", ondelete="CASCADE"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    options = Column(JSONB)  # For MCQ questions
    correct_answer = Column(Text, nullable=False)
    difficulty = Column(Enum(DifficultyLevel), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relationships
    content_chunk = relationship("ContentChunk", back_populates="quiz_questions")
    student_answers = relationship("StudentAnswer", back_populates="question", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<QuizQuestion(id={self.id}, type={self.question_type.value}, difficulty={self.difficulty.value})>"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": str(self.id),
            "chunk_id": str(self.chunk_id),
            "question_text": self.question_text,
            "question_type": self.question_type.value,
            "options": self.options,
            "correct_answer": self.correct_answer,
            "difficulty": self.difficulty.value,
            "created_at": self.created_at.isoformat()
        }
