"""Checks the golden set file itself, so a typing mistake can't distort the results."""

from pathlib import Path

from ai_engineering_lab.golden_set import load_golden_set

GOLDEN_SET_PATH = Path(__file__).resolve().parent.parent / "evals" / "golden_set.json"


def test_golden_set_has_9_practice_and_3_held_out_questions():
    questions = load_golden_set(GOLDEN_SET_PATH)

    splits = [question.split for question in questions]
    assert splits.count("practice") == 9
    assert splits.count("held_out") == 3


def test_golden_set_ids_are_unique():
    questions = load_golden_set(GOLDEN_SET_PATH)

    ids = [question.id for question in questions]
    assert len(ids) == len(set(ids))


def test_only_answerable_questions_have_facts_and_sources():
    for question in load_golden_set(GOLDEN_SET_PATH):
        answerable = question.expected_reason == "ok"
        assert bool(question.expected_facts) is answerable, question.id
        assert bool(question.expected_sources) is answerable, question.id
