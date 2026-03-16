"""
SQLAlchemy models for students and their progress
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Boolean, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Student(Base):
    """Student profile model"""
    
    __tablename__ = "students"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    current_difficulty_level = Column(Integer, default=1)  # 1=easy, 2=medium, 3=hard
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student_answers = relationship("StudentAnswer", back_populates="student", cascade="all, delete-orphan")
    student_progress = relationship("StudentProgress", back_populates="student", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Student(id={self.id}, name={self.name}, difficulty={self.current_difficulty_level})>"


class StudentAnswer(Base):
    """Student answer tracking model"""
    
    __tablename__ = "student_answers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(UUID(as_uuid=True), ForeignKey("quiz_questions.id", ondelete="CASCADE"), nullable=False)
    selected_answer = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="student_answers")
    question = relationship("QuizQuestion", back_populates="student_answers")
    
    def __repr__(self):
        return f"<StudentAnswer(student_id={self.student_id}, correct={self.is_correct})>"


class StudentProgress(Base):
    """Student adaptive learning progress model"""
    
    __tablename__ = "student_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    subject = Column(String(100), nullable=False)
    topic = Column(String(100), nullable=False)
    difficulty_level = Column(Integer, nullable=False)  # 1=easy, 2=medium, 3=hard
    performance_score = Column(Numeric(3, 2), default=0.0)  # 0.00 to 1.00
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="student_progress")
    
    def __repr__(self):
        return f"<StudentProgress(student_id={self.student_id}, subject={self.subject}, score={self.performance_score})>"
