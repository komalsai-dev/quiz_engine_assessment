"""
Database connection and setup for Supabase
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from supabase import create_client, Client

from app.config import settings

# SQLAlchemy setup (for local development, fallback)
DATABASE_URL = settings.DATABASE_URL or f"postgresql://localhost:5432/peblo_quiz"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Supabase client
supabase: Client = create_client(
    supabase_url=settings.SUPABASE_URL,
    supabase_key=settings.SUPABASE_KEY
)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_supabase() -> Client:
    """Get Supabase client"""
    return supabase

# Database dependency for FastAPI
async def get_database():
    """Database dependency for FastAPI routes"""
    return get_db()

# Test database connection
def test_connection():
    """Test database connection"""
    try:
        # Test Supabase connection
        response = supabase.table('sources').select('id').limit(1).execute()
        print("✅ Supabase connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False
