from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    mode: str = "tutor"
    document_id: int | None = None

class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    subject: str = Field(default="", max_length=80)
    due_date: str = Field(default="", max_length=30)

class QuizSubmitIn(BaseModel):
    topic: str
    score: int
    total: int
