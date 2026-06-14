from pathlib import Path
from qdrant_client import QdrantClient

BASE_DIR = Path(__file__).resolve().parent.parent

QDRANT_PATH = BASE_DIR / "qdrant_storage"

_client = None


def get_qdrant_client():

    global _client

    if _client is None:

        print("Creating Qdrant Client...")

        _client = QdrantClient(
            path=str(QDRANT_PATH)
        )

    return _client