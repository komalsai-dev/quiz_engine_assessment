"""
API routes for quiz generation and retrieval
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
import json
import uuid
from datetime import datetime
import google.generativeai as genai

from app.database import get_supabase
from app.models.quiz import QuizQuestion, QuestionType, DifficultyLevel
from app.models.content import Source, ContentChunk
from supabase import Client
from app.config import settings

router = APIRouter()

# Initialize Gemini client
if hasattr(settings, 'GEMINI_API_KEY') and settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('models/gemini-2.5-flash')
else:
    gemini_model = None


@router.get("/health")
async def health_check():
    """Simple health check to verify router is working"""
    return {"status": "healthy", "router": "quiz"}


def generate_quiz_prompt(content: str, question_count: int, difficulty: str = None, grade: int = None) -> str:
    """Generate prompt for LLM to create quiz questions"""
    
    difficulty_map = {
        "easy": "simple, straightforward questions",
        "medium": "moderately challenging questions", 
        "hard": "challenging questions that require deeper understanding"
    }
    
    difficulty_desc = difficulty_map.get(difficulty, "appropriate difficulty questions")
    
    prompt = f"""
Based on the following educational content, generate exactly {question_count} quiz questions.
The content is for Grade {grade if grade else 'elementary'} students.

Content:
{content}

Requirements:
1. Generate exactly {question_count} questions
2. Mix of question types: Multiple Choice (MCQ), True/False, and Fill in the blank
3. Questions should be {difficulty_desc}
4. Each question must be based on the provided content
5. Include 4 options for MCQs (A, B, C, D)
6. Clearly indicate the correct answer
7. Format as JSON array with this structure:
[
    {{
        "question": "question text",
        "type": "MCQ|TRUE_FALSE|FILL_BLANK",
        "options": ["A", "B", "C", "D"],
        "answer": "correct answer",
        "difficulty": "{difficulty or 'medium'}"
    }}
]

For True/False questions, use ["True", "False"] as options.
For Fill in the blank questions, leave options as empty array.
"""

    return prompt


def parse_llm_response(response_text: str) -> List[dict]:
    """Parse LLM response into structured questions"""
    try:
        # Try to extract JSON from response
        start_idx = response_text.find('[')
        end_idx = response_text.rfind(']') + 1
        
        if start_idx != -1 and end_idx != -1:
            json_str = response_text[start_idx:end_idx]
            questions = json.loads(json_str)
            return questions
        else:
            # If no JSON found, return empty list
            return []
    except json.JSONDecodeError:
        return []


async def generate_questions_with_llm(content_chunks: List[str], question_count: int, difficulty: str = None, grade: int = None) -> List[dict]:
    """Generate questions using Gemini from content chunks"""
    
    print(f"LLM Generation - chunks: {len(content_chunks)}, questions: {question_count}, difficulty: {difficulty}, grade: {grade}")
    
    if not gemini_model:
        print("Gemini model not configured")
        raise HTTPException(status_code=500, detail="Gemini API key not configured")
    
    all_questions = []
    questions_per_chunk = max(1, question_count // len(content_chunks))
    
    print(f"Questions per chunk: {questions_per_chunk}")
    
    for i, chunk in enumerate(content_chunks):
        if len(all_questions) >= question_count:
            break
            
        print(f"Processing chunk {i+1}/{len(content_chunks)}")
        
        try:
            prompt = generate_quiz_prompt(chunk, questions_per_chunk, difficulty, grade)
            print(f"Generated prompt for chunk {i+1}")
            
            response = gemini_model.generate_content(prompt)
            response_text = response.text
            print(f"LLM response for chunk {i+1}: {response_text[:200]}...")
            
            questions = parse_llm_response(response_text)
            print(f"Parsed {len(questions)} questions from chunk {i+1}")
            
            # Add source chunk reference
            for question in questions:
                question["source_chunk_content"] = chunk[:200] + "..." if len(chunk) > 200 else chunk
            
            all_questions.extend(questions)
            print(f"Total questions so far: {len(all_questions)}")
            
        except Exception as e:
            print(f"Error generating questions for chunk {i+1}: {e}")
            continue
    
    print(f"Final questions count: {len(all_questions)}")
    return all_questions[:question_count]  # Return exactly the requested number


@router.get("/list-models")
async def list_models():
    """List available Gemini models"""
    
    try:
        if hasattr(settings, 'GEMINI_API_KEY') and settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            models = genai.list_models()
            
            model_list = []
            for model in models:
                model_list.append({
                    "name": model.name,
                    "display_name": model.display_name,
                    "description": model.description,
                    "supported_generation_methods": model.supported_generation_methods
                })
            
            return {
                "models": model_list,
                "total": len(model_list)
            }
        else:
            return {"error": "Gemini API key not configured"}
        
    except Exception as e:
        return {"error": str(e)}


@router.get("/test-gemini")
async def test_gemini():
    """Test Gemini API connection"""
    
    try:
        if not gemini_model:
            return {"error": "Gemini model not configured"}
        
        # Test simple generation
        response = gemini_model.generate_content("Hello, can you respond with 'Gemini is working'?")
        
        return {
            "status": "success",
            "response": response.text,
            "model": "gemini-pro"
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


@router.post("/test-quiz")
async def test_quiz_generation(
    source_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Test quiz generation without LLM"""
    
    try:
        print(f"Test quiz generation for source_id: {source_id}")
        
        # Get source information
        source_response = supabase.table('sources').select("*").eq("id", source_id).execute()
        if not source_response.data:
            raise HTTPException(status_code=404, detail="Source not found")
        
        source = source_response.data[0]
        print(f"Found source: {source['filename']}")
        
        # Get content chunks for this source
        chunks_response = supabase.table('content_chunks').select("*").eq("source_id", source_id).execute()
        if not chunks_response.data or len(chunks_response.data) == 0:
            raise HTTPException(status_code=400, detail="No content chunks found for this source")
        
        content_chunks = [chunk["text_content"] for chunk in chunks_response.data]
        print(f"Found {len(content_chunks)} content chunks")
        
        # Return sample questions without LLM
        sample_questions = [
            {
                "question": "Sample question from " + source['filename'],
                "type": "MCQ",
                "options": ["A", "B", "C", "D"],
                "answer": "A",
                "difficulty": "medium"
            }
        ]
        
        return {
            "message": "Test quiz generation completed",
            "source_id": source_id,
            "source_filename": source['filename'],
            "chunks_found": len(content_chunks),
            "questions": sample_questions,
            "status": "completed"
        }
        
    except Exception as e:
        print(f"Test quiz generation error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Test quiz generation failed: {str(e)}")


