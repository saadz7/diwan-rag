"""Hybrid retrieval: BM25 over terms, cosine over character trigrams, fused by rank."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass

from . import text as tx
from .documents import Passage
from .glossary import Concept, Glossary

Embed = Callable[[Sequence[str]], Sequence[Sequence[float]]]


@dataclass(frozen=True)
class Hit:
    passage: Passage
    score: float
    coverage: float
    """Share of the question's information found in the passage, 0 to 1. Comparable between questions,
    unlike ``score``."""


class BM25:
    def __init__(self, documents: Iterable[list[str]], k1: float = 1.2, b: float = 0.75) -> None:
        self.counts = [Counter(d) for d in documents]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / max(1, len(self.lengths)) or 1.0
        self.k1, self.b = k1, b
        self.frequency = Counter(t for c in self.counts for t in c)

    def idf(self, term: str) -> float:
        n = self.frequency[term]
        return math.log(1 + (len(self.counts) - n + 0.5) / (n + 0.5))

    def phrase(self, index: int, phrase: Sequence[str]) -> float:
        counts = self.counts[index]
        norm = self.k1 * (1 - self.b + self.b * self.lengths[index] / self.average)
        return sum(
            self.idf(t) * counts[t] * (self.k1 + 1) / (counts[t] + norm) for t in phrase if t in counts
        )

    def scores(self, concepts: Sequence[Concept], weight: float) -> list[float]:
        """Each concept scores once, in its best wording, so long synonym lists gain nothing."""
        return [
            sum(
                max([self.phrase(i, c.asked), *(weight * self.phrase(i, a) for a in c.alternatives)])
                for c in concepts
            )
            for i in range(len(self.counts))
        ]


class TrigramIndex:
    def __init__(self, documents: Sequence[str]) -> None:
        grams = [Counter(tx.trigrams(d)) for d in documents]
        seen = Counter(g for c in grams for g in c)
        self.idf = {g: math.log((1 + len(grams)) / (1 + n)) + 1 for g, n in seen.items()}
        self.vectors = [self._vector(c) for c in grams]

    def _vector(self, counts: Counter[str]) -> dict[str, float]:
        vector = {g: (1 + math.log(n)) * self.idf[g] for g, n in counts.items() if g in self.idf}
        size = math.sqrt(sum(v * v for v in vector.values())) or 1.0
        return {g: v / size for g, v in vector.items()}

    def scores(self, question: str) -> list[float]:
        query = self._vector(Counter(tx.trigrams(question)))
        return [sum(w * v.get(g, 0.0) for g, w in query.items()) for v in self.vectors]


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    size = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b, strict=True)) / size if size else 0.0


class Retriever:
    def __init__(
        self,
        passages: Sequence[Passage],
        *,
        glossary: Glossary | None = None,
        use_trigrams: bool = True,
        tokenize: Callable[[str], list[str]] = tx.terms,
        embed: Embed | None = None,
        synonym_weight: float = 0.8,
        rank_constant: int = 60,
    ) -> None:
        """``embed`` adds a vector ranking. Any function from texts to vectors will do."""
        if not passages:
            raise ValueError("nothing to index")
        self.passages = list(passages)
        self.glossary = glossary or Glossary()
        self.tokenize = tokenize
        self.synonym_weight = synonym_weight
        self.rank_constant = rank_constant
        full = [f"{p.title}. {p.text}" for p in self.passages]
        self.bm25 = BM25(tokenize(t) for t in full)
        self.trigrams = TrigramIndex(full) if use_trigrams else None
        self.embed = embed
        self.vectors = embed(full) if embed else None

    def search(self, question: str, k: int = 5) -> list[Hit]:
        concepts = self.glossary.concepts(self.tokenize(question))
        rankings = [self.bm25.scores(concepts, self.synonym_weight)]
        if self.trigrams:
            reworded = " ".join(t for c in concepts for a in c.alternatives for t in a)
            pairs = zip(self.trigrams.scores(question), self.trigrams.scores(reworded), strict=True)
            rankings.append([max(direct, self.synonym_weight * other) for direct, other in pairs])
        if self.embed and self.vectors is not None:
            query = self.embed([question])[0]
            rankings.append([_cosine(query, v) for v in self.vectors])

        fused: dict[int, float] = defaultdict(float)
        for scores in rankings:
            order = sorted((i for i, s in enumerate(scores) if s > 0), key=lambda i: -scores[i])
            for rank, i in enumerate(order, 1):
                fused[i] += 1 / (self.rank_constant + rank)
        # Equal fused scores are common in short lists; BM25 breaks the tie.
        best = sorted(fused, key=lambda i: (-fused[i], -rankings[0][i], i))[:k]
        return [Hit(self.passages[i], fused[i], self._coverage(i, concepts)) for i in best]

    def _coverage(self, index: int, concepts: Sequence[Concept]) -> float:
        counts = self.bm25.counts[index]
        importance = [max(self.bm25.idf(t) for t in c.asked) for c in concepts]
        found = [
            max(sum(t in counts for t in phrase) / len(phrase) for phrase in [c.asked, *c.alternatives])
            for c in concepts
        ]
        total = sum(importance)
        return sum(w * f for w, f in zip(importance, found, strict=True)) / total if total else 0.0
