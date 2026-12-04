"""Fast and optional integration checks for the local ChromaDB lab."""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import inspect
import io
import sys
import types
from pathlib import Path
from typing import Any
from unittest.mock import patch

LAB_PATH = Path(__file__).with_name("similarity_search_lab.py")


def load_lab() -> Any:
    spec = importlib.util.spec_from_file_location("course3_chroma_lab", LAB_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {LAB_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FakeCollection:
    def __init__(self, query_result: dict[str, Any] | None = None) -> None:
        self.add_calls: list[dict[str, Any]] = []
        self.query_calls: list[dict[str, Any]] = []
        self.query_result = query_result or {}

    def add(self, **kwargs: Any) -> None:
        self.add_calls.append(kwargs)

    def query(self, **kwargs: Any) -> dict[str, Any]:
        self.query_calls.append(kwargs)
        return self.query_result


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []
        self.collection = FakeCollection()

    def create_collection(self, **kwargs: Any) -> FakeCollection:
        self.calls.append(kwargs)
        return self.collection


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def require_implemented(lab: Any, function_name: str) -> None:
    source = inspect.getsource(getattr(lab, function_name))
    require(
        "NotImplementedError" not in source,
        f"{function_name} is still incomplete",
    )


def expect_value_error(operation: Any, label: str) -> None:
    try:
        operation()
    except ValueError:
        return
    raise AssertionError(f"{label}: expected ValueError")


def check_ids(lab: Any) -> None:
    require(
        lab.build_ids(("a", "b", "c")) == ["food_1", "food_2", "food_3"],
        "build_ids must preserve order and start at food_1",
    )


def check_metadata(lab: Any) -> None:
    metadata = lab.build_metadatas(("a", "b"), ("fruit", "bakery"))
    require(
        metadata
        == [
            {"source": "grocery_store", "kind": "fruit"},
            {"source": "grocery_store", "kind": "bakery"},
        ],
        "build_metadatas returned unexpected data",
    )
    expect_value_error(
        lambda: lab.build_metadatas(("a",), ("fruit", "bakery")),
        "metadata length mismatch",
    )


def check_embedding_function(lab: Any) -> None:
    class FakeEmbeddingFunction:
        def __init__(self, **kwargs: Any) -> None:
            self.kwargs = kwargs

    chromadb = types.ModuleType("chromadb")
    utils = types.ModuleType("chromadb.utils")
    embedding_functions = types.ModuleType("chromadb.utils.embedding_functions")
    embedding_functions.SentenceTransformerEmbeddingFunction = FakeEmbeddingFunction
    with patch.dict(
        sys.modules,
        {
            "chromadb": chromadb,
            "chromadb.utils": utils,
            "chromadb.utils.embedding_functions": embedding_functions,
        },
    ):
        configured = lab.create_embedding_function()
    require(isinstance(configured, FakeEmbeddingFunction), "embedding function was not returned")
    require(
        configured.kwargs
        == {
            "model_name": lab.MODEL_NAME,
            "device": "cpu",
            "normalize_embeddings": False,
        },
        "SentenceTransformer configuration is incorrect",
    )


def check_collection_creation(lab: Any) -> None:
    client = FakeClient()
    embedding_function = object()
    returned = lab.create_collection(client, embedding_function)
    require(returned is client.collection, "create_collection must return the collection")
    require(len(client.calls) == 1, "create_collection must make exactly one create call")
    kwargs = client.calls[0]
    require(kwargs.get("name") == lab.COLLECTION_NAME, "wrong collection name")
    require(
        kwargs.get("embedding_function") is embedding_function,
        "embedding function must be attached to the collection",
    )
    require(
        kwargs.get("configuration") == {"hnsw": {"space": "cosine"}},
        "collection must use cosine HNSW space",
    )


def check_add_documents(lab: Any) -> None:
    collection = FakeCollection()
    lab.add_documents(collection, ("apple", "bread"), ("fruit", "bakery"))
    require(len(collection.add_calls) == 1, "add_documents must call add exactly once")
    kwargs = collection.add_calls[0]
    require(kwargs.get("documents") == ["apple", "bread"], "documents changed or misordered")
    require(kwargs.get("ids") == ["food_1", "food_2"], "IDs are not aligned")
    require(
        kwargs.get("metadatas")
        == [
            {"source": "grocery_store", "kind": "fruit"},
            {"source": "grocery_store", "kind": "bakery"},
        ],
        "metadata is not aligned",
    )


def check_query_normalization(lab: Any) -> None:
    require(lab.normalize_queries(" apple ") == ["apple"], "single query normalization failed")
    require(
        lab.normalize_queries([" red ", "fresh"]) == ["red", "fresh"],
        "batched query normalization failed",
    )
    expect_value_error(lambda: lab.normalize_queries("   "), "blank query")
    expect_value_error(lambda: lab.normalize_queries([]), "empty query batch")
    expect_value_error(lambda: lab.normalize_queries(["apple", " "]), "blank batched query")


def check_query_call(lab: Any) -> None:
    expected_result = {"ids": [["food_1"]]}
    collection = FakeCollection(expected_result)
    result = lab.query_collection(
        collection,
        ["apple", "fresh"],
        n_results=2,
        where={"kind": "fruit"},
    )
    require(result is expected_result, "query_collection must return the raw result")
    require(
        collection.query_calls
        == [
            {
                "query_texts": ["apple", "fresh"],
                "n_results": 2,
                "where": {"kind": "fruit"},
            }
        ],
        "query_collection passed unexpected arguments",
    )
    no_filter = FakeCollection(expected_result)
    lab.query_collection(no_filter, "apple", n_results=1)
    require("where" not in no_filter.query_calls[0], "do not pass where=None")
    expect_value_error(
        lambda: lab.query_collection(no_filter, "apple", n_results=0),
        "non-positive n_results",
    )


def sample_results() -> dict[str, Any]:
    return {
        "ids": [["food_1", "food_13"], ["food_14"]],
        "documents": [["fresh red apples", "golden apple"], ["red fruit"]],
        "distances": [[0.10, 0.25], [0.08]],
        "metadatas": [
            [
                {"source": "grocery_store", "kind": "fruit"},
                {"source": "grocery_store", "kind": "fruit"},
            ],
            [{"source": "grocery_store", "kind": "fruit"}],
        ],
    }


def check_extract_hits(lab: Any) -> list[list[Any]]:
    groups = lab.extract_hits(sample_results())
    require(len(groups) == 2, "extract_hits must preserve query groups")
    require([hit.identifier for hit in groups[0]] == ["food_1", "food_13"], "wrong IDs")
    require(groups[0][0].document == "fresh red apples", "wrong document")
    require(groups[0][0].distance == 0.10, "wrong distance")
    require(groups[1][0].metadata["kind"] == "fruit", "wrong metadata")

    malformed = sample_results()
    malformed["documents"] = [["only one"], ["red fruit"]]
    expect_value_error(lambda: lab.extract_hits(malformed), "misaligned result columns")
    return groups


def check_display_hits(lab: Any) -> None:
    groups = lab.extract_hits(sample_results())
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        lab.display_hits(["apple", "red"], groups)
    output = stream.getvalue()
    for required_text in ("apple", "food_1", "fresh red apples", "0.1000", "red", "food_14"):
        require(required_text in output, f"display_hits output is missing {required_text!r}")
    expect_value_error(lambda: lab.display_hits(["apple"], groups), "display group mismatch")


def run_fast_checks(lab: Any) -> None:
    require_implemented(lab, "build_ids")
    check_ids(lab)
    print("TODO 1 PASSED: stable IDs")

    require_implemented(lab, "build_metadatas")
    check_metadata(lab)
    print("TODO 2 PASSED: aligned metadata")

    require_implemented(lab, "create_embedding_function")
    check_embedding_function(lab)
    print("TODO 3 PASSED: SentenceTransformer configuration")

    require_implemented(lab, "create_collection")
    check_collection_creation(lab)
    print("TODO 4 PASSED: cosine collection configuration")

    require_implemented(lab, "add_documents")
    check_add_documents(lab)
    print("TODO 5 PASSED: aligned Chroma add call")

    require_implemented(lab, "normalize_queries")
    check_query_normalization(lab)
    print("TODO 6 PASSED: single and batched query normalization")

    require_implemented(lab, "query_collection")
    check_query_call(lab)
    print("TODO 7 PASSED: batched Chroma query call")

    require_implemented(lab, "extract_hits")
    check_extract_hits(lab)
    print("TODO 8 PASSED: nested result extraction")

    require_implemented(lab, "display_hits")
    check_display_hits(lab)
    print("TODO 9 PASSED: ranked result display")
    print(
        "FAST CHECKS PASSED: IDs, metadata, collection configuration, "
        "query batching, and result parsing."
    )


def run_integration_check(lab: Any) -> None:
    print("Starting real Chroma integration check. The embedding model may download on first use.")
    embedding_function = lab.create_embedding_function()
    client = lab.create_client()
    collection = lab.create_collection(client, embedding_function)
    lab.add_documents(collection)
    require(collection.count() == len(lab.TEXTS), "real collection count is incorrect")

    raw = lab.query_collection(collection, ["apple", "red", "fresh"], n_results=3)
    groups = lab.extract_hits(raw)
    require(len(groups) == 3, "real query did not return three result groups")
    require(
        all(len(group) == 3 for group in groups),
        "real query did not return top three per query",
    )
    for group in groups:
        distances = [hit.distance for hit in group]
        require(distances == sorted(distances), "Chroma distances should be ascending")
    apple_documents = {hit.document for hit in groups[0]}
    require(
        apple_documents.intersection({"fresh red apples", "golden apple"}),
        "apple query did not retrieve an apple document in its top three",
    )
    print("INTEGRATION CHECK PASSED: 14 embedded documents and three batched top-3 queries.")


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
