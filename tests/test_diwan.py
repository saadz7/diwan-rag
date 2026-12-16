from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from diwan import Glossary, Passage, Retriever, ask, load_folder, split_sentences
from diwan.answer import _numbers, read_response, to_blocks
from diwan.cli import main
from diwan.documents import parse_markdown
from diwan.evaluate import evaluate
from diwan.text import normalize, stem_english, terms

HANDBOOK = Path(__file__).parent.parent / "examples" / "handbook"


@pytest.fixture(scope="module")
def retriever():
    return Retriever(load_folder(HANDBOOK), glossary=Glossary.office())


def top(retriever, question):
    return retriever.search(question, 1)[0].passage.title


# --- text ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("إدارة", "اداره"),  # hamza and ta marbuta
        ("مُوَظَّف", "موظف"),  # vowel marks
        ("مـــدير", "مدير"),  # stretched with tatweel
        ("مستشفى", "مستشفي"),  # alef maqsura
        ("٢٠٬٠٠٠", "20,000"),  # Arabic digits and separator
        ("۱۲", "12"),  # Persian digits
        ("ﻻ", "لا"),  # presentation form, common in PDFs
    ],
)
def test_spelling_variants_become_equal(a, b):
    assert normalize(a) == normalize(b)


def test_attached_particles_are_removed():
    assert terms("العقد") == terms("والعقد") == terms("للعقد") == terms("بالعقد") == terms("عقد")


def test_short_words_keep_their_letters():
    assert terms("ولد") == ["ولد"]  # "boy", not "and" + something


@pytest.mark.parametrize(
    ("a", "b"), [("policies", "policy"), ("booked", "booking"), ("planned", "plan"), ("expenses", "expense")]
)
def test_english_stems_meet(a, b):
    assert stem_english(a) == stem_english(b)


def test_numbers_survive():
    assert terms("AED 20,000 at 9:00, ٢٥٪") == ["aed", "20000", "9:00", "25"]


def test_sentences_in_both_languages():
    assert split_sentences("Pay 1.5 now. Done? نعم. هل انتهى؟ لا.") == [
        "Pay 1.5 now.",
        "Done?",
        "نعم.",
        "هل انتهى؟",
        "لا.",
    ]


# --- documents and glossary ------------------------------------------------------------


def test_markdown_is_split_by_heading():
    passages = parse_markdown("a.md", "intro\n\n# One\nfirst\nline\n## Empty\n## Two\nsecond")
    assert [(p.id, p.title, p.text) for p in passages] == [
        ("a.md#1", "a.md", "intro"),
        ("a.md#2", "One", "first line"),
        ("a.md#3", "Two", "second"),
    ]


def test_empty_folder_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_folder(tmp_path)


def test_glossary_groups_words_into_concepts():
    glossary = Glossary.parse("annual leave, vacation | إجازة سنوية\n# note\n\ncar | سيارة")
    (leave, other) = glossary.concepts(terms("annual leave rules"))
    assert leave.asked == terms("annual leave") and terms("إجازة سنوية") in leave.alternatives
    assert other.asked == terms("rules") and other.alternatives == []


def test_glossary_drops_phrases_that_collapse_to_one_common_word():
    glossary = Glossary.parse("remote work | العمل عن بعد")
    assert glossary.concepts(terms("العمل"))[0].alternatives == []


def test_glossary_reports_the_bad_line():
    with pytest.raises(ValueError, match="line 2"):
        Glossary.parse("a | b\nno separator")


# --- retrieval -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("question", "title"),
    [
        ("How much annual leave do I get?", "Annual leave"),
        ("كم الحد الاعلى للعهده النقديه؟", "العهدة النقدية"),  # typed without hamza or dots
        ("What is the petty cash limit?", "العهدة النقدية"),
        ("كم يوم إجازة سنوية لدي؟", "Annual leave"),
    ],
)
def test_search_within_and_across_languages(retriever, question, title):
    assert top(retriever, question) == title


def test_without_a_glossary_languages_do_not_meet():
    assert Retriever(load_folder(HANDBOOK)).search("كم يوم إجازة سنوية لدي؟", 24) != []
    titles = [h.passage.title for h in Retriever(load_folder(HANDBOOK)).search("petty cash limit", 24)]
    assert "العهدة النقدية" not in titles


