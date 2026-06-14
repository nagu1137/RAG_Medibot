"""
ingest_documents.py

Component 1: Document Ingestion using Docling + HybridChunker

Responsibilities:
1. Parse PDFs/Markdown with structure awareness.
2. Preserve headings, tables and document hierarchy.
3. Chunk hierarchically using HybridChunker.
4. Attach RBAC metadata.
5. Produce LangChain Document objects ready for Qdrant.
"""

from pathlib import Path

from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker

from langchain_core.documents import Document


# --------------------------------------------------
# RBAC MAPPING
# --------------------------------------------------
# Used to populate access_roles metadata.
# This metadata will later be used in Qdrant filters.
# --------------------------------------------------

ROLE_MAPPING = {
    "general": [
        "doctor",
        "nurse",
        "billing_executive",
        "technician",
        "admin"
    ],

    "clinical": [
        "doctor",
        "admin"
    ],

    "nursing": [
        "nurse",
        "doctor",
        "admin"
    ],

    "billing": [
        "billing_executive",
        "admin"
    ],

    "equipment": [
        "technician",
        "admin"
    ]
}


# --------------------------------------------------
# INITIALIZE DOCLING COMPONENTS
# --------------------------------------------------

converter = DocumentConverter()

chunker = HybridChunker(
    max_tokens=400,
    merge_peers=True
)


# --------------------------------------------------
# HELPER
# --------------------------------------------------

def determine_chunk_type(chunk_text: str) -> str:
    """
    Very basic chunk type detection.

    Later you can improve this using
    Docling's structured nodes.
    """

    if "|" in chunk_text:
        return "table"

    return "text"


# --------------------------------------------------
# PROCESS SINGLE FILE
# --------------------------------------------------

def process_file(
    file_path: str,
    collection_name: str
):
    """
    Convert one PDF/MD into LangChain Documents.

    Parameters
    ----------
    file_path:
        PDF or Markdown file

    collection_name:
        general / clinical / nursing /
        billing / equipment
    """

    docs = []

    # ----------------------------------------------
    # Parse document using Docling
    # ----------------------------------------------

    result = converter.convert(file_path)

    docling_document = result.document

    # ----------------------------------------------
    # Hierarchical Chunking
    # ----------------------------------------------

    chunks = chunker.chunk(
        docling_document
    )

    # ----------------------------------------------
    # Convert every chunk into a LangChain Document
    # ----------------------------------------------

    for chunk in chunks:

        # HybridChunker contextualize() prepends
        # parent headings automatically.
        #
        # Example:
        #
        # Drug Dosage Guidelines
        # Paracetamol...
        #
        # This is exactly what assignment wants.

        chunk_text = chunker.contextualize(chunk)

        # Heading context
        headings = getattr(
            chunk.meta,
            "headings",
            []
        )

        section_title = (
            headings[-1]
            if headings
            else "Unknown Section"
        )

        metadata = {

            # Original file
            "source_document":
                Path(file_path).name,

            # Required by assignment
            "collection":
                collection_name,

            # RBAC metadata
            "access_roles":
                ROLE_MAPPING[
                    collection_name
                ],

            # Section heading
            "section_title":
                section_title,

            # text/table/etc
            "chunk_type":
                determine_chunk_type(
                    chunk_text
                )
        }

        docs.append(
            Document(
                page_content=chunk_text,
                metadata=metadata
            )
        )

    return docs


# --------------------------------------------------
# PROCESS ENTIRE DATASET
# --------------------------------------------------

def ingest_directory(
    root_directory: str
):
    """
    Expected structure:

    data/
        general/
        clinical/
        nursing/
        billing/
        equipment/

    Returns:
        List[Document]
    """

    all_docs = []

    root = Path(root_directory)

    collections = [
        "general",
        "clinical",
        "nursing",
        "billing",
        "equipment"
    ]

    for collection in collections:

        collection_dir = root / collection

        if not collection_dir.exists():
            continue

        for file in collection_dir.iterdir():

            if file.suffix.lower() not in [
                ".pdf",
                ".md"
            ]:
                continue

            print(
                f"Processing: {file.name}"
            )

            docs = process_file(
                file_path=str(file),
                collection_name=collection
            )

            all_docs.extend(docs)

    return all_docs


# --------------------------------------------------
# TEST
# --------------------------------------------------
from pathlib import Path

if __name__ == "__main__":
    print("__main__")
    BASE_DIR = Path(__file__).resolve().parent.parent

    DATA_DIR = BASE_DIR / "data" / "mediassist_data"
    print(DATA_DIR)
    print(DATA_DIR.exists())
    documents = ingest_directory(str(DATA_DIR))


    print(
        f"\nCreated {len(documents)} chunks"
    )

    print("\nSample Chunk:\n")
    print(
        documents[0].page_content[:500]
    )

    print("\nMetadata:\n")
    print(
        documents[0].metadata
    )