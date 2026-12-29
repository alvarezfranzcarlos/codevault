"""Keyword retrieval (BM25) over the Markdown knowledge base."""

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

STOPWORDS = frozenset(
    "a an and are as at be by can cannot could did do does for from has have how i if in is it "
    "its long many me much my of on or our the their then there this to was we what when where "
    "which who will with would you your".split()
)


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str


class Retriever(Protocol):
    def search(self, query: str, limit: int = 3) -> list[Passage]: ...


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [_stem(word) for word in words if word not in STOPWORDS]


def _stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def load_passages(folder: Path) -> list[Passage]:
    """Split every file at its level-two headings: one section is one passage."""
    passages = []
    for path in sorted(folder.glob("*.md")):
        for section in re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
            title, _, body = section.partition("\n")
            slug = "-".join(re.findall(r"[a-z0-9]+", title.lower()))
            passages.append(Passage(f"{path.stem}/{slug}", title.strip(), body.strip()))
    return passages


class BM25Retriever:
    def __init__(self, passages: list[Passage], k1: float = 1.5, b: float = 0.75) -> None:
        if not passages:
            raise ValueError("The knowledge base is empty")
        self._passages = passages
        self._k1, self._b = k1, b
        self._counts = [Counter(tokenize(f"{p.title} {p.text}")) for p in passages]
        self._lengths = [sum(counts.values()) for counts in self._counts]
        self._average_length = sum(self._lengths) / len(passages)
        self._document_frequency = Counter(term for counts in self._counts for term in counts)

    def search(self, query: str, limit: int = 3) -> list[Passage]:
        terms = set(tokenize(query))
        scored = [(self._score(terms, i), p) for i, p in enumerate(self._passages)]
        matches = sorted((s for s in scored if s[0] > 0), key=lambda s: s[0], reverse=True)
        return [passage for _, passage in matches[:limit]]

    def _score(self, terms: set[str], index: int) -> float:
        counts, total = self._counts[index], len(self._passages)
        length_ratio = self._lengths[index] / self._average_length
        score = 0.0
        for term in terms & counts.keys():
            frequency = self._document_frequency[term]
            idf = math.log(1 + (total - frequency + 0.5) / (frequency + 0.5))
            tf = counts[term]
            norm = tf + self._k1 * (1 - self._b + self._b * length_ratio)
            score += idf * tf * (self._k1 + 1) / norm
        return score
