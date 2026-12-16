"""diwan: search Arabic and English documents together, and answer with checked citations."""

from .answer import Answer, Citation, ask
from .documents import Passage, load_folder, split_sentences
from .glossary import Glossary
from .retriever import Hit, Retriever

__version__ = "0.1.0"
__all__ = [
    "Answer",
    "Citation",
    "Glossary",
    "Hit",
    "Passage",
    "Retriever",
    "ask",
    "load_folder",
    "split_sentences",
]
