"""Measure each part of the retriever on the handbook. No API key needed.

python examples/benchmark.py
"""

from pathlib import Path

from questions import GROUPS, HELD_OUT, UNANSWERABLE

from diwan import Glossary, Retriever, load_folder
from diwan.evaluate import evaluate
from diwan.text import words

passages = load_folder(Path(__file__).with_name("handbook"))
glossary = Glossary.office()
CONFIGURATIONS = {
    "BM25 on plain words": Retriever(passages, tokenize=words, use_trigrams=False),
    "+ Arabic and English terms": Retriever(passages, use_trigrams=False),
    "+ character trigrams": Retriever(passages),
    "+ glossary": Retriever(passages, glossary=glossary),
}

print(f"{len(passages)} passages. Each cell is recall@1 / recall@3.")
for title, groups in (("Development questions", GROUPS), ("Held-out questions", HELD_OUT)):
    heading = f"{title} ({sum(len(q) for q in groups.values())})"
    print(f"\n{heading:<30}" + "".join(f"{g:>14}" for g in groups))
    for name, retriever in CONFIGURATIONS.items():
        cells = [evaluate(retriever, questions) for questions in groups.values()]
        print(f"{name:<30}" + "".join(f"{m.recall_at_1:>7.0%} /{m.recall_at_3:>5.0%}" for m in cells))
    for questions in groups.values():
        for question in evaluate(CONFIGURATIONS["+ glossary"], questions).missed:
            print("   not in the first three:", question)


def coverage(question):
    hits = CONFIGURATIONS["+ glossary"].search(question, 1)
    return hits[0].coverage if hits else 0.0


everything = [q for groups in (GROUPS, HELD_OUT) for qs in groups.values() for q, _ in qs]
answerable = sorted(coverage(q) for q in everything)
hopeless = [coverage(q) for q, _ in UNANSWERABLE]
print(f"\nCoverage of the best passage ({len(answerable)} answerable, {len(hopeless)} not)")
print(f"   answerable    lowest {answerable[0]:.2f}, median {answerable[len(answerable) // 2]:.2f}")
print(f"   unanswerable  highest {max(hopeless):.2f}")
