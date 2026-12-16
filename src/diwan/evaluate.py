"""Recall and rank over a labelled question set, for comparing configurations."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .retriever import Retriever

Question = tuple[str, str | None]


@dataclass(frozen=True)
class Metrics:
    recall_at_1: float
    recall_at_3: float
    reciprocal_rank: float
    missed: list[str]
    """Questions whose answer was not in the first three passages."""


def evaluate(retriever: Retriever, questions: Sequence[Question], k: int = 10) -> Metrics:
    ranks = []
    missed = []
    for question, title in questions:
        titles = [h.passage.title for h in retriever.search(question, k)]
        rank = titles.index(title) + 1 if title in titles else None
        ranks.append(rank)
        if rank is None or rank > 3:
            missed.append(question)
    n = len(ranks)
    return Metrics(
        recall_at_1=sum(r == 1 for r in ranks) / n,
        recall_at_3=sum(r is not None and r <= 3 for r in ranks) / n,
        reciprocal_rank=sum(1 / r for r in ranks if r) / n,
        missed=missed,
    )
