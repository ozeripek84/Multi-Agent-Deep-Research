"""The library: one document per file, found by meaning and by words."""

import re
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import yaml

from research_team import config


@dataclass(frozen=True)
class Document:
    id: str
    date: str
    kind: str
    title: str
    text: str

    def show(self) -> str:
        return f"[{self.id}] {self.title} ({self.kind}, {self.date})\n{self.text}"


@lru_cache(maxsize=1)
def documents() -> dict[str, Document]:
    found = {}
    for path in sorted(config.LIBRARY.glob("*.md")):
        _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
        meta, (title, text) = yaml.safe_load(head), body.strip().split("\n", 1)
        doc = Document(
            meta.get("id", path.stem), str(meta["date"]), meta["kind"], title.lstrip("# "), text.strip()
        )
        found[doc.id] = doc
    return found


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class Index:
    """Two rankings, one by meaning (bge-small) and one by words (BM25), joined by their ranks."""

    def __init__(self) -> None:
        from fastembed import TextEmbedding

        self.docs = list(documents().values())
        self.model = TextEmbedding(config.EMBEDDING_MODEL, cache_dir=str(config.MODELS))
        self.vectors = np.array(list(self.model.passage_embed([f"{d.title}. {d.text}" for d in self.docs])))
        self.counts = [words(f"{d.title} {d.text}") for d in self.docs]

    def by_words(self, query: str) -> np.ndarray:
        n, average = len(self.docs), np.mean([len(c) for c in self.counts])
        score = np.zeros(n)
        for w in set(words(query)):
            tf = np.array([c.count(w) for c in self.counts])
            df = (tf > 0).sum()
            length = np.array([len(c) for c in self.counts]) / average
            score += (
                np.log(1 + (n - df + 0.5) / (df + 0.5)) * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length))
            )
        return score

    def search(self, query: str, k: int = config.TOP_K) -> list[Document]:
        meaning = self.vectors @ next(iter(self.model.query_embed(query)))
        points = np.zeros(len(self.docs))
        for score in (meaning, self.by_words(query)):
            points[np.argsort(-score)] += 1 / (60 + np.arange(len(self.docs)))
        return [self.docs[i] for i in np.argsort(-points)[:k]]


@lru_cache(maxsize=1)
def index() -> Index:
    return Index()


def search(query: str, k: int = config.TOP_K) -> list[Document]:
    return index().search(query, k)
