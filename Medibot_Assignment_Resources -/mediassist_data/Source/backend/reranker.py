"""
reranker.py

Purpose:
---------
1. Receive documents from Hybrid Retrieval
2. Score each document against query
3. Sort by relevance
4. Return top N documents
"""

from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"
    ):
        print(
            f"Loading Reranker Model: {model_name}"
        )

        self.model = CrossEncoder(
            model_name
        )

        print(
            "Reranker Ready"
        )

    def rerank(
        self,
        query,
        documents,
        top_k=3
    ):
        """
        Parameters
        ----------
        query : str

        documents : List[Document]

        top_k : int

        Returns
        -------
        Top reranked documents
        """

        if not documents:
            return []

        pairs = [
            (
                query,
                doc.page_content
            )
            for doc in documents
        ]

        scores = self.model.predict(
            pairs
        )

        ranked_docs = sorted(
            zip(documents, scores),
            key=lambda x: x[1],
            reverse=True
        )

        print(
            "\n===== RERANK SCORES ====="
        )

        for idx, (
            doc,
            score
        ) in enumerate(
            ranked_docs,
            start=1
        ):
            print(
                f"{idx}. "
                f"{score:.4f} | "
                f"{doc.metadata.get('collection')}"
            )

        return [
            doc
            for doc, score
            in ranked_docs[:top_k]
        ]