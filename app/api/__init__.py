"""
API route handlers
"""

from .ingestion import router as ingestion_router
from .quiz import router as quiz_router
from .student import router as student_router

__all__ = ["ingestion_router", "quiz_router", "student_router"]
