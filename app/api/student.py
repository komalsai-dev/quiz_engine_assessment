"""
API routes for student management and answer submission
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.database import get_supabase
from app.models.student import Student, StudentAnswer, StudentProgress
from app.models.quiz import QuizQuestion
from supabase import Client

router = APIRouter()


class StudentCreate(BaseModel):
    name: str


class AnswerSubmission(BaseModel):
    student_id: str
    question_id: str
    selected_answer: str


@router.post("/students")
async def create_student(student: StudentCreate, supabase: Client = Depends(get_supabase)):
    """Create a new student profile"""
    
    try:
        # Use Supabase client instead of SQLAlchemy
        response = supabase.table('students').insert({
            "name": student.name,
            "current_difficulty_level": 1
        }).execute()
        
        if response.data:
            return {
                "id": response.data[0]["id"],
                "name": response.data[0]["name"],
                "current_difficulty_level": response.data[0]["current_difficulty_level"],
                "created_at": response.data[0]["created_at"]
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to create student: No data returned")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create student: {str(e)}")


@router.get("/students")
async def get_students(supabase: Client = Depends(get_supabase)):
    """Get all students"""
    
    try:
        response = supabase.table('students').select("*").execute()
        
        if response.data:
            return {
                "students": response.data
            }
        else:
            return {"students": []}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get students: {str(e)}")


@router.get("/students/{student_id}")
async def get_student(student_id: str, supabase: Client = Depends(get_supabase)):
    """Get a specific student by ID"""
    
    try:
        response = supabase.table('students').select("*").eq("id", student_id).execute()
        
        if response.data and len(response.data) > 0:
            return response.data[0]
        else:
            raise HTTPException(status_code=404, detail="Student not found")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get student: {str(e)}")


@router.post("/submit-answer")
async def submit_answer(answer: AnswerSubmission, supabase: Client = Depends(get_supabase)):
    """
    Submit a student answer and update adaptive difficulty
    """
    
    try:
        # Validate question exists
        question_response = supabase.table('quiz_questions').select("*").eq("id", answer.question_id).execute()
        
        if not question_response.data:
            raise HTTPException(status_code=404, detail="Question not found")
        
        question = question_response.data[0]
        
        # Check if answer is correct
        is_correct = answer.selected_answer.strip().lower() == question["correct_answer"].strip().lower()
        
        # Record the answer
        answer_response = supabase.table('student_answers').insert({
            "student_id": answer.student_id,
            "question_id": answer.question_id,
            "selected_answer": answer.selected_answer,
            "is_correct": is_correct
        }).execute()
        
        # TODO: Implement adaptive difficulty logic
        # For now, just return the answer result
        
        return {
            "answer_id": answer_response.data[0]["id"] if answer_response.data else None,
            "student_id": answer.student_id,
            "question_id": answer.question_id,
            "selected_answer": answer.selected_answer,
            "is_correct": is_correct,
            "correct_answer": question["correct_answer"],
            "timestamp": answer_response.data[0]["timestamp"] if answer_response.data else None,
            "message": "Answer submitted successfully" + (" - Correct!" if is_correct else " - Incorrect")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit answer: {str(e)}")


@router.get("/students/{student_id}/progress")
async def get_student_progress(student_id: str, supabase: Client = Depends(get_supabase)):
    """Get student progress and performance metrics"""
    
    try:
        # Get student's answers
        answers_response = supabase.table('student_answers').select("*").eq("student_id", student_id).execute()
        
        # Calculate basic stats
        total_answers = len(answers_response.data) if answers_response.data else 0
        correct_answers = sum(1 for answer in (answers_response.data or []) if answer.get("is_correct", False))
        accuracy = correct_answers / total_answers if total_answers > 0 else 0
        
        # Get progress records
        progress_response = supabase.table('student_progress').select("*").eq("student_id", student_id).execute()
        
        return {
            "student_id": student_id,
            "performance": {
                "total_answers": total_answers,
                "correct_answers": correct_answers,
                "accuracy": round(accuracy * 100, 2)
            },
            "progress_by_subject": [
                {
                    "subject": record["subject"],
                    "topic": record["topic"],
                    "difficulty_level": record["difficulty_level"],
                    "performance_score": float(record["performance_score"])
                }
                for record in (progress_response.data or [])
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get progress: {str(e)}")


@router.get("/students/{student_id}/answers")
async def get_student_answers(
    student_id: str,
    limit: int = 20,
    supabase: Client = Depends(get_supabase)
):
    """Get student's answer history"""
    
    try:
        answers_response = supabase.table('student_answers').select("*").eq("student_id", student_id).order("timestamp", desc=True).limit(limit).execute()
        
        return {
            "student_id": student_id,
            "total_answers": len(answers_response.data) if answers_response.data else 0,
            "answers": [
                {
                    "answer_id": answer.get("id"),
                    "question_id": answer.get("question_id"),
                    "selected_answer": answer.get("selected_answer"),
                    "is_correct": answer.get("is_correct"),
                    "timestamp": answer.get("timestamp")
                }
                for answer in (answers_response.data or [])
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get answers: {str(e)}")
