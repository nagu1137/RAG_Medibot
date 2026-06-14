"""
test_reranker.py
"""

from retriever import retrieve_documents
from reranker import Reranker


query = (
    "social media policy"
)

role = "nurse"

retrieved_docs = retrieve_documents(
    query=query,
    role=role,
    k=10
)

print(
    f"\nRetrieved "
    f"{len(retrieved_docs)} docs"
)

reranker = Reranker()

top_docs = reranker.rerank(
    query=query,
    documents=retrieved_docs,
    top_k=3
)

print(
    "\n===== FINAL DOCS ====="
)

for rank, doc in enumerate(
    top_docs,
    start=1
):

    print(
        "\n" + "=" * 70
    )

    print(
        f"Rank {rank}"
    )

    print(
        f"Collection: "
        f"{doc.metadata.get('collection')}"
    )

    print(
        f"Source: "
        f"{doc.metadata.get('source_document')}"
    )

    print(
        f"Section: "
        f"{doc.metadata.get('section_title')}"
    )

    print(
        "\nContent:"
    )

    print(
        doc.page_content[:300]
    )