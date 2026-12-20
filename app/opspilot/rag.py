"""Tiny retrieval layer: embeds runbooks once and finds the closest ones for an alert."""
import glob
import os
from dataclasses import dataclass

from .bedrock import BedrockClient
from .config import settings


@dataclass
class Doc:
    name: str
    text: str
    vector: list[float]


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    na = sum(x * x for x in a) ** 0.5 or 1.0
    nb = sum(y * y for y in b) ** 0.5 or 1.0
    return dot / (na * nb)


class RunbookStore:
    def __init__(self, client: BedrockClient, runbook_dir: str | None = None) -> None:
        self.client = client
        self.docs: list[Doc] = []
        for path in sorted(glob.glob(os.path.join(runbook_dir or settings.runbook_dir, "*.md"))):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            self.docs.append(Doc(os.path.basename(path), text, client.embed(text)))

    def search(self, query: str, k: int = 2) -> list[Doc]:
        qv = self.client.embed(query)
        return sorted(self.docs, key=lambda d: _cosine(qv, d.vector), reverse=True)[:k]
