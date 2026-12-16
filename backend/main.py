import os, uuid, re
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from pypdf import PdfReader
from io import BytesIO

from .database import init_db, connect
from .security import hash_password, verify_password, create_token, read_token
from .schemas import RegisterIn, LoginIn, ChatIn, TaskIn, QuizSubmitIn
from .ai_service import ask_ai

load_dotenv()
BASE = Path(__file__).resolve().parent.parent
FRONTEND = BASE / "frontend"
UPLOAD_DIR = BASE / os.getenv("UPLOAD_DIR", "uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_BYTES = int(os.getenv("MAX_UPLOAD_MB", "8")) * 1024 * 1024

app = FastAPI(title="StudyMate AI", description="AI-powered student learning companion", version="1.0.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://127.0.0.1:8000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

@app.on_event("startup")
def startup():
    init_db()

def current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Please log in.")
    user_id = read_token(authorization.split(" ", 1)[1])
    if not user_id:
        raise HTTPException(401, "Session expired. Please log in again.")
    with connect() as c:
        user = c.execute("SELECT id,name,email FROM users WHERE id=?", (user_id,)).fetchone()
    if not user:
        raise HTTPException(401, "Account not found.")
    return dict(user)

@app.get("/")
def home():
    return FileResponse(FRONTEND / "index.html")

@app.get("/api/health")
def health():
    return {"status":"ok", "app":"StudyMate AI"}

@app.post("/api/auth/register")
def register(data: RegisterIn):
    with connect() as c:
        if c.execute("SELECT id FROM users WHERE email=?", (data.email.lower(),)).fetchone():
            raise HTTPException(409, "An account with this email already exists.")
        cur = c.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                        (data.name.strip(), data.email.lower(), hash_password(data.password)))
        uid = cur.lastrowid
    return {"token":create_token(uid), "user":{"id":uid,"name":data.name.strip(),"email":data.email.lower()}}

@app.post("/api/auth/login")
def login(data: LoginIn):
    with connect() as c:
        user = c.execute("SELECT * FROM users WHERE email=?", (data.email.lower(),)).fetchone()
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(401, "Incorrect email or password.")
    return {"token":create_token(user["id"]), "user":{"id":user["id"],"name":user["name"],"email":user["email"]}}

@app.get("/api/me")
def me(user=Depends(current_user)):
    return user

@app.post("/api/chat")
async def chat(data: ChatIn, user=Depends(current_user)):
    context = ""
    if data.document_id:
        with connect() as c:
            doc = c.execute("SELECT extracted_text FROM documents WHERE id=? AND user_id=?",
                            (data.document_id,user["id"])).fetchone()
        if not doc:
            raise HTTPException(404, "Document not found.")
        context = doc["extracted_text"]
    answer = await ask_ai(data.message, data.mode, context)
    with connect() as c:
        c.execute("INSERT INTO activity(user_id,kind,detail) VALUES(?,?,?)",
                  (user["id"], "chat", data.mode))
    return {"answer":answer, "mode":data.mode, "provider":os.getenv("AI_PROVIDER","demo")}

@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...), user=Depends(current_user)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")
    raw = await file.read()
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, f"File is too large. Maximum size is {MAX_BYTES//(1024*1024)} MB.")
    try:
        reader = PdfReader(BytesIO(raw))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception:
        raise HTTPException(400, "Could not read this PDF. Try a text-based PDF.")
    if not text.strip():
        raise HTTPException(400, "No selectable text found. Scanned PDFs need OCR.")
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(file.filename).name)[:100]
    stored = f"{uuid.uuid4().hex}.pdf"
    (UPLOAD_DIR / stored).write_bytes(raw)
    with connect() as c:
        cur = c.execute("INSERT INTO documents(user_id,filename,stored_name,extracted_text) VALUES(?,?,?,?)",
                        (user["id"], safe_name, stored, text[:250000]))
        doc_id = cur.lastrowid
        c.execute("INSERT INTO activity(user_id,kind,detail) VALUES(?,?,?)",(user["id"],"upload",safe_name))
    return {"id":doc_id,"filename":safe_name,"characters":len(text)}