@router.post("/quiz/generate-quiz")
async def generate_quiz(
    source_id: str,
    question_count: int = 10,
    difficulty: Optional[str] = None,
    supabase: Client = Depends(get_supabase)
):
    """
    Generate quiz questions from a source document
    
    - **source_id**: ID of the source document
    - **question_count**: Number of questions to generate
    - **difficulty**: Difficulty level (easy, medium, hard)
    """
    
    try:
        print(f"Starting quiz generation for source_id: {source_id}")
        
        # Get source information
        source_response = supabase.table('sources').select("*").eq("id", source_id).execute()
        if not source_response.data:
            raise HTTPException(status_code=404, detail="Source not found")
        
        source = source_response.data[0]
        print(f"Found source: {source['filename']}")
        
        # Get content chunks for this source
        chunks_response = supabase.table('content_chunks').select("*").eq("source_id", source_id).execute()
        if not chunks_response.data or len(chunks_response.data) == 0:
            raise HTTPException(status_code=400, detail="No content chunks found for this source")
        
        content_chunks = [chunk["text_content"] for chunk in chunks_response.data]
        print(f"Found {len(content_chunks)} content chunks")
        
        # Generate questions using LLM
        print("Calling LLM to generate questions...")
        questions = await generate_questions_with_llm(
            content_chunks, 
            question_count, 
            difficulty, 
            source.get("grade")
        )
        
        print(f"LLM generated {len(questions)} questions")
        
        if not questions:
            raise HTTPException(status_code=500, detail="Failed to generate questions")
        
        # Store questions in database
        question_records = []
        for i, question in enumerate(questions):
            question_id = str(uuid.uuid4())
            question_records.append({
                "id": question_id,
                "source_id": source_id,
                "question": question["question"],
                "question_type": question["type"],
                "options": question.get("options", []),
                "correct_answer": question["answer"],
                "difficulty": difficulty or "medium"
            })
        
        # Insert questions - handle case where table doesn't exist or has different schema
        try:
            if question_records:
                questions_response = supabase.table('quiz_questions').insert(question_records).execute()
                
                if not questions_response.data:
                    print("Failed to save questions to database, but continuing...")
        except Exception as db_error:
            print(f"Database error saving questions: {db_error}")
            print("Questions generated but not saved to database")
        
        return {
            "message": "Quiz generation completed successfully",
            "source_id": source_id,
            "question_count": len(question_records),
            "difficulty": difficulty,
            "questions": question_records,  # Return questions directly
            "status": "completed"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")


@router.get("/quiz")
async def get_quiz_questions(
    topic: Optional[str] = Query(None, description="Filter by topic"),
    subject: Optional[str] = Query(None, description="Filter by subject"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty (easy, medium, hard)"),
    question_type: Optional[str] = Query(None, description="Filter by question type (MCQ, TRUE_FALSE, FILL_BLANK)"),
    limit: int = Query(10, ge=1, le=50, description="Number of questions to return"),
    supabase: Client = Depends(get_supabase)
):
    """
    Get quiz questions with optional filters
    """
    
    try:
        # Try to get questions from database
        try:
            # Build Supabase query
            query = supabase.table('quiz_questions').select("*")
            
            # Apply filters
            if difficulty:
                if difficulty.lower() not in ['easy', 'medium', 'hard']:
                    raise HTTPException(status_code=400, detail=f"Invalid difficulty: {difficulty}")
                query = query.eq("difficulty", difficulty.lower())
            
            if question_type:
                if question_type.upper() not in ['MCQ', 'TRUE_FALSE', 'FILL_BLANK']:
                    raise HTTPException(status_code=400, detail=f"Invalid question type: {question_type}")
                query = query.eq("question_type", question_type.upper())
            
            # Execute query
            response = query.limit(limit).order("created_at", desc=True).execute()
            questions = response.data if response.data else []
            
            # Filter by subject/topic if needed (client-side filtering for now)
            if subject or topic:
                # Get source IDs that match the subject/topic criteria
                source_query = supabase.table('sources').select("id")
                if subject:
                    source_query = source_query.ilike("subject", f"%{subject}%")
                if topic:
                    source_query = source_query.ilike("topic", f"%{topic}%")
                
                source_response = source_query.execute()
                source_ids = [s["id"] for s in source_response.data] if source_response.data else []
                
                # Filter questions by source IDs
                if source_ids:
                    questions = [q for q in questions if q.get("source_id") in source_ids]
                else:
                    questions = []
            
            return {
                "questions": questions,
                "count": len(questions),
                "filters": {
                    "subject": subject,
                    "topic": topic,
                    "difficulty": difficulty,
                    "question_type": question_type
                }
            }
            
        except Exception as db_error:
            print(f"Database error getting questions: {db_error}")
            # Return empty result if table doesn't exist
            return {
                "questions": [],
                "count": 0,
                "filters": {
                    "subject": subject,
                    "topic": topic,
                    "difficulty": difficulty,
                    "question_type": question_type
                },
                "message": "No questions available. Please generate quiz questions first."
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get questions: {str(e)}")


@router.get("/quiz/stats")
async def get_quiz_stats(supabase: Client = Depends(get_supabase)):
    """Get quiz statistics"""
    
    try:
        # Get total questions
        total_response = supabase.table('quiz_questions').select("id", count="exact").execute()
        total_questions = total_response.count if total_response.count is not None else 0
        
        # Count by difficulty
        easy_response = supabase.table('quiz_questions').select("id", count="exact").eq("difficulty", "easy").execute()
        easy_count = easy_response.count if easy_response.count is not None else 0
        
        medium_response = supabase.table('quiz_questions').select("id", count="exact").eq("difficulty", "medium").execute()
        medium_count = medium_response.count if medium_response.count is not None else 0
        
        hard_response = supabase.table('quiz_questions').select("id", count="exact").eq("difficulty", "hard").execute()
        hard_count = hard_response.count if hard_response.count is not None else 0
        
        # Count by type
        mcq_response = supabase.table('quiz_questions').select("id", count="exact").eq("question_type", "MCQ").execute()
        mcq_count = mcq_response.count if mcq_response.count is not None else 0
        
        tf_response = supabase.table('quiz_questions').select("id", count="exact").eq("question_type", "TRUE_FALSE").execute()
        tf_count = tf_response.count if tf_response.count is not None else 0
        
        fill_response = supabase.table('quiz_questions').select("id", count="exact").eq("question_type", "FILL_BLANK").execute()
        fill_count = fill_response.count if fill_response.count is not None else 0
        
        return {
            "total_questions": total_questions,
            "by_difficulty": {
                "easy": easy_count,
                "medium": medium_count,
                "hard": hard_count
            },
            "by_type": {
                "MCQ": mcq_count,
                "TRUE_FALSE": tf_count,
                "FILL_BLANK": fill_count
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@router.get("/quiz/{question_id}")
async def get_quiz_question(question_id: str, supabase: Client = Depends(get_supabase)):
    """Get a specific quiz question by ID"""
    
    response = supabase.table('quiz_questions').select("*").eq("id", question_id).execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return response.data[0]
