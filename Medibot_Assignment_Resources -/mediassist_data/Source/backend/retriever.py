"""
retriever.py

Purpose:
--------
1. Load existing Qdrant collection
2. Apply RBAC filtering
3. Perform Hybrid Search
4. Return Top-K documents

Run:
-----
python backend/retriever.py
"""

from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
)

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

QDRANT_PATH = BASE_DIR / "qdrant_storage"


# =====================================================
# ROLE ACCESS MATRIX
# =====================================================


from rbac import ROLE_ACCESS

# =====================================================
# LOAD EMBEDDINGS
# =====================================================

print("Loading Dense Embedding Model...")

dense_embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5"
)

print("Dense Embedding Model Ready")

print("Loading Sparse Embedding Model...")

sparse_embeddings = FastEmbedSparse(
    model_name="Qdrant/bm25"
)

print("Sparse Embedding Model Ready")


# =====================================================
# CONNECT TO QDRANT
# =====================================================



print(
    f"Connected to collection: {COLLECTION_NAME}"
)
from qdrant_store import get_qdrant_client

def get_vectorstore():

    client = get_qdrant_client()

    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=dense_embeddings,
        sparse_embedding=sparse_embeddings,
        retrieval_mode=RetrievalMode.HYBRID,
    )

    return vectorstore


# =====================================================
# RBAC FILTER
# =====================================================

def build_role_filter(role: str) -> Filter:
    """
    Build RBAC filter based on role.

    NOTE:
    Metadata is stored inside:

        payload["metadata"]

    Therefore filter key must be:

        metadata.collection
    """

    allowed_collections = ROLE_ACCESS[role]

    conditions = [
        FieldCondition(
            key="metadata.collection",
            match=MatchValue(value=collection)
        )
        for collection in allowed_collections
    ]

    role_filter = Filter(
        should=conditions
    )

    return role_filter


# =====================================================
# RETRIEVAL
# =====================================================

def retrieve_documents(
    query: str,
    role: str,
    k: int = 10,
):
    """
    Hybrid Search + RBAC

    Steps:
    ------
    1. Build role filter
    2. Restrict search to allowed collections
    3. Execute Hybrid Search
    4. Return Top-K documents
    """

    role_filter = build_role_filter(role)

    print("\n========== RBAC ==========")

    print(f"Role: {role}")

    print(
        f"Allowed Collections: {ROLE_ACCESS[role]}"
    )

    print("\nGenerated Filter:")

    print(role_filter)

    print("\n========== SEARCH ==========")

    print(f"Query: {query}")

    print(f"Top K: {k}")
    vectorstore = get_vectorstore()
    docs = vectorstore.similarity_search(
        query=query,
        k=k,
        filter=role_filter,
    )

    print(
        f"\nRetrieved {len(docs)} documents"
    )

    return docs


# =====================================================
# TEST
# =====================================================

if __name__ == "__main__":

    role = "nurse"

    query = "social media policy"

    docs = retrieve_documents(
        query=query,
        role=role,
        k=10,
    )

    for rank, doc in enumerate(
        docs,
        start=1,
    ):

        print("\n" + "=" * 80)

        print(f"Rank #{rank}")

        print("\nCollection:")

        print(
            doc.metadata.get(
                "collection",
                "N/A"
            )
        )

        print("\nRoles:")

        print(
            doc.metadata.get(
                "access_roles",
                []
            )
        )

        print("\nContent:")

        print(
            doc.page_content[:300]
        )

        print()


