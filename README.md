# MediBot – Enterprise Healthcare RAG Assistant

## Overview
MediBot is an Enterprise Retrieval-Augmented Generation (RAG) Assistant for healthcare organizations.

### Features
- Document Upload & Ingestion
- Hybrid Search (Dense + Sparse Retrieval)
- Role-Based Access Control (RBAC)
- Cross Encoder Reranking
- SQL RAG for Structured Analytics
- FastAPI Backend
- Streamlit Frontend Dashboard
- Source Citations
- System Health Monitoring
- One-Click Vector Store Creation

## Architecture

### Document RAG
Question
-> RBAC Filter
-> Hybrid Search (Qdrant)
-> Reranker
-> Groq LLM
-> Answer + Sources

### SQL RAG
Question
-> Router
-> SQL Generation
-> SQLite
-> Groq LLM
-> Answer

## RBAC

| Role | Collections |
|------|-------------|
| doctor | general, clinical, nursing |
| nurse | general, nursing |
| billing_executive | general, billing |
| technician | general, equipment |
| admin | all collections |

## Installation

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create .env

```env
GROQ_API_KEY=YOUR_GROQ_API_KEY
```

## Document Ingestion

### Option 1 – Command Line

```bash
python backend/ingestion.py
```

### Option 2 – Application UI

1. Open Streamlit dashboard
2. Upload documents
3. Click Ingest Documents
4. Click Build Vector Store

Flow:

Upload Documents
-> Ingest Documents
-> Build Vector Store
-> Start Chatting

## Build Vector Store

Manual:

```bash
python backend/build_vectorstore.py
```

Or use the Streamlit UI button:

Build Vector Store

## Running the Application

### Start Backend

```bash
cd backend
uvicorn main:app
```

Swagger:

http://localhost:8000/docs

### Start Frontend

```bash
cd frontend
streamlit run app.py
```

UI:

http://localhost:8501

## Streamlit Dashboard

Sidebar:
- User Information
- Role Information
- Accessible Collections
- System Status
- Document Upload
- Ingest Documents
- Build Vector Store
- Logout

Main Area:
- Suggested Questions
- Chat Window
- Source Citations
- Chat History

## API Endpoints

GET /health
GET /system-status
POST /login
POST /chat
POST /build-vectorstore
GET /collections/{role}

## Demo Users

Admin:
admin.sys / admin123

Doctor:
dr.mehta / doctor123

Nurse:
nurse.priya / nurse123

Billing:
billing.ravi / billing123

Technician:
tech.anand / tech123

## Example Questions

### Hybrid RAG
- What is the social media policy?
- Explain discharge procedures.
- Show nursing documentation requirements.

### SQL RAG
- How many claims are pending?
- Which department has the most claims?
- How many maintenance tickets are escalated?

## Technologies

- FastAPI
- Streamlit
- LangChain
- Groq
- Qdrant
- SQLite
- Sentence Transformers
- Cross Encoder Reranker
- BM25 Retrieval