def test_long_synonym_lists_gain_nothing():
    passages = [Passage("1", "x", "the car is red"), Passage("2", "y", "auto vehicle automobile")]
    glossary = Glossary.parse("car, auto, vehicle, automobile | سيارة")
    assert Retriever(passages, glossary=glossary).search("car", 1)[0].passage.id == "1"


def test_unknown_words_return_nothing():
    assert Retriever([Passage("1", "t", "hello")]).search("zzz qqq") == []
    assert Retriever([Passage("1", "t", "hello")]).search("") == []


def test_an_embedding_function_can_add_a_ranking():
    passages = [Passage("1", "t", "feline"), Passage("2", "t", "invoice")]

    def embed(texts):
        return [[1.0, 0.0] if "feline" in t or "cat" in t else [0.0, 1.0] for t in texts]

    assert Retriever(passages).search("cat") == []
    assert Retriever(passages, embed=embed).search("cat", 1)[0].passage.id == "1"


def test_accuracy_does_not_slip(retriever, monkeypatch):
    """Floors sit just under the published results. The held-out set is the one that matters."""
    monkeypatch.syspath_prepend(str(HANDBOOK.parent))
    from questions import GROUPS, HELD_OUT

    for questions in GROUPS.values():
        assert evaluate(retriever, questions).recall_at_3 == 1
    for questions in HELD_OUT.values():
        assert evaluate(retriever, questions).recall_at_3 >= 0.8


# --- answering -------------------------------------------------------------------------

PASSAGES = [
    Passage("a#1", "Cash", "The limit is AED 3,000. It is counted monthly."),
    Passage("b#1", "B", "Other."),
]


def cite(result, start, end, quote="whatever the model says"):
    return NS(
        type="search_result_location",
        search_result_index=result,
        start_block_index=start,
        end_block_index=end,
        cited_text=quote,
    )


def said(text, *citations):
    return NS(type="text", text=text, citations=list(citations) or None)


def test_each_sentence_is_its_own_block():
    block = to_blocks(PASSAGES)[0]
    assert [b["text"] for b in block["content"]] == ["The limit is AED 3,000.", "It is counted monthly."]
    assert block["citations"] == {"enabled": True} and block["source"] == "a#1"


def test_citations_are_resolved_from_what_was_sent():
    answer = read_response([said("It is AED 3,000.", cite(0, 0, 1))], PASSAGES, "limit?")
    assert answer.citations[0].quote == "The limit is AED 3,000." and answer.grounded


def test_arabic_digits_match_western_ones():
    answer = read_response([said("الحد هو ٣٬٠٠٠ درهم.", cite(0, 0, 1))], PASSAGES, "ما الحد؟")
    assert answer.grounded


def test_invented_figures_are_flagged():
    answer = read_response([said("It is 3,000 or 4,500.", cite(0, 0, 1))], PASSAGES, "limit?")
    assert answer.unsupported_numbers == ["4500"] and not answer.grounded


def test_figures_from_the_question_need_no_source():
    answer = read_response([said("No, 9000 is above 3,000.", cite(0, 0, 1))], PASSAGES, "Can I keep 9,000?")
    assert answer.grounded


def test_citations_outside_the_results_are_ignored():
    answer = read_response([said("Yes.", cite(7, 0, 1), cite(0, 9, 10))], PASSAGES, "?")
    assert answer.citations == [] and not answer.grounded


def test_number_formats():
    assert _numbers("20,000 / 9:00 / 1.5 / ٢٥") == {"20000", "9:00", "1.5", "25"}


def test_ask_sends_results_then_the_question(retriever):
    seen = {}

    def create(**kw):
        seen.update(kw)
        return NS(content=[said("Within 24 hours.", cite(0, 0, 1))])

    client = NS(messages=NS(create=create))
    answer = ask(client, "How fast do we answer a customer complaint?", retriever, model="m", k=2)
    content = seen["messages"][0]["content"]
    assert [b["type"] for b in content] == ["search_result", "search_result", "text"]
    assert answer.grounded and answer.citations[0].passage.title == "شكاوى العملاء"


# --- CLI -------------------------------------------------------------------------------


def test_cli_search(capsys):
    assert main(["search", str(HANDBOOK), "parking", "-k", "1"]) == 0
    assert "Parking" in capsys.readouterr().out
    assert main(["search", "missing", "x"]) == 2
