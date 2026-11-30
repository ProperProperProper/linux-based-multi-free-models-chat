"""CPU Transformers specialists used when NVIDIA NIM is unavailable."""
from sentence_transformers import SentenceTransformer
import torch

class TransformerSpecialists:
    def __init__(self):
        self.encoder = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu",
            local_files_only=True,
        )

    def embed(self, text):
        return self.encoder.encode(text, normalize_embeddings=True).tolist()

    def rerank(self, query, passages, limit=5):
        if not passages:
            return []
        vectors = self.encoder.encode([query, *passages], normalize_embeddings=True, convert_to_tensor=True)
        scores = torch.mv(vectors[1:], vectors[0])
        order = torch.argsort(scores, descending=True).tolist()
        return [passages[i] for i in order[:limit]]

_INSTANCE = None

def get_specialists():
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = TransformerSpecialists()
    return _INSTANCE
