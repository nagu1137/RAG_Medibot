"""
build_vectorstore.py

Purpose:
--------
1. Load documents from ingestion.py
2. Create dense embeddings
3. Create sparse embeddings (BM25)
4. Create Qdrant Hybrid Index
5. Persist index locally

Run:
----
python backend/build_vectorstore.py
"""

from importlib.resources import path
from pathlib import Path

from ingestion import ingest_directory

from qdrant_client import QdrantClient

from langchain_qdrant import (
    QdrantVectorStore,
    FastEmbedSparse,
    RetrievalMode,
)

from langchain_huggingface import HuggingFaceEmbeddings


# =====================================================
# CONFIG
# =====================================================

COLLECTION_NAME = "mediassist_docs"

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "mediassist_data"

QDRANT_PATH = BASE_DIR / "qdrant_storage"


# =====================================================
# LOAD DOCUMENTS
# =====================================================

print("\nLoading documents...")

documents = ingest_directory(str(DATA_DIR))

print(f"Loaded {len(documents)} chunks")


# =====================================================
# EMBEDDING MODELS
# =====================================================

print("\nLoading Dense Embedding Model...")

dense_embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5"
)

print("Dense Embedding Model Ready")


print("\nLoading Sparse Embedding Model...")

sparse_embeddings = FastEmbedSparse(
    model_name="Qdrant/bm25"
)

print("Sparse Embedding Model Ready")


# =====================================================
# QDRANT
# =====================================================


print(f"\nQdrant Storage: {QDRANT_PATH}")


# =====================================================
# BUILD HYBRID INDEX
# =====================================================

print("\nCreating Hybrid Index...")

vectorstore = QdrantVectorStore.from_documents(
    documents=documents,

    embedding=dense_embeddings,

    sparse_embedding=sparse_embeddings,
    path=QDRANT_PATH,

    collection_name=COLLECTION_NAME,

    retrieval_mode=RetrievalMode.HYBRID,
)

print("\nHybrid Index Created Successfully")

print(f"Collection Name: {COLLECTION_NAME}")
print(f"Total Chunks Indexed: {len(documents)}")

print("\nSample Metadata:")
print(documents[0].metadata)