@app.get("/api/documents")
def documents(user=Depends(current_user)):
    with connect() as c:
        rows = c.execute("SELECT id,filename,created_at,length(extracted_text) AS characters FROM documents WHERE user_id=? ORDER BY id DESC",
                         (user["id"],)).fetchall()
    return [dict(r) for r in rows]

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int, user=Depends(current_user)):
    with connect() as c:
        doc = c.execute("SELECT stored_name FROM documents WHERE id=? AND user_id=?",(doc_id,user["id"])).fetchone()
        if not doc: raise HTTPException(404,"Document not found.")
        c.execute("DELETE FROM documents WHERE id=?",(doc_id,))
    try: (UPLOAD_DIR / doc["stored_name"]).unlink(missing_ok=True)
    except OSError: pass
    return {"ok":True}

@app.post("/api/notes")
async def notes(data: ChatIn, user=Depends(current_user)):
    context = ""
    if data.document_id:
        with connect() as c:
            doc = c.execute("SELECT extracted_text FROM documents WHERE id=? AND user_id=?",(data.document_id,user["id"])).fetchone()
        if not doc: raise HTTPException(404,"Document not found.")
        context = doc["extracted_text"]
    return {"notes":await ask_ai(data.message or "Create revision notes.", "notes", context)}

@app.get("/api/tasks")
def get_tasks(user=Depends(current_user)):
    with connect() as c:
        rows = c.execute("SELECT * FROM tasks WHERE user_id=? ORDER BY completed,due_date,id DESC",(user["id"],)).fetchall()
    return [dict(r) for r in rows]

@app.post("/api/tasks")
def add_task(data: TaskIn, user=Depends(current_user)):
    with connect() as c:
        cur = c.execute("INSERT INTO tasks(user_id,title,subject,due_date) VALUES(?,?,?,?)",
                        (user["id"],data.title.strip(),data.subject,data.due_date))
        row = c.execute("SELECT * FROM tasks WHERE id=?",(cur.lastrowid,)).fetchone()
    return dict(row)

@app.patch("/api/tasks/{task_id}")
def toggle_task(task_id: int, user=Depends(current_user)):
    with connect() as c:
        row = c.execute("SELECT completed FROM tasks WHERE id=? AND user_id=?",(task_id,user["id"])).fetchone()
        if not row: raise HTTPException(404,"Task not found.")
        new = 0 if row["completed"] else 1
        c.execute("UPDATE tasks SET completed=? WHERE id=?",(new,task_id))
    return {"id":task_id,"completed":new}

@app.delete("/api/tasks/{task_id}")
def remove_task(task_id: int, user=Depends(current_user)):
    with connect() as c:
        cur = c.execute("DELETE FROM tasks WHERE id=? AND user_id=?",(task_id,user["id"]))
        if not cur.rowcount: raise HTTPException(404,"Task not found.")
    return {"ok":True}

@app.post("/api/quizzes/results")
def save_quiz(data: QuizSubmitIn, user=Depends(current_user)):
    if data.total < 1 or data.score < 0 or data.score > data.total:
        raise HTTPException(400,"Invalid score.")
    with connect() as c:
        c.execute("INSERT INTO quizzes(user_id,topic,score,total) VALUES(?,?,?,?)",
                  (user["id"],data.topic[:120],data.score,data.total))
    return {"ok":True}

@app.get("/api/progress")
def progress(user=Depends(current_user)):
    with connect() as c:
        tasks = c.execute("SELECT COUNT(*) total, SUM(completed) done FROM tasks WHERE user_id=?",(user["id"],)).fetchone()
        docs = c.execute("SELECT COUNT(*) n FROM documents WHERE user_id=?",(user["id"],)).fetchone()["n"]
        quizzes = c.execute("SELECT COUNT(*) n, COALESCE(AVG(100.0*score/total),0) avg FROM quizzes WHERE user_id=?",(user["id"],)).fetchone()
        activities = c.execute("SELECT kind,detail,created_at FROM activity WHERE user_id=? ORDER BY id DESC LIMIT 8",(user["id"],)).fetchall()
    return {"tasks_total":tasks["total"] or 0,"tasks_done":tasks["done"] or 0,
            "documents":docs,"quizzes":quizzes["n"],"average_quiz_percent":round(quizzes["avg"],1),
            "recent":[dict(a) for a in activities]}
