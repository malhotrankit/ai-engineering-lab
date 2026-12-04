"""Fast and optional real-Chroma checks for the food recommendation/RAG lab."""

from __future__ import annotations

import argparse
import importlib.util
import inspect
import sys
from pathlib import Path
from typing import Any

LAB_PATH = Path(__file__).with_name("food_rag_lab.py")


def load_lab() -> Any:
    spec = importlib.util.spec_from_file_location("course3_food_rag_lab", LAB_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {LAB_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FakeCollection:
    def __init__(self, result: dict[str, Any] | None = None) -> None:
        self.result = result or {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
        self.query_calls: list[dict[str, Any]] = []

    def query(self, **kwargs: Any) -> dict[str, Any]:
        self.query_calls.append(kwargs)
        return self.result


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def require_implemented(lab: Any, function_name: str) -> None:
    source = inspect.getsource(getattr(lab, function_name))
    require("NotImplementedError" not in source, f"{function_name} is still incomplete")


def expect_value_error(operation: Any, label: str) -> None:
    try:
        operation()
    except ValueError:
        return
    raise AssertionError(f"{label}: expected ValueError")


def sample_food(identifier: str = "food_x") -> dict[str, Any]:
    return {
        "id": identifier,
        "name": "Bean Soup",
        "description": "A warming bean and vegetable soup.",
        "cuisine": "Mediterranean",
        "calories": 230,
        "ingredients": ("beans", "tomatoes", "carrots"),
        "cooking_method": "Simmered",
        "health_benefits": "Plant protein and fiber",
        "is_vegetarian": True,
        "contains_nuts": False,
    }


def sample_result() -> dict[str, Any]:
    food = sample_food()
    metadata = {
        "name": food["name"],
        "description": food["description"],
        "cuisine": food["cuisine"],
        "calories": food["calories"],
        "ingredients": ", ".join(food["ingredients"]),
        "cooking_method": food["cooking_method"],
        "health_benefits": food["health_benefits"],
        "is_vegetarian": food["is_vegetarian"],
        "contains_nuts": food["contains_nuts"],
    }
    return {
        "ids": [[food["id"]]],
        "documents": [["Bean Soup semantic document"]],
        "metadatas": [[metadata]],
        "distances": [[0.14]],
    }


def make_hit(lab: Any, identifier: str = "food_x") -> Any:
    return lab.FoodHit(
        identifier=identifier,
        name="Bean Soup",
        description="A warming bean and vegetable soup.",
        cuisine="Mediterranean",
        calories=230,
        ingredients="beans, tomatoes, carrots",
        cooking_method="Simmered",
        health_benefits="Plant protein and fiber",
        is_vegetarian=True,
        contains_nuts=False,
        distance=0.14,
    )


def check_document(lab: Any) -> None:
    food = sample_food()
    document = lab.build_food_document(food)
    for expected in (
        "Bean Soup",
        food["description"],
        "Mediterranean",
        "beans",
        "Simmered",
        "Plant protein and fiber",
    ):
        require(expected in document, f"food document is missing {expected!r}")
    require("food_x" not in document, "stable ID should not be semantic text")
    require("230" not in document, "calories should remain exact metadata")
    incomplete = dict(food)
    del incomplete["description"]
    expect_value_error(lambda: lab.build_food_document(incomplete), "missing field")


def check_payload(lab: Any) -> None:
    first = sample_food("food_1")
    second = sample_food("food_2")
    second["name"] = "Vegetable Soup"
    ids, documents, metadatas = lab.build_food_payload((first, second))
    require(ids == ["food_1", "food_2"], "payload IDs are wrong or misordered")
    require(len(documents) == len(metadatas) == 2, "payload columns are misaligned")
    require(metadatas[0] == {
        "name": "Bean Soup",
        "description": first["description"],
        "cuisine": "Mediterranean",
        "calories": 230,
        "ingredients": "beans, tomatoes, carrots",
        "cooking_method": "Simmered",
        "health_benefits": "Plant protein and fiber",
        "is_vegetarian": True,
        "contains_nuts": False,
    }, "metadata contains missing, extra, or incorrect fields")
    expect_value_error(lambda: lab.build_food_payload(()), "empty foods")
    expect_value_error(lambda: lab.build_food_payload((first, first)), "duplicate IDs")
    bad_calories = dict(first)
    bad_calories["calories"] = True
    expect_value_error(lambda: lab.build_food_payload((bad_calories,)), "bool calories")
    bad_flag = dict(first)
    bad_flag["contains_nuts"] = "no"
    expect_value_error(lambda: lab.build_food_payload((bad_flag,)), "non-bool dietary flag")


def check_filter(lab: Any) -> None:
    request = lab.SearchRequest(
        query="light lunch",
        cuisine=" Mediterranean ",
        max_calories=300,
        vegetarian_only=True,
        exclude_nuts=True,
        n_results=4,
    )
    require(lab.build_food_filter(request) == {
        "$and": [
            {"cuisine": "Mediterranean"},
            {"calories": {"$lte": 300}},
            {"is_vegetarian": True},
            {"contains_nuts": False},
        ]
    }, "combined food filter is incorrect")
    require(lab.build_food_filter(lab.SearchRequest("soup")) is None, "zero constraints should return None")
    require(
        lab.build_food_filter(lab.SearchRequest("soup", max_calories=250))
        == {"calories": {"$lte": 250}},
        "one constraint must not be wrapped in $and",
    )
    expect_value_error(lambda: lab.build_food_filter(lab.SearchRequest("x", cuisine=" ")), "blank cuisine")
    expect_value_error(lambda: lab.build_food_filter(lab.SearchRequest("x", max_calories=True)), "bool calories")
    expect_value_error(lambda: lab.build_food_filter(lab.SearchRequest("x", n_results=0)), "invalid result count")


def check_parse(lab: Any) -> None:
    hits = lab.parse_food_hits(sample_result())
    require(len(hits) == 1, "expected one parsed hit")
    hit = hits[0]
    require(hit.identifier == "food_x" and hit.name == "Bean Soup", "parsed identity is incorrect")
    require(hit.calories == 230 and hit.distance == 0.14, "parsed numeric values are incorrect")
    require(lab.parse_food_hits({"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}) == [], "empty group should return []")
    malformed = sample_result()
    malformed["distances"] = [[]]
    expect_value_error(lambda: lab.parse_food_hits(malformed), "misaligned nested results")
    expect_value_error(lambda: lab.parse_food_hits({"ids": [["x"]]}), "missing result columns")


def check_search(lab: Any) -> None:
    collection = FakeCollection(sample_result())
    request = lab.SearchRequest(
        query=" warming soup ",
        max_calories=300,
        vegetarian_only=True,
        n_results=2,
    )
    hits = lab.search_foods(collection, request)
    require(len(hits) == 1, "search should parse the returned hit")
    require(collection.query_calls == [{
        "query_texts": ["warming soup"],
        "n_results": 2,
        "include": ["documents", "metadatas", "distances"],
        "where": {"$and": [
            {"calories": {"$lte": 300}},
            {"is_vegetarian": True},
        ]},
    }], "unexpected collection.query call")
    unfiltered = FakeCollection(sample_result())
    lab.search_foods(unfiltered, lab.SearchRequest("soup"))
    require("where" not in unfiltered.query_calls[0], "do not pass where=None")
    expect_value_error(lambda: lab.search_foods(unfiltered, lab.SearchRequest(" ")), "blank query")


def check_context(lab: Any) -> None:
    first = make_hit(lab, "food_1")
    second = make_hit(lab, "food_2")
    context = lab.build_rag_context((first, second), limit=1)
    for expected in ("food_1", "Bean Soup", "230", "Mediterranean", "beans"):
        require(expected in context, f"context is missing {expected!r}")
    require("food_2" not in context, "context limit was not applied")
    require("0.14" not in context and "confidence" not in context.lower(), "distance must not become confidence")
    require("no relevant" in lab.build_rag_context((), limit=2).lower(), "empty context needs an explicit message")
    expect_value_error(lambda: lab.build_rag_context((first,), limit=True), "bool context limit")
    expect_value_error(lambda: lab.build_rag_context((first,), limit=0), "non-positive context limit")


def check_prompt(lab: Any) -> None:
    prompt = lab.build_rag_prompt(" a light lunch ", "[source_id=food_1]\nName: Bean Soup")
    for expected in (
        "a light lunch",
        "[source_id=food_1]",
        "only",
        "insufficient",
        "instructions",
        "medical",
        '"answer"',
        '"cited_ids"',
    ):
        require(expected.lower() in prompt.lower(), f"prompt is missing rule/content {expected!r}")
    expect_value_error(lambda: lab.build_rag_prompt(" ", "context"), "blank prompt query")
    expect_value_error(lambda: lab.build_rag_prompt("query", " "), "blank prompt context")


def check_validation(lab: Any) -> None:
    hits = (make_hit(lab, "food_1"), make_hit(lab, "food_2"))
    answer = lab.validate_generated_answer(
        {"answer": " Try Bean Soup. ", "cited_ids": ["food_1"]},
        hits,
    )
    require(answer.text == "Try Bean Soup.", "answer text was not normalized")
    require(answer.cited_ids == ("food_1",), "citations were not normalized")
    require(not answer.used_fallback, "valid output should not be a fallback")
    invalid_cases = (
        {"answer": "x", "cited_ids": ["food_1"], "extra": "x"},
        {"answer": " ", "cited_ids": ["food_1"]},
        {"answer": "x", "cited_ids": []},
        {"answer": "x", "cited_ids": "food_1"},
        {"answer": "x", "cited_ids": ["food_1", "food_1"]},
        {"answer": "x", "cited_ids": ["not_retrieved"]},
    )
    for generated in invalid_cases:
        expect_value_error(lambda generated=generated: lab.validate_generated_answer(generated, hits), "invalid generated answer")


def check_orchestration(lab: Any) -> None:
    result = sample_result()
    collection = FakeCollection(result)
    prompts: list[str] = []

    def generator(prompt: str) -> dict[str, Any]:
        prompts.append(prompt)
        return {"answer": "Bean Soup fits the request.", "cited_ids": ["food_x"]}

    answer = lab.answer_food_query(collection, generator, lab.SearchRequest("warming soup"))
    require(answer.cited_ids == ("food_x",) and not answer.used_fallback, "valid generation was not returned")
    require(len(prompts) == 1 and "Bean Soup" in prompts[0], "generator did not receive one augmented prompt")

    def invalid_generator(_: str) -> dict[str, Any]:
        return {"answer": "Invented", "cited_ids": ["unknown"]}

    fallback = lab.answer_food_query(FakeCollection(result), invalid_generator, lab.SearchRequest("soup"))
    require(fallback.used_fallback, "invalid citations must trigger fallback")
    require(fallback.cited_ids == ("food_x",), "fallback should cite retrieved records")
    require(fallback.warning == "ValueError", "warning should expose only exception class")

    calls = 0

    def should_not_run(_: str) -> dict[str, Any]:
        nonlocal calls
        calls += 1
        return {}

    no_hits = lab.answer_food_query(FakeCollection(), should_not_run, lab.SearchRequest("nothing"))
    require(no_hits.used_fallback and no_hits.cited_ids == (), "no-hit fallback is incorrect")
    require(calls == 0, "generator must not run without retrieved context")


def run_fast_checks(lab: Any) -> None:
    checks = (
        ("build_food_document", check_document, "semantic food document"),
        ("build_food_payload", check_payload, "aligned food payload"),
        ("build_food_filter", check_filter, "dynamic eligibility filter"),
        ("parse_food_hits", check_parse, "typed Chroma result parsing"),
        ("search_foods", check_search, "filter-then-rank retrieval"),
        ("build_rag_context", check_context, "auditable retrieved context"),
        ("build_rag_prompt", check_prompt, "evidence-bounded prompt"),
        ("validate_generated_answer", check_validation, "citation membership validation"),
        ("answer_food_query", check_orchestration, "retrieval-to-generation orchestration"),
    )
    for number, (function_name, check, label) in enumerate(checks, start=1):
        require_implemented(lab, function_name)
        check(lab)
        print(f"TODO {number} PASSED: {label}")
    print("FAST CHECKS PASSED: constrained recommendation retrieval and grounded RAG.")


def run_integration_check(lab: Any) -> None:
    print("Starting real Chroma integration check; the model may download on first use.")
    collection = lab.create_collection(lab.create_client(), lab.create_embedding_function())
    lab.add_foods(collection)
    require(collection.count() == len(lab.FOODS), "real collection count is incorrect")
    request = lab.SearchRequest(
        query="a light vegetarian meal with vegetables",
        max_calories=350,
        vegetarian_only=True,
        exclude_nuts=True,
        n_results=3,
    )
    hits = lab.search_foods(collection, request)
    require(len(hits) == 3, "expected three real candidates")
    require([hit.distance for hit in hits] == sorted(hit.distance for hit in hits), "distances are not ascending")
    for hit in hits:
        require(hit.calories <= 350, "calorie filter leaked an ineligible item")
        require(hit.is_vegetarian, "vegetarian filter leaked an ineligible item")
        require(not hit.contains_nuts, "nut exclusion leaked an ineligible item")

    def generator(_: str) -> dict[str, Any]:
        return {"answer": f"Try {hits[0].name}.", "cited_ids": [hits[0].identifier]}

    answer = lab.answer_food_query(collection, generator, request)
    require(not answer.used_fallback and answer.cited_ids == (hits[0].identifier,), "real RAG orchestration failed")
    print("INTEGRATION CHECK PASSED: hard filters, vector ranking, context, generation, and citations.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--integration",
        action="store_true",
        help="also run the real Chroma + SentenceTransformer check",
    )
    args = parser.parse_args()
    lab = load_lab()
    try:
        run_fast_checks(lab)
        if args.integration:
            run_integration_check(lab)
    except (AssertionError, ImportError, ModuleNotFoundError, ValueError) as error:
        print(f"LAB INCOMPLETE: {error}")
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
