"""Turning Arabic and English text into comparable terms.

Arabic needs the most care. The same word is typed with or without hamza, vowel marks and
final dots, and clitics such as "the", "and" or "for the" are written as part of the word.
"""

from __future__ import annotations

import re
import unicodedata

_MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")  # vowels, Quranic signs, tatweel
_LETTERS = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",
        "ى": "ي",
        "ئ": "ي",
        "ؤ": "و",
        "ة": "ه",
        "ک": "ك",
        "ی": "ي",
        "٫": ".",
        "٬": ",",
    }
)
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_TOKEN = re.compile(r"\d+(?:[.,:]\d+)*|[a-z]+(?:'[a-z]+)?|[ء-ي]+")

_PREFIXES = ("وال", "بال", "كال", "فال", "ولل", "ال", "لل")
_SUFFIXES = ("ها", "ان", "ات", "ون", "ين", "يه", "ه", "ي")

STOPWORDS = frozenset(
    """
    a an and any are am as at be been by can could did do does for from get had has have how i if in into is
    it its many may me much must my need now of on or our should so that the their them then there they this
    to up us was we were what when where which who why will with would you your
    من الي علي في عن مع هو هي هذا هذه ذلك التي الذي ما ماذا متي اين كيف كم هل لا لم لن ان او ثم اي كل قد كان
    كانت يكون اذا عند عبر بعد قبل خلال حتي لدي لي نحن انا انت يمكن يمكنني يجب اما لو غير بين دون
    """.split()  # noqa: SIM905
)


def normalize(text: str) -> str:
    """Fold spelling variants. Works on any mix of Arabic and English."""
    text = unicodedata.normalize("NFKC", text).casefold()
    return _MARKS.sub("", text).translate(_LETTERS).translate(_DIGITS)


def stem_arabic(word: str) -> str:
    """Light stemming: strip attached particles and common endings, never the root."""
    if word.startswith("و") and len(word) > 4:
        word = word[1:]
    for prefix in _PREFIXES:
        if word.startswith(prefix) and len(word) - len(prefix) >= 2:
            word = word[len(prefix) :]
            break
    for suffix in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            break
    return word


def stem_english(word: str) -> str:
    word = word.removesuffix("'s")
    for suffix, replacement in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3 and not word.endswith("ss"):
            word = word[: -len(suffix)] + replacement
            break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "sle":
        word = word[:-1]
    return word.removesuffix("e") if len(word) > 3 else word


def words(text: str) -> list[str]:
    """Plain lower-case words, with no language handling. The baseline in the evaluation."""
    return re.findall(r"\w+", text.lower())


def terms(text: str) -> list[str]:
    result = []
    for token in _TOKEN.findall(normalize(text)):
        if token in STOPWORDS:
            continue
        if token[0].isdigit():
            result.append(token.replace(",", ""))
        elif token[0].isascii():
            result.append(stem_english(token))
        else:
            result.append(stem_arabic(token))
    return result


def trigrams(text: str) -> list[str]:
    """Character trigrams of each word. They forgive typos and the endings a light stemmer misses."""
    grams = []
    for token in _TOKEN.findall(normalize(text)):
        if token not in STOPWORDS:
            padded = f" {token} "
            grams += [padded[i : i + 3] for i in range(len(padded) - 2)]
    return grams
