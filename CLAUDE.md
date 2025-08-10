# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
This is a domain knowledge building web application that uses AI to generate structured knowledge documents. Users input topics they want to learn about, and the system creates wiki-like knowledge networks with Obsidian-compatible markdown exports.

## Architecture
- **Frontend**: React + Ant Design (Port: 3000)
- **Backend**: FastAPI + SQLAlchemy (Port: 8000)
- **Database**: SQLite with async support
- **AI Integration**: DeepSeek API for content generation

## Directory Structure
```
backend/
├── main.py                 # FastAPI application entry point
├── services/               # Core business logic
│   ├── llm_service.py     # DeepSeek API integration
│   ├── document_service.py # Document CRUD and tree building
│   └── export_service.py  # Obsidian markdown export
├── models/                 # Database models
│   └── document.py        # Document schema
└── exports/               # Generated zip files

frontend/
├── src/
│   ├── components/        # React components
│   │   ├── KnowledgeBuilder.js  # Main input interface
│   │   ├── DocumentViewer.js    # Document display with keyword expansion
│   │   └── Header.js            # Export functionality
│   └── services/
│       └── apiService.js        # API communication layer
```

## Common Commands

### Backend Development
```bash
# Install dependencies
pip install -r backend/requirements.txt

# Start backend server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Access API documentation
open http://localhost:8000/docs
```

### Frontend Development
```bash
# Install dependencies
cd frontend && npm install

# Start frontend server
npm start

# Build for production
npm run build
```

### Environment Setup
```bash
# Create .env file
echo "OPENAI_API_KEY=your_deepseek_key" > backend/.env
echo "OPENAI_API_BASE=https://api.deepseek.com/v1" >> backend/.env
```

## Key API Endpoints
- `POST /api/knowledge/generate` - Generate new knowledge document
- `POST /api/documents/{id}/expand` - Expand keyword into new document
- `POST /api/export/obsidian` - Export all documents to Obsidian format
- `GET /api/documents/{id}` - Get specific document with children
- `GET /api/documents` - Get all documents as tree

## Key Components
- **LLMService**: Handles DeepSeek API calls for content generation and keyword expansion
- **DocumentService**: Manages document tree structure with parent-child relationships
- **ExportService**: Creates Obsidian-compatible markdown with backlinks
- **KnowledgeBuilder**: Main React component for user input
- **DocumentViewer**: Displays documents with clickable keyword expansion

## Development Notes
- Database: SQLite file `knowledge.db` created automatically
- Real-time updates via WebSocket for document generation progress
- All documents are stored with parent_id relationships for tree structure
- Keywords are extracted automatically using AI and displayed as expandable tags
- Export creates zip with markdown files and Obsidian-compatible links