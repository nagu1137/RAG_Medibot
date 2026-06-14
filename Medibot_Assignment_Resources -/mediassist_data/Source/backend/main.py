from fastapi import FastAPI
from fastapi import HTTPException
from pathlib import Path
import sqlite3
import os

from schemas import (
    LoginRequest,
    ChatRequest
)

from auth import USERS
from rbac import ROLE_ACCESS
from rag_pipeline import answer_question


app = FastAPI(
    title="MediBot",
    version="1.0"
)

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
@app.post("/login")
def login(
    request: LoginRequest
):

    user = USERS.get(
        request.username
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid username"
        )

    if (
        user["password"]
        != request.password
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid password"
        )

    return {
        "username":
            request.username,

        "role":
            user["role"]
    }
@app.get(
    "/collections/{role}"
)
def collections(
    role: str
):

    if role not in ROLE_ACCESS:

        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    return {
        "role":
            role,

        "collections":
            ROLE_ACCESS[role]
    }

@app.post("/chat")
def chat(
    request: ChatRequest
):

    response = answer_question(
        question=request.question,
        role=request.role
    )

    response["role"] = (
        request.role
    )

    return response

BASE_DIR = Path(__file__).resolve().parent.parent


def check_system_status():

    qdrant_path = (
        BASE_DIR
        / "qdrant_storage"
    )

    db_path = (
        BASE_DIR
        / "data"   
        / "mediassist_data"
        / "db"
        / "mediassist.db"
    )

    qdrant_exists = qdrant_path.exists()

    db_exists = db_path.exists()

    return {
        "qdrant": qdrant_exists,
        "database": db_exists,
        "vectorstore": qdrant_exists,
        "vectorstore_ready": qdrant_exists,
        "llm": bool(
            os.getenv(
                "GROQ_API_KEY"
            )
        ),
        "db_path": str(db_path)
    }


@app.get("/system-status")
def system_status():

    return check_system_status()



import subprocess
from pathlib import Path

@app.post("/build-vectorstore")
def build_vectorstore():

    qdrant_path = (
        BASE_DIR
        / "qdrant_storage"
    )

    if qdrant_path.exists():

        return {
            "success": True,
            "already_exists": True,
            "status":
                "Vector store already exists."
        }

    script_path = (
        BASE_DIR
        / "backend"
        / "build_vectorstore.py"
    )

    subprocess.Popen(
        [
            "python",
            str(script_path)
        ]
    )

    return {
        "success": True,
        "already_exists": False,
        "status":
            "Vector store build started."
    }
