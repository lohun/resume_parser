# AI Resume ATS Validator

An intelligent web application that analyzes your resume against a specific job description using Retrieval-Augmented Generation (RAG) and Google's Gemini Large Language Model. The system provides an ATS match score, highlights key strengths, identifies missing keywords, and offers actionable recommendations to improve your chances of passing the Applicant Tracking System.

## Features

- **PDF Resume Parsing**: Extracts text seamlessly from uploaded PDF resumes.
- **Job Description Web Scraping**: Automatically fetches and cleans job descriptions from provided URLs.
- **RAG Pipeline**: Encodes and chunks resume text into a local ChromaDB instance to retrieve highly relevant context against the job description.
- **Gemini AI Analysis**: Utilizes `gemini-3-flash-preview` to perform deep semantic analysis, evaluating skill match and contextual relevance.
- **Interactive UI**: A clean, responsive Tailwind CSS frontend displaying circular progress scores, strengths, and recommendations.

## Architecture

1. **Frontend**: HTML5, Tailwind CSS, JavaScript.
2. **Backend**: Flask (Python).
3. **Data Extraction**: PyPDF2 (PDF parsing) and BeautifulSoup4 (Web scraping).
4. **Embeddings & Vector Store**: Sentence Transformers (`all-MiniLM-L6-v2`) and ChromaDB (Persistent local storage).
5. **LLM**: Google GenAI SDK (`gemini-3-flash-preview`).

## Prerequisites

- Python 3.8+
- [Google Gemini API Key](https://aistudio.google.com/)

## Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd resume_parser
   ```

2. **Create a Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables Configuration**
   Create a `.env` file in the root directory and add your API keys/config:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   SECRET_KEY=your_flask_secret_key
   LOGGING_LEVEL=INFO
   ```

5. **Run the Application**
   ```bash
   python app.py
   ```
   The application will start on `http://127.0.0.1:5000/`.

## Usage

1. Open your web browser and navigate to `http://localhost:5000`.
2. **Upload a PDF**: Drag and drop your curriculum vitae (PDF format only).
3. **Paste URL**: Insert the link to the job description you're targeting.
4. Click on **✨ Analyze Resume**.
5. Wait for the analysis to complete. The tool will display:
   - ATS Match Score (%)
   - Key Strengths
   - Missing Keywords
   - Suggested Recommendations

## Project Structure

```
resume_parser/
├── app.py                     # Main Flask application
├── config.py                  # Environment and application configuration
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (not tracked)
├── modules/                   # Core business logic
│   ├── llm_analyzer.py        # Gemini API integration and prompt engineering
│   ├── logger_config.py       # Centralized logging setup
│   ├── pdf_processor.py       # PyPDF2 extraction logic
│   ├── rag_pipeline.py        # SentenceTransformers and ChromaDB vector store
│   └── scraper.py             # BeautifulSoup web scraper
├── templates/                 # HTML templates
│   └── index.html             # Main frontend interface
├── static/                    # Static assets (JS, CSS)
├── uploads/                   # Temporary directory for uploaded resumes
├── chroma_db/                 # Persistent local directory for ChromaDB
└── logs/                      # Application log files
```

## Logging

Logs are automatically generated in the `logs/` directory for each subsystem (e.g., `flask_app.log`, `rag.log`, `llm.log`, etc.). You can adjust the logging verbosity via the `LOGGING_LEVEL` in the `.env` file.
