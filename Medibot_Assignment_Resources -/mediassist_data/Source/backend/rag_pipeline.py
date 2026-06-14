from retriever import retrieve_documents
from reranker import Reranker
from sql_rag import sql_rag_chain
from llm import llm


reranker = Reranker()


def is_sql_question(question: str):

    keywords = [
        "how many",
        "count",
        "total",
        "average",
        "sum",
        "highest",
        "lowest",
        "claims",
        "tickets",
        "insurer",
        "department",
        "category",
        "campus"
    ]

    q = question.lower()

    return any(
        keyword in q
        for keyword in keywords
    )


def hybrid_rag_chain(
    question: str,
    role: str
):

    docs = retrieve_documents(
        query=question,
        role=role,
        k=10
    )

    docs = reranker.rerank(
        query=question,
        documents=docs,
        top_k=3
    )

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    prompt = f"""
Answer ONLY from the provided context.

Context:
{context}

Question:
{question}

If the answer is not present,
say you could not find it.
"""

    response = llm.invoke(prompt)

    sources = []

    for doc in docs:

        sources.append(
            {
                "source_document":
                    doc.metadata.get(
                        "source_document"
                    ),

                "section_title":
                    doc.metadata.get(
                        "section_title"
                    ),

                "collection":
                    doc.metadata.get(
                        "collection"
                    )
            }
        )

    return {
        "answer":
            response.content,

        "sources":
            sources,

        "retrieval_type":
            "hybrid_rag"
    }


def answer_question(
    question: str,
    role: str
):

    if is_sql_question(question):

        return sql_rag_chain(
            question,
            role
        )

    return hybrid_rag_chain(
        question,
        role
    )