
# StudyMate AI 📚

### Your Personal AI-Powered Learning Companion

StudyMate AI is a full-stack student learning platform designed to make studying easier and more organized. It combines AI-powered study assistance, PDF learning, smart notes, quizzes, coding support, and study planning in one workspace.

## ✨ Features

- **AI Study Tutor** – Ask questions and understand concepts through step-by-step explanations.
- **PDF Library** – Upload PDF documents and ask questions about their content.
- **Smart Notes** – Generate study notes from learning materials.
- **Practice Quiz** – Practice with subject-based questions and check your answers.
- **Study Planner** – Create tasks, organize study schedules, and track completion.
- **Coding Mentor** – Get programming explanations and coding guidance.
- **Voice Support** – Use browser-supported speech input and text-to-speech.
- **Progress Dashboard** – Monitor learning activity and study progress.
- **User Authentication** – Register and log in securely.

## 🛠️ Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Database | SQLite |
| AI Integration | Ollama / optional hosted AI provider |
| PDF Processing | PyPDF |
| Authentication | Token-based authentication |

## 📁 Project Structure

```text
StudyMate-AI/
├── backend/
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
├── START_WINDOWS.bat
└── README.md
```

## 🚀 Installation and Setup

### Requirements

- Python 3.10 or above
- VS Code
- Web browser
- Ollama (optional, for local AI model support)

### Step 1: Clone the repository

```bash
git clone https://github.com/MamataCSE/StudyMate-AI.git
cd StudyMate-AI
```

### Step 2: Create virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate environment (Windows)

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Start backend

```bash
python -m uvicorn backend.main:app --reload
```

### Step 6: Open frontend

In another terminal:

```powershell
cd frontend
python -m http.server 5500
```

Open this URL:

http://127.0.0.1:5500

Backend API documentation:

http://127.0.0.1:8000/docs

## 🤖 AI Configuration

StudyMate AI supports demo responses and optional AI provider configuration.

For local AI, configure Ollama and the model settings supported by the project.

For a hosted provider, configure the appropriate environment variables in `.env`.

Never upload API keys or `.env` files to GitHub.

## 🔮 Future Enhancements

- AI-generated personalized quizzes
- Advanced PDF semantic search
- Learning analytics and visual reports
- Personalized study recommendations
- More programming language support
- Teacher and student collaboration

## 🔐 Security Notes

- Passwords are hashed.
- Private environment variables are excluded from Git.
- SQLite database files are excluded from Git.
- Uploaded documents are excluded from Git.
- Production deployment requires additional security configuration.

## 👩‍💻 Author

**Mamata S**

B.Tech Computer Science and Engineering

GitHub: [@MamataCSE](https://github.com/MamataCSE)

## 🔗 Project Repository

[StudyMate AI – GitHub](https://github.com/MamataCSE/StudyMate-AI)

---

⭐ If you find this project interesting, consider giving the repository a star!
