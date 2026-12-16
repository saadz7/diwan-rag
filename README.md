# diwan-rag

[![tests](https://github.com/saadz7/diwan-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/saadz7/diwan-rag/actions/workflows/ci.yml)

**Search Arabic and English documents together, and answer with citations that are checked.**

Many offices in the Gulf keep some documents in Arabic and some in English, and people ask questions in
either. diwan finds the right passage across both languages, sends it to Claude, and checks the answer
against the sentences it cites.

```text
$ diwan search examples/handbook "What is the petty cash limit per branch?" -k 1
[handbook_ar.md#7] العهدة النقدية  (coverage 54%)
    الحد الأعلى للعهدة النقدية في كل فرع هو 3,000 درهم. ...
```

## Install

```bash
pip install git+https://github.com/saadz7/diwan-rag
```

Python 3.11+. Search has no dependencies and runs offline. `diwan ask` also needs `pip install anthropic`
and an `ANTHROPIC_API_KEY`.

```python
import anthropic
from diwan import Glossary, Retriever, ask, load_folder

retriever = Retriever(load_folder("documents"), glossary=Glossary.office())
answer = ask(anthropic.Anthropic(), "كم يوم إجازة سنوية لدي؟", retriever, model="claude-opus-5-5")

answer.text  # in the language of the question
answer.citations  # the passages and exact sentences it used
answer.unsupported_numbers  # figures that no cited sentence contains
```

## How well it works

Measured on a fictional staff handbook with 24 sections, 12 in each language, with no section translated.
Each cell is recall@1 / recall@3: how often the right section comes first, or in the first three.

**Held-out questions** (24, six per column)

| | en → en | ar → ar | en → ar | ar → en |
|---|---|---|---|---|
| BM25 on plain words | 83 / 83% | 83 / 100% | 0 / 0% | 0 / 0% |
| + Arabic and English terms | 100 / 100% | 100 / 100% | 0 / 0% | 0 / 0% |
| + character trigrams | 100 / 100% | 100 / 100% | 0 / 0% | 0 / 0% |
| + glossary | 100 / 100% | 100 / 100% | 67 / 83% | 83 / 83% |

**Development questions** (48, twelve per column)

| | en → en | ar → ar | en → ar | ar → en |
|---|---|---|---|---|
| BM25 on plain words | 58 / 75% | 67 / 83% | 0 / 0% | 0 / 0% |
| + Arabic and English terms | 92 / 100% | 83 / 92% | 0 / 0% | 0 / 0% |
| + character trigrams | 92 / 100% | 83 / 100% | 0 / 0% | 0 / 0% |
| + glossary | 92 / 100% | 100 / 100% | 100 / 100% | 100 / 100% |

Reproduce both with `python examples/benchmark.py`.

What these numbers say:

- Language handling does most of the work inside one language. Trigrams add little on this clean text.
- Across languages everything depends on the glossary. It scored 100% on the development questions and
  67 to 83% on the held-out ones. Expect the lower figure, or worse, until you add your own terms.
- The set is small, and the documents, questions and glossary share one author. Use it to compare settings,
  not as a promise about your documents.

## How it works

**Arabic first.** The same word is typed with or without hamza, vowel marks and final dots, in two sets of
digits, and with "the", "and" or "for" attached. [`text.py`](src/diwan/text.py) folds those variants
together, so `للعهده` finds `العهدة`.

**Two rankings, fused by rank.** BM25 over terms, plus cosine similarity over character trigrams, combined with
reciprocal rank fusion.

**Concepts, not word lists.** A glossary entry joins every wording of one idea in both languages. Each idea
scores once, in its best wording. An earlier version simply added the translated words to the query; long
synonym lists then crowded out the right answer and cut en → en recall@1 from 92% to 75%.

**Sentence-level citations.** Claude's smallest citable unit is one text block, so every sentence is sent as
its own block in a `search_result`
([docs](https://platform.claude.com/docs/en/build-with-claude/search-results)). A citation then points at a
sentence, not at a page.

**Answers are checked.** Citations are resolved against what was sent. Every figure in the answer must appear in
a cited sentence or in the question, whichever digits are used. Anything else is listed in
`unsupported_numbers`. This catches invented figures, not every kind of mistake.

## Your own vocabulary

```python
glossary = Glossary.parse("""
purchase order, PO | أمر شراء
delivery note      | إذن تسليم, مذكرة تسليم
""")
```

For open-ended text, use a multilingual embedding model as well. Pass any function from texts to vectors as
`Retriever(..., embed=my_function)` and it becomes a third ranking.

## Limits

- `.md` and `.txt` files only, one passage per heading.
- The index lives in memory and is rebuilt on start. That is fine for thousands of passages, not for millions.
- Light stemming ignores broken plurals (`عقد` and `عقود`). The glossary covers the common ones.
- `coverage` did not separate answerable from unanswerable questions well enough to use as a cut-off, so diwan
  leaves that decision to Claude, which is told to say when the documents have no answer.
- The answering code is tested with a scripted client. The tests do not call the live API.

## Develop

```bash
pip install -e ".[dev]"
pytest && ruff check . && ruff format --check .
```

MIT licensed.
