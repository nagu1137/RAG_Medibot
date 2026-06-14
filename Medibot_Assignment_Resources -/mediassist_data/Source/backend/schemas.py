from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class ChatRequest(BaseModel):
    question: str
    role: str


class ChatResponse(BaseModel):
    answer: str
    sources: list
    retrieval_type: str
    role: str