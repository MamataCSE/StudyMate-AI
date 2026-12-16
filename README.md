# StudyMate AI — Full-Stack Student Learning Companion

A ready-to-run starter application for students: AI study chat, PDF upload and question answering, notes generation, quizzes, study planner, coding mentor, voice input/output in supported browsers, and progress tracking.

## Requirements
- Python 3.10+
- Windows / macOS / Linux
- Internet connection only if you enable a hosted AI provider

## 1. Install and run (Windows PowerShell)

```powershell
cd StudyMate_AI
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

If PowerShell blocks activation, use:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

Open: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

## 2. AI setup (optional)
The project runs in **Demo AI mode** without a paid API key. To enable a real model, copy `.env.example` to `.env` and set:
- `AI_PROVIDER=openai`
- `OPENAI_API_KEY=your_key`
- `OPENAI_MODEL=gpt-4o-mini` (or a model available to your account)

Never commit `.env` or share your API key. Hosted AI usage may cost money. Demo mode is deliberately available so the app can be tested without billing.

## 3. Features included
- Responsive dashboard and navigation
- Register/login with hashed passwords and bearer-token authentication
- AI tutor chat (demo responses or optional OpenAI-compatible API)
- PDF upload, text extraction, document library, and document Q&A
- Study notes generator
- Quiz generator and answer checking
- Study planner tasks with completion tracking
- Coding mentor mode
- Browser speech-to-text and text-to-speech where supported
- Progress dashboard and activity history
- SQLite database, file validation, upload size limits, and CORS configuration

## 4. Important notes
- This is a substantial educational project starter, not a finished commercial service.
- AI responses in demo mode are templates, not authoritative academic answers. Verify important information with textbooks/teachers.
- Do not upload private, sensitive, copyrighted, or personally identifying documents unless you have permission.
- Before public deployment: set a strong `SECRET_KEY`, configure exact CORS origins, use HTTPS, add rate limiting, malware scanning, backups, monitoring, and a production database.
- PDF text extraction works best with text-based PDFs. Scanned PDFs need OCR, which is not bundled.
- Voice features depend on browser support and microphone permission.

## 5. Project structure

```text
StudyMate_AI/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── security.py
│   ├── ai_service.py
│   └── schemas.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── uploads/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Suggested next upgrades
1. Add PostgreSQL and Alembic migrations.
2. Add embeddings + vector search for semantic PDF retrieval.
3. Add teacher/classroom workspaces and shared study sets.
4. Add tests, CI, rate limiting, and audit logs.
5. Add subscription/billing only after validating student demand.
