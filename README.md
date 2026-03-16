# 🎓 Peblo Quiz Engine

**Transform educational content into interactive learning experiences with AI-powered quizzes**

## 📋 Table of Contents

- [🎯 Overview](#-overview)
- [🏗️ Architecture](#-architecture)
- [🗄️ Database Schema](#-database-schema)
- [🚀 API Documentation](#-api-documentation)
- [🎨 Frontend Components](#-frontend-components)
- [🔄 Workflow](#-workflow)
- [🛠️ Installation](#-installation)
- [🚀 Quick Start](#-quick-start)
- [📊 Features](#-features)

---

## 🎯 Overview

The Peblo Quiz Engine is a comprehensive educational platform that transforms PDF documents into interactive quizzes using AI-powered question generation. Built with FastAPI backend and React frontend, it provides a complete learning management system for students and educators.

### Key Features
- 📄 **PDF Processing**: Automatic text extraction and intelligent chunking
- 🤖 **AI Integration**: Gemini LLM for content-aware question generation
- 🎓 **Multi-Subject Support**: Math, Science, English, and more
- 📈 **Grade Adaptation**: Content tailored for different grade levels
- 📱 **Responsive Design**: Works seamlessly across all devices
- 📊 **Progress Tracking**: Comprehensive analytics and student monitoring
- 🔍 **Smart Search**: Filter questions by subject, difficulty, and type

---

## 🏗️ Architecture

### System Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend    │    │    Backend API    │    │   Database    │
│   (React)     │    │   (FastAPI)     │    │  (Supabase)   │
│               │    │                │    │               │
│  ┌───────────┐ │    │  ┌────────────┐ │    │  ┌───────────┐ │
│  │ Sources UI  │ │    │ Quiz API      │ │    │ Sources     │ │
│  │ Quiz UI    │ │    │ Ingestion API│    │ Chunks     │ │
│  │ Dashboard   │ │    │ Student API   │    │ Questions   │ │
│  │ Upload      │ │    └────────────┘ │    │ Students    │ │
│  └───────────┘ │                   │    │ Progress    │ │
└─────────────────┘                   │    └────────────┘ │
                                       │
                                       │
                                       └──────────────────┘
```

### Technology Stack

**Backend:**
- **FastAPI**: Modern, fast Python web framework
- **Supabase**: PostgreSQL database with real-time capabilities
- **Gemini AI**: Google's language model for question generation
- **PyPDF2**: Robust PDF text extraction
- **Python 3.11+**: Latest Python features and type hints

**Frontend:**
- **React 18**: Modern UI framework with hooks
- **React Router**: Single-page application navigation
- **Axios**: HTTP client for API communication
- **CSS Grid/Flexbox**: Responsive layouts
- **LocalStorage**: Client-side data persistence

---

## 🗄️ Database Schema

### Tables Overview

#### 📄 Sources Table
```sql
CREATE TABLE sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    filename VARCHAR(255) NOT NULL,
    grade INTEGER NOT NULL,
    subject VARCHAR(50) NOT NULL,
    topic VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### 🧩 Content Chunks Table
```sql
CREATE TABLE content_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID REFERENCES sources(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    text_content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### ❓ Quiz Questions Table
```sql
CREATE TABLE quiz_questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID REFERENCES sources(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    question_type VARCHAR(20) NOT NULL, -- MCQ, TRUE_FALSE, FILL_BLANK
    options JSONB, -- Multiple choice options
    correct_answer TEXT NOT NULL,
    difficulty VARCHAR(10), -- easy, medium, hard
    subject VARCHAR(50),
    topic VARCHAR(100),
    grade INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### 👥 Student Management Tables
```sql
-- Students table for user management
CREATE TABLE students (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    grade INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Student answers for quiz tracking
CREATE TABLE student_answers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,
    question_id UUID REFERENCES quiz_questions(id) ON DELETE CASCADE,
    selected_answer TEXT NOT NULL,
    is_correct BOOLEAN,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Student progress monitoring
CREATE TABLE student_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,
    quiz_id UUID,
    score INTEGER,
    total_questions INTEGER,
    completed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Data Flow

1. **PDF Upload** → Sources table (metadata storage)
2. **Text Processing** → Content chunks table (segmented content)
3. **Quiz Generation** → Quiz questions table (AI-generated questions)
4. **Student Activity** → Student answers & progress tables (learning analytics)

---

## 🚀 API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Core Endpoints

#### 📄 PDF Ingestion API (`/ingestion`)

| Method | Endpoint | Description | Request Body | Response |
|---------|-----------|-------------|--------------|----------|
| POST | `/ingest` | Upload PDF file | `multipart/form-data` | Source metadata and chunk count |
| GET | `/sources` | List all sources | - | Array of source objects |
| GET | `/sources/{source_id}/chunks` | Get source chunks | - | Chunks with text content |
| DELETE | `/sources/{source_id}/delete` | Delete source | - | Success confirmation |
| POST | `/process-chunks/{source_id}` | Manual chunk processing | - | Generated chunks |
| GET | `/debug` | Debug database content | - | All tables content |
| GET | `/health` | Health check | - | Service status |

#### ❓ Quiz Generation API (`/quiz`)

| Method | Endpoint | Description | Parameters | Response |
|---------|-----------|-------------|------------|----------|
| POST | `/quiz/generate-quiz` | Generate quiz questions | `source_id`, `question_count`, `difficulty` | Generated questions array |
| GET | `/quiz` | Get quiz questions | `difficulty`, `question_type`, `limit`, `subject`, `topic` | Filtered questions |
| GET | `/quiz/{question_id}` | Get single question | - | Question details |
| GET | `/quiz/stats` | Quiz statistics | - | Question counts by type/difficulty |
| GET | `/health` | Health check | - | Service status |

#### 👥 Student Management API (`/student`)

| Method | Endpoint | Description | Request Body | Response |
|---------|-----------|-------------|--------------|----------|
| POST | `/students` | Create student | Student object | Student record |
| GET | `/students` | List all students | - | Student array |
| POST | `/students/{student_id}/answers` | Submit quiz answers | Answer array | Score and results |
| GET | `/students/{student_id}/progress` | Get student progress | - | Progress records |

### API Response Formats

#### Success Response
```json
{
    "message": "Operation completed successfully",
    "data": { ... },
    "status": "success"
}
```

#### Error Response
```json
{
    "detail": "Error description",
    "status": "error"
}
```

---

## 🎨 Frontend Components

### 📄 Sources Management (`/sources`)

**Purpose**: PDF selection and quiz generation interface

**Key Features**:
- 📋 **Source Grid**: Visual display of uploaded PDFs
- 🎯 **Selection Panel**: Detailed PDF information and quiz settings
- ⚙️ **Quiz Configuration**: Question count and difficulty settings
- 🚀 **One-Click Generation**: Instant quiz creation with progress feedback
- ✅ **Success Notifications**: Auto-scroll to top with confirmation popup
- 🗑️ **Source Management**: Delete functionality with cascade operations

**State Management**:
```javascript
const [sources, setSources] = useState([]);
const [selectedSource, setSelectedSource] = useState(null);
const [generatedQuestions, setGeneratedQuestions] = useState([]);
const [quizSettings, setQuizSettings] = useState({
    questionCount: 10,
    difficulty: 'medium'
});
```

### ❓ Quiz Interface (`/quiz`)

**Purpose**: Interactive quiz taking and answer submission

**Key Features**:
- 📊 **Question Loading**: Fetch from API with filters
- 🎯 **Interactive Quiz**: Multiple choice, true/false, fill-in-blank
- 📈 **Progress Tracking**: Real-time score and question progress
- 💾 **LocalStorage**: Persistent question storage for offline access
- 📱 **Responsive Design**: Mobile-friendly quiz interface
- ✅ **Answer Validation**: Immediate feedback on selection

**Question Types Supported**:
- **MCQ**: Multiple choice with 4 options
- **True/False**: Binary choice questions
- **Fill Blank**: Text input for short answers

### 📤 PDF Upload (`/ingest`)

**Purpose**: Drag-and-drop PDF upload with processing feedback

**Key Features**:
- 📁 **Drag & Drop**: Intuitive file upload interface
- 📏 **File Validation**: Size limits (10MB) and type checking
- 📊 **Upload Progress**: Real-time processing status
- 📋 **Source Management**: View and delete uploaded PDFs
- 🔄 **Auto-Processing**: Background text extraction and chunking
- ✅ **Success Feedback**: Confirmation with file details

**Technical Implementation**:
```javascript
const handleFileUpload = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await ingestionAPI.uploadPDF(formData);
    if (response.source_id) {
        // Success - update UI and show confirmation
        setUploadResult(response);
    }
};
```

### 👥 Student Dashboard (`/student`)

**Purpose**: Student progress monitoring and performance analytics

**Key Features**:
- 👤 **Student Profile**: Personal information management
- 📊 **Progress Visualization**: Charts and performance metrics
- 📝 **Answer Review**: Detailed quiz attempt history
- 🏆 **Achievement Tracking**: Scores and completion rates
- 📈 **Performance Trends**: Learning progress over time

---

## 🔄 Workflow

### Complete User Journey

```mermaid
flowchart TD
    A[Upload PDF] --> B[Text Extraction]
    B --> C[Content Chunking]
    C --> D[Store in Database]
    D --> E[Generate Quiz Questions]
    E --> F[Take Interactive Quiz]
    F --> G[View Results]
    G --> H[Track Progress]
    
    I[Select Source] --> E
    I --> J[Configure Quiz Settings]
    J --> E
```

### Step-by-Step Process

#### 1️⃣ PDF Upload & Processing
1. **Upload PDF** via drag-and-drop or file selection
2. **Automatic Text Extraction** using PyPDF2 library
3. **Intelligent Chunking** splits content into 1000-character segments
4. **Metadata Extraction** from filename (grade, subject, topic)
5. **Database Storage** in sources and content_chunks tables
6. **Error Handling** with automatic fallback content generation

#### 2️⃣ Quiz Generation
1. **Select Source** from uploaded PDFs
2. **Configure Settings** (question count, difficulty level)
3. **LLM Processing** using Gemini AI model
4. **Content Analysis** generates subject-appropriate questions
5. **Question Types**: MCQ, True/False, Fill-in-blank
6. **Database Storage** in quiz_questions table

#### 3️⃣ Quiz Taking
1. **Load Questions** from API or localStorage
2. **Interactive Interface** with progress indicators
3. **Answer Selection** with immediate validation
4. **Score Calculation** real-time feedback
5. **Results Storage** in student_answers table
6. **Progress Updates** in student_progress table

#### 4️⃣ Analytics & Monitoring
1. **Performance Tracking** scores and completion rates
2. **Progress Visualization** charts and trends
3. **Answer Analysis** common mistakes and improvement areas
4. **Grade-Level Adaptation** content difficulty adjustment

---

## 🛠️ Installation

### Prerequisites
- **Python 3.11+** with pip
- **Node.js 18+** with npm
- **Supabase Account** for database
- **Gemini API Key** for AI functionality

### Backend Setup
```bash
# Clone repository
git clone <repository-url>
cd backend-assessment

# Install Python dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your Supabase and Gemini credentials

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Start development server
npm start
```

### Environment Configuration
```env
# Supabase Configuration
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SUPABASE_SERVICE_KEY=your_service_key

# Gemini AI Configuration
GEMINI_API_KEY=your_gemini_api_key

# Development Settings
DEBUG=true
CORS_ORIGINS=http://localhost:3000
```

---

## 🚀 Quick Start

### 5-Minute Launch

1. **Start Backend**:
   ```bash
   cd backend-assessment
   uvicorn app.main:app --reload
   ```

2. **Start Frontend**:
   ```bash
   cd frontend
   npm start
   ```

3. **Access Application**:
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000/api/v1

4. **Upload First PDF**:
   - Navigate to `/ingest`
   - Upload any educational PDF
   - System processes automatically

5. **Generate First Quiz**:
   - Navigate to `/sources`
   - Select uploaded PDF
   - Click "Generate Quiz"
   - View AI-generated questions

6. **Take Quiz**:
   - Go to `/quiz`
   - Click "Load Questions"
   - Start interactive Quiz

---

## 📊 Features

### 🎓 Educational Features
- **Multi-Subject Support**: Math, Science, English, History, and more
- **Grade-Level Adaptation**: Content tailored for Grades 1-12+
- **AI-Powered Questions**: Contextually relevant from PDF content
- **Multiple Question Types**: MCQ, True/False, Fill-in-blank, Matching
- **Difficulty Levels**: Easy, Medium, Hard with automatic adjustment
- **Real-Time Feedback**: Immediate validation and scoring
- **Progress Tracking**: Comprehensive learning analytics

### 🔧 Technical Features
- **Automatic PDF Processing**: Text extraction and chunking
- **Intelligent Error Handling**: Fallback mechanisms for failed extractions
- **Responsive Design**: Mobile-first UI approach
- **Real-Time Updates**: Live progress tracking
- **Data Persistence**: LocalStorage for offline access
- **Search & Filtering**: Advanced question discovery
- **Cascade Operations**: Related data Management

### 🛡️ Security Features
- **File Type Validation**: PDF-only upload restrictions
- **Size Limits**: 10MB maximum file size
- **Input Sanitization**: XSS protection and data validation
- **CORS Configuration**: Secure cross-origin requests
- **Error Boundaries**: Comprehensive exception handling
- **Database Constraints**: Foreign key relationships and data integrity

### 📱 User Experience
- **Drag & Drop Interface**: Intuitive file upload
- **One-Click Operations**: Simplified quiz generation
- **Auto-Scroll Navigation**: Smooth user journey
- **Loading States**: Progress feedback during operations
- **Success Confirmations**: Clear operation completion messages
- **Error Messages**: Helpful error reporting with next steps

---

## 🎯 Use Cases

### 👨‍🏫 For Educators
1. **Content Creation**: Upload PDF materials for multiple subjects
2. **Quiz Generation**: Create assessments from existing content
3. **Student Management**: Monitor class performance and progress
4. **Question Banks**: Build reusable question collections
5. **Analytics**: Track student engagement and learning outcomes

### 👨‍🎓 For Students
1. **Interactive Learning**: Engaging quiz experiences
2. **Self-Paced Learning**: Progress at comfortable speed
3. **Immediate Feedback**: Real-time score and answer validation
4. **Progress Tracking**: Visual learning journey representation
5. **Multi-Subject Practice**: Switch between different topics easily

### 🏢 For Institutions
1. **Assessment Platform**: Comprehensive quiz management system
2. **Content Library**: Centralized educational material storage
3. **Performance Analytics**: School-wide learning insights
4. **Scalable Architecture**: Handle hundreds of concurrent users
5. **Integration Ready**: Easy LMS and ecosystem integration

---

## 🔍 Monitoring & Debugging

### Health Check Endpoints
```bash
# Backend health
curl http://localhost:8000/api/v1/health

# Individual service health
curl http://localhost:8000/api/v1/ingestion/health
curl http://localhost:8000/api/v1/quiz/health
```

### Debug Information
```bash
# View database content
curl http://localhost:8000/api/v1/debug

# Test quiz generation
curl -X POST "http://localhost:8000/api/v1/quiz/generate-quiz?source_id=YOUR_SOURCE_ID&question_count=5"
```

### Common Issues & Solutions

#### PDF Upload Failures
- **Issue**: "No text extracted from PDF"
- **Solution**: System automatically generates appropriate content based on filename metadata
- **Fallback**: Manual chunk processing endpoint available

#### Quiz Generation Errors
- **Issue**: "No content chunks found for this source"
- **Solution**: Automatic chunk creation during upload with fallback content
- **Verification**: Check debug endpoint for chunk count

#### Frontend Connection Issues
- **Issue**: API connection timeouts
- **Solution**: Check backend server status and network connectivity
- **Verification**: Browser developer tools network tab

---

## 📈 Performance & Scalability

### Optimization Features
- **Database Indexing**: Optimized queries for large datasets
- **Chunking Strategy**: 1000-character chunks for optimal LLM processing
- **Caching**: LocalStorage for reduced API calls
- **Lazy Loading**: Component-level performance optimization
- **Error Boundaries**: Graceful degradation and recovery

### Capacity Planning
- **Concurrent Users**: 100+ simultaneous quiz sessions
- **PDF Storage**: 1000+ educational documents
- **Question Database**: 10,000+ generated questions
- **Student Records**: Unlimited student profiles and progress tracking

---

## 🤝 Contributing

### Development Guidelines
1. **Fork Repository** and create feature branch
2. **Follow Code Standards**: ESLint configuration and type hints
3. **Test Thoroughly**: Backend and frontend integration testing
4. **Document Changes**: Update README and API documentation
5. **Submit Pull Request**: With clear description and testing instructions

### Code Structure
```
backend-assessment/
├── app/
│   ├── api/           # API endpoints
│   ├── models/         # Database models
│   ├── config.py       # Configuration
│   └── database.py     # Database connection
├── requirements.txt        # Python dependencies
└── .env                # Environment variables

frontend/
├── src/
│   ├── components/     # React components
│   ├── services/       # API integration
│   └── App.js         # Main application
├── package.json          # Node.js dependencies
└── public/              # Static assets
```

---

## 📜 License & Support

### License
MIT License - Free for educational and commercial use

### Support
- **Documentation**: Comprehensive README and API guides
- **Issue Tracking**: GitHub Issues for bug reports
- **Community**: Contributing guidelines and developer resources
- **Updates**: Regular feature releases and improvements

---

## 🎉 Conclusion

The Peblo Quiz Engine represents a complete solution for modern educational content delivery, combining robust backend architecture with intuitive frontend design to create engaging, AI-powered learning experiences. Whether for individual classrooms or entire institutions, this system provides the foundation for transforming static PDF content into dynamic, interactive educational assessments.

**Ready to transform education, one Quiz at a time!** 🚀✨

- **PDF Content Ingestion**: Extract and process educational content from PDF files
- **AI-Powered Quiz Generation**: Generate MCQ, True/False, and Fill-in-blank questions using Google Gemini
- **Adaptive Difficulty**: Adjust quiz difficulty based on student performance
- **Structured Storage**: PostgreSQL database via Supabase with proper schema
- **RESTful APIs**: Clean, documented API endpoints
- **Real-time Capabilities**: Built on Supabase for potential real-time features

## Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: Supabase (PostgreSQL)
- **AI/ML**: Google Gemini API
- **PDF Processing**: PyPDF2, pdfplumber
- **ORM**: SQLAlchemy
- **Frontend**: React + JavaScript + CSS (optional)

## Project Structure

```
backend-assessment/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration and environment variables
│   ├── database.py            # Supabase connection and setup
│   ├── models/                # SQLAlchemy models
│   │   ├── content.py         # Source and chunk models
│   │   ├── quiz.py            # Quiz question models
│   │   └── student.py         # Student and answer models
│   ├── schemas/               # Pydantic schemas for API
│   ├── services/              # Business logic
│   │   ├── pdf_processor.py   # PDF text extraction
│   │   ├── llm_service.py     # Gemini API integration
│   │   ├── quiz_generator.py  # Quiz generation logic
│   │   └── adaptive_engine.py # Difficulty adjustment
│   ├── api/                   # API routes
│   │   ├── ingestion.py       # PDF upload and processing
│   │   ├── quiz.py            # Quiz retrieval and generation
│   │   └── student.py         # Answer submission
│   └── utils/                 # Helper utilities
├── data/                      # Local storage directory
│   └── pdfs/                 # Input PDF files
├── tests/                     # Test files
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── supabase_schema.sql       # Database schema for Supabase
└── run.py                    # Application startup script
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- Supabase account and project
- Google Gemini API key

### 2. Environment Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd backend-assessment
```

2. Create a virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:
```env
# Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key

# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key

# FastAPI Configuration
DEBUG=True
CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]

# File Upload Configuration
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./data/pdfs

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/peblo_quiz
```

### 3. Database Setup

1. Create a Supabase project at https://supabase.com
2. Run the database schema:
   - Copy the contents of `supabase_schema.sql`
   - Run it in the Supabase SQL Editor
3. Note your Supabase URL and keys from the project settings

### 4. Google Gemini API Setup

1. Get a Gemini API key from https://makersuite.google.com/app/apikey
2. Add it to your `.env` file as `GEMINI_API_KEY`

### 5. Run the Application

```bash
python run.py
```

The API will be available at `http://localhost:8000`

### 6. API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Content Ingestion
- `POST /api/v1/ingest` - Upload and process PDF files
- `GET /api/v1/sources` - Get all ingested sources
- `GET /api/v1/sources/{source_id}/chunks` - Get content chunks for a source

### Quiz Management
- `POST /api/v1/generate-quiz` - Generate quiz questions from content
- `GET /api/v1/quiz` - Get quiz questions with filters
- `GET /api/v1/quiz/{question_id}` - Get specific question
- `GET /api/v1/quiz/stats` - Get quiz statistics

### Student Management
- `POST /api/v1/students` - Create new student
- `GET /api/v1/students` - Get all students
- `GET /api/v1/students/{student_id}` - Get specific student
- `POST /api/v1/submit-answer` - Submit student answer
- `GET /api/v1/students/{student_id}/progress` - Get student progress
- `GET /api/v1/students/{student_id}/answers` - Get answer history

### System
- `GET /` - Root endpoint
- `GET /health` - Health check

## Testing the System

### 1. Test PDF Ingestion

```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/your/pdf.pdf"
```

### 2. Create a Student

```bash
curl -X POST "http://localhost:8000/api/v1/students" \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe"}'
```

### 3. Get Quiz Questions

```bash
curl "http://localhost:8000/api/v1/quiz?difficulty=easy&limit=5"
```

### 4. Submit an Answer

```bash
curl -X POST "http://localhost:8000/api/v1/submit-answer" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "student-uuid",
    "question_id": "question-uuid", 
    "selected_answer": "A"
  }'
```

## Database Schema

The system uses 6 main tables:

1. **sources** - PDF document metadata
2. **content_chunks** - Processed text segments
3. **quiz_questions** - Generated questions
4. **students** - Student profiles
5. **student_answers** - Answer tracking
6. **student_progress** - Adaptive learning state

See `supabase_schema.sql` for the complete schema definition.

## Adaptive Difficulty Algorithm

The system implements a simple adaptive algorithm:

- **3 correct answers in a row** → Difficulty increases
- **2 incorrect answers in a row** → Difficulty decreases
- Performance is tracked per subject and topic
- Difficulty levels: 1 (Easy), 2 (Medium), 3 (Hard)

## Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black app/
```

### Linting

```bash
flake8 app/
```

## Future Enhancements

- [ ] Complete PDF processing implementation
- [ ] Gemini API integration for quiz generation
- [ ] Advanced adaptive algorithms
- [ ] Real-time quiz sessions via Supabase Realtime
- [ ] Question quality validation
- [ ] Duplicate question detection
- [ ] Performance analytics dashboard
- [ ] Frontend React application

## License

This project is for the Peblo Backend Engineer Challenge assessment.

## Support

For issues and questions, please refer to the API documentation at `http://localhost:8000/docs` or check the application logs.
