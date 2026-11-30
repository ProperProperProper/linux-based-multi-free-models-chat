"""Persistent MemT-style memory for hosted chat models.

The hosted API does not expose transformer hidden states, so this adapter feeds
stable text feature vectors through the vendored NativeMemoryBlock and keeps
the original text alongside the state for prompt retrieval.
"""
from pathlib import Path
import json
import hashlib
import torch
import sys
ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT / "memt-native-memory" / "src"))

from memt_memory import NativeMemoryBlock

STORE = ROOT / "memory_store.json"
DIM = 64

class PersistentMemory:
    def __init__(self):
        self.block = NativeMemoryBlock(model_dim=DIM, key_dim=16, value_dim=16, kv_heads=2, query_heads=2)
        self.state = self.block.initial_state(1)
        self.items = []
        self.transformer = None
        if STORE.exists():
            try:
                self.items = json.loads(STORE.read_text())
            except (OSError, json.JSONDecodeError):
                self.items = []

    def vector(self, text):
        values = []
        for index in range(DIM):
            digest = hashlib.blake2b(f"{index}:{text}".encode(), digest_size=4).digest()
            values.append((int.from_bytes(digest, "little") / 2**32) * 2 - 1)
        return torch.tensor(values, dtype=torch.float32)

    def remember(self, text):
        if not text.strip():
            return
        hidden = self.vector(text).view(1, 1, DIM)
        _, self.state = self.block(hidden, self.state, detach_state=True)
        self.items.append({"text": text[-4000:], "vector": self.vector(text).tolist()})
        self.items = self.items[-200:]
        STORE.write_text(json.dumps(self.items))

    def recall(self, query, limit=5):
        if not self.items:
            return []
        try:
            if self.transformer is None:
                from transformer_specialists import get_specialists
                self.transformer = get_specialists()
            return self.transformer.rerank(query, [item["text"] for item in self.items], limit)
        except Exception:
            pass
        q = self.vector(query)
        ranked = sorted(self.items, key=lambda item: float(torch.cosine_similarity(q, torch.tensor(item["vector"]), dim=0)), reverse=True)
        return [item["text"] for item in ranked[:limit]]
