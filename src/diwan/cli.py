from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .answer import ask
from .documents import load_folder
from .glossary import Glossary
from .retriever import Retriever


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="diwan", description="Search Arabic and English documents.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("search", "find passages"), ("ask", "answer with Claude and cite sentences")):
        command = commands.add_parser(name, help=text)
        command.add_argument("folder")
        command.add_argument("question")
        command.add_argument("-k", type=int, default=3, help="number of passages")
        if name == "ask":
            command.add_argument("--model", default="claude-opus-5-5")
    args = parser.parse_args(argv)

    # Windows consoles often default to a code page without Arabic.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        retriever = Retriever(load_folder(args.folder), glossary=Glossary.office())
    except OSError as exc:
        print(f"diwan: {exc}", file=sys.stderr)
        return 2

    if args.command == "search":
        for hit in retriever.search(args.question, args.k):
            print(f"[{hit.passage.id}] {hit.passage.title}  (coverage {hit.coverage:.0%})")
            print(f"    {hit.passage.text}\n")
        return 0

    try:
        import anthropic
    except ImportError:
        print('diwan: "ask" needs the SDK: pip install anthropic', file=sys.stderr)
        return 2
    answer = ask(anthropic.Anthropic(), args.question, retriever, model=args.model, k=args.k)
    print(answer.text)
    for c in answer.citations:
        print(f"\n  [{c.passage.id}] {c.quote}")
    if answer.unsupported_numbers:
        print(f"\nCheck these figures, no cited sentence contains them: {answer.unsupported_numbers}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
