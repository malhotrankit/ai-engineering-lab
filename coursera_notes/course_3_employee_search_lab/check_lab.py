"""Fast and optional real-Chroma checks for the employee-search lab."""

from __future__ import annotations

import argparse
import importlib.util
import inspect
import sys
from pathlib import Path
from typing import Any

LAB_PATH = Path(__file__).with_name("employee_search_lab.py")


def load_lab() -> Any:
    spec = importlib.util.spec_from_file_location("course3_employee_lab", LAB_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {LAB_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FakeCollection:
    def __init__(
        self,
        *,
        get_result: dict[str, Any] | None = None,
        query_result: dict[str, Any] | None = None,
    ) -> None:
        self.add_calls: list[dict[str, Any]] = []
        self.get_calls: list[dict[str, Any]] = []
        self.query_calls: list[dict[str, Any]] = []
        self.update_calls: list[dict[str, Any]] = []
        self.delete_calls: list[dict[str, Any]] = []
        self.get_result = get_result or {"ids": []}
        self.query_result = query_result or {}

    def add(self, **kwargs: Any) -> None:
        self.add_calls.append(kwargs)

    def get(self, **kwargs: Any) -> dict[str, Any]:
        self.get_calls.append(kwargs)
        return self.get_result

    def query(self, **kwargs: Any) -> dict[str, Any]:
        self.query_calls.append(kwargs)
        return self.query_result

    def update(self, **kwargs: Any) -> None:
        self.update_calls.append(kwargs)

    def delete(self, **kwargs: Any) -> None:
        self.delete_calls.append(kwargs)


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


def sample_employee(identifier: str = "employee_1") -> dict[str, Any]:
    return {
        "id": identifier,
        "name": "Asha Singh",
        "experience": 9,
        "department": "Engineering",
        "role": "Data Engineer",
        "skills": "Python, SQL, data pipelines",
        "location": "Berlin",
        "employment_type": "Full-time",
    }


def check_document(lab: Any) -> None:
    employee = sample_employee()
    document = lab.build_employee_document(employee)
    for expected in (
        "Data Engineer",
        "9 years",
        "Engineering",
        "Python, SQL, data pipelines",
        "Berlin",
        "Full-time",
    ):
        require(expected in document, f"employee document is missing {expected!r}")
    require("employee_1" not in document, "ID should not be embedded as semantic text")
    incomplete = dict(employee)
    del incomplete["skills"]
    expect_value_error(lambda: lab.build_employee_document(incomplete), "missing field")


def check_payload(lab: Any) -> None:
    first = sample_employee("employee_1")
    second = sample_employee("employee_2")
    second["name"] = "Leo Weber"
    ids, documents, metadatas = lab.build_employee_payload((first, second))
    require(ids == ["employee_1", "employee_2"], "payload IDs are wrong or misordered")
    require(len(documents) == len(metadatas) == 2, "payload columns are not aligned")
    require(metadatas[0] == {
        "name": "Asha Singh",
        "department": "Engineering",
        "role": "Data Engineer",
        "experience": 9,
        "location": "Berlin",
        "employment_type": "Full-time",
    }, "metadata contains missing, extra, or incorrect fields")
    expect_value_error(lambda: lab.build_employee_payload(()), "empty employee sequence")
    expect_value_error(
        lambda: lab.build_employee_payload((first, first)),
        "duplicate employee IDs",
    )


def check_add(lab: Any) -> None:
    collection = FakeCollection()
    lab.add_employees(collection, (sample_employee(),))
    require(len(collection.add_calls) == 1, "add_employees must call add exactly once")
    call = collection.add_calls[0]
    require(call["ids"] == ["employee_1"], "add IDs are incorrect")
    require(len(call["documents"]) == len(call["metadatas"]) == 1, "add data is misaligned")


def check_filter_builder(lab: Any) -> None:
    where = lab.build_senior_locations_filter(8, (" Berlin ", "Munich"))
    require(where == {
        "$and": [
            {"experience": {"$gte": 8}},
            {"location": {"$in": ["Berlin", "Munich"]}},
        ]
    }, "combined metadata filter is incorrect")
    expect_value_error(lambda: lab.build_senior_locations_filter(-1, ("Berlin",)), "negative experience")
    expect_value_error(lambda: lab.build_senior_locations_filter(True, ("Berlin",)), "bool experience")
    expect_value_error(lambda: lab.build_senior_locations_filter(8, "Berlin"), "string locations")
    expect_value_error(lambda: lab.build_senior_locations_filter(8, ()), "empty locations")
    expect_value_error(lambda: lab.build_senior_locations_filter(8, (" ",)), "blank location")


def check_get(lab: Any) -> None:
    expected = {"ids": ["employee_1"]}
    collection = FakeCollection(get_result=expected)
    where = {"department": "Engineering"}
    returned = lab.get_matching_employees(collection, where)
    require(returned is expected, "get_matching_employees must return the raw result")
    require(collection.get_calls == [{"where": where}], "unexpected collection.get call")
    expect_value_error(lambda: lab.get_matching_employees(collection, {}), "empty get filter")


def check_search(lab: Any) -> None:
    expected = {"ids": [["employee_1"]]}
    collection = FakeCollection(query_result=expected)
    where = {"experience": {"$gte": 8}}
    returned = lab.search_employees(
        collection,
        " Python engineer ",
        n_results=2,
        where=where,
    )
    require(returned is expected, "search_employees must return the raw result")
    require(collection.query_calls == [{
        "query_texts": ["Python engineer"],
        "n_results": 2,
        "where": where,
    }], "unexpected collection.query call")
    no_filter = FakeCollection(query_result=expected)
    lab.search_employees(no_filter, "engineer")
    require("where" not in no_filter.query_calls[0], "do not pass where=None")
    expect_value_error(lambda: lab.search_employees(no_filter, " "), "blank search query")
    expect_value_error(lambda: lab.search_employees(no_filter, "engineer", n_results=0), "non-positive n_results")


def check_update(lab: Any) -> None:
    collection = FakeCollection()
    lab.update_employee_record(collection, sample_employee())
    require(len(collection.update_calls) == 1, "update must be called exactly once")
    call = collection.update_calls[0]
    require(call["ids"] == ["employee_1"], "update ID is incorrect")
    require(len(call["documents"]) == len(call["metadatas"]) == 1, "update payload is misaligned")


def check_safe_delete(lab: Any) -> None:
    preview = {"ids": ["employee_1", "employee_2"]}
    where = {"department": "Marketing"}
    collection = FakeCollection(get_result=preview)
    returned = lab.preview_and_delete(collection, where)
    require(returned is preview, "preview result must be returned")
    require(collection.delete_calls == [], "confirm=False must not delete")
    lab.preview_and_delete(collection, where, confirm=True)
    require(collection.delete_calls == [{"ids": ["employee_1", "employee_2"]}], "confirmed delete must use previewed IDs")
    empty = FakeCollection(get_result={"ids": []})
    lab.preview_and_delete(empty, where, confirm=True)
    require(empty.delete_calls == [], "empty preview must not call delete")
    expect_value_error(lambda: lab.preview_and_delete(collection, {}), "empty delete filter")


def run_fast_checks(lab: Any) -> None:
    checks = (
        ("build_employee_document", check_document, "semantic employee document"),
        ("build_employee_payload", check_payload, "aligned IDs/documents/metadata"),
        ("add_employees", check_add, "employee ingestion"),
        ("build_senior_locations_filter", check_filter_builder, "combined metadata filter"),
        ("get_matching_employees", check_get, "metadata-only retrieval"),
        ("search_employees", check_search, "filtered semantic search"),
        ("update_employee_record", check_update, "record update"),
        ("preview_and_delete", check_safe_delete, "previewed safe delete"),
    )
    for number, (function_name, check, label) in enumerate(checks, start=1):
        require_implemented(lab, function_name)
        check(lab)
        print(f"TODO {number} PASSED: {label}")
    print("FAST CHECKS PASSED: structured employee search and safe CRUD operations.")


def run_integration_check(lab: Any) -> None:
    print("Starting real Chroma integration check; the model may download on first use.")
    embedding_function = lab.create_embedding_function()
    collection = lab.create_collection(lab.create_client(), embedding_function)
    lab.add_employees(collection)
    require(collection.count() == len(lab.EMPLOYEES), "real collection count is incorrect")

    where = lab.build_senior_locations_filter(
        8,
        ("San Francisco", "New York", "Seattle"),
    )
    exact = lab.get_matching_employees(collection, where)
    for metadata in exact["metadatas"]:
        require(metadata["experience"] >= 8, "experience filter leaked an ineligible record")
        require(metadata["location"] in {"San Francisco", "New York", "Seattle"}, "location filter leaked an ineligible record")

    ranked = lab.search_employees(
        collection,
        "senior Python developer with full-stack experience",
        n_results=3,
        where=where,
    )
    require(len(ranked["ids"]) == 1, "expected one query-result group")
    require(len(ranked["ids"][0]) == 3, "expected three ranked employees")
    require(ranked["distances"][0] == sorted(ranked["distances"][0]), "distances are not ascending")

    updated = dict(lab.EMPLOYEES[0])
    updated["role"] = "Data Engineer"
    updated["skills"] = "Python, SQL, data pipelines"
    lab.update_employee_record(collection, updated)
    changed = collection.get(ids=[updated["id"]])
    require("Data Engineer" in changed["documents"][0], "real update did not change the document")

    marketing_filter = {"department": "Marketing"}
    before = collection.count()
    preview = lab.preview_and_delete(collection, marketing_filter)
    require(collection.count() == before, "preview unexpectedly deleted records")
    lab.preview_and_delete(collection, marketing_filter, confirm=True)
    require(collection.count() == before - len(preview["ids"]), "confirmed delete count is incorrect")
    print("INTEGRATION CHECK PASSED: ingestion, exact filters, ranked search, update, and safe delete.")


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
