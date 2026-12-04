"""Unsolved Course 3 lab: text similarity search with ChromaDB.

Complete the TODOs in order. The important retrieval logic belongs to the
learner. Run ``check_lab.py`` frequently; use ``--integration`` only after the
fast checks pass because the real check loads a SentenceTransformer model.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

COLLECTION_NAME = "course3-grocery-similarity"
MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 3

TEXTS = (
    "fresh red apples",
    "organic bananas",
    "ripe mangoes",
    "whole wheat bread",
    "farm-fresh eggs",
    "natural yogurt",
    "frozen vegetables",
    "grass-fed beef",
    "free-range chicken",
    "fresh salmon fillet",
    "aromatic coffee beans",
    "pure honey",
    "golden apple",
    "red fruit",
)

KINDS = (
    "fruit",
    "fruit",
    "fruit",
    "bakery",
    "dairy",
    "dairy",
    "vegetable",
    "meat",
    "meat",
    "seafood",
    "beverage",
    "sweetener",
    "fruit",
    "fruit",
)

# Start with the course query. After it works, try ["apple", "red", "fresh"].
QUERY_INPUT: str | list[str] = "apple"


@dataclass(frozen=True)
class SearchHit:
    """One ranked result returned for one input query."""

    identifier: str
    document: str
    distance: float
    metadata: Mapping[str, Any]


def build_ids(texts: Sequence[str]) -> list[str]:
    """Return one stable ``food_N`` ID per text, starting at one."""

    # TODO 1: Build IDs with the same order and length as texts.
    return [f"food_{i+1}" for i in range(len(texts))]


def build_metadatas(
    texts: Sequence[str],
    kinds: Sequence[str],
) -> list[dict[str, str]]:
    """Return aligned metadata containing source and grocery kind."""

    # TODO 2: Validate equal lengths, then create one dictionary per record.
    # Every dictionary should contain source="grocery_store" and the aligned
    # value from kinds under the key "kind".
    if len(texts) != len(kinds):
        raise ValueError("texts and kinds must have the same length")
    return [{"source": "grocery_store", "kind": kind} for kind in kinds]


def create_embedding_function() -> Any:
    """Create the local SentenceTransformer embedding function."""

    from chromadb.utils.embedding_functions import (  # noqa: PLC0415
        SentenceTransformerEmbeddingFunction,
    )

    # TODO 3: Return a SentenceTransformerEmbeddingFunction configured with
    # MODEL_NAME, device="cpu", and normalize_embeddings=False.
    return SentenceTransformerEmbeddingFunction(    # noqa: PLC0415
        model_name=MODEL_NAME, device="cpu", normalize_embeddings=False
    )

def create_client() -> Any:
    """Create an in-memory Chroma client for this practice session."""

    import chromadb  # noqa: PLC0415

    return chromadb.Client()


def create_collection(client: Any, embedding_function: Any) -> Any:
    """Create the grocery collection using cosine distance."""

    # TODO 4: Call client.create_collection with:
    # - name=COLLECTION_NAME
    # - descriptive collection metadata
    # - embedding_function=embedding_function
    # - configuration={"hnsw": {"space": "cosine"}}
    return client.create_collection(
        name=COLLECTION_NAME,
        description="A collection of grocery items for similarity search",
        embedding_function=embedding_function,
        configuration={"hnsw": {"space": "cosine"}},
    )


def add_documents(
    collection: Any,
    texts: Sequence[str] = TEXTS,
    kinds: Sequence[str] = KINDS,
) -> None:
    """Add aligned documents, metadata, and stable IDs to the collection."""

    # TODO 5: Use build_ids and build_metadatas, then call collection.add.
    # Chroma validates documents as a list, so convert the generic Sequence.
    ids = build_ids(texts)
    metadatas = build_metadatas(texts, kinds)
    collection.add(documents=list(texts), metadatas=metadatas, ids=ids)


def normalize_queries(query_input: str | Sequence[str]) -> list[str]:
    """Return a validated, non-empty list of non-blank query strings."""

    # TODO 6: Treat one string as one query, not as a sequence of characters.
    # Reject empty input and blank queries with ValueError.
    queries=[]
    if isinstance(query_input, str):
        if query_input is None or not query_input.strip():
            raise ValueError("Query cannot be empty or blank")
        queries.append(query_input.strip())
        if not queries:
            raise ValueError("Query cannot be empty or blank")
        return queries
    for query in query_input :
        if query is None or not query.strip():
            raise ValueError("Query cannot be empty or blank") 
        else:
            query = query.strip()
            queries.append(query.strip())
    if not queries:
        raise ValueError("Query cannot be empty or blank")
    return queries

def query_collection(
    collection: Any,
    query_input: str | Sequence[str],
    *,
    n_results: int = TOP_K,
    where: Mapping[str, Any] | None = None,
) -> Mapping[str, Any]:
    """Run one batched Chroma query and return the raw result mapping."""

    # TODO 7: Validate n_results, normalize the queries, and call
    # collection.query(query_texts=..., n_results=...). Include where only
    # when the caller supplied it.
    if n_results <= 0:
        raise ValueError("n_results must be a positive integer")
    queries = normalize_queries(query_input)
    if not queries:
        raise ValueError("Query cannot be empty or blank")
    collection_query_args = {
        "query_texts": queries,
        "n_results": n_results,
    }
    if where is not None:
        collection_query_args["where"] = where
    return collection.query(**collection_query_args)
    

def extract_hits(results: Mapping[str, Any]) -> list[list[SearchHit]]:
    """Convert Chroma's nested column-oriented query result into hit objects."""

    # TODO 8: Build one inner SearchHit list per input query. Corresponding
    # positions in ids, documents, distances, and metadatas describe one hit.
    # Raise ValueError when required result columns are missing or misaligned.
    if not all(key in results for key in ["ids", "documents", "distances", "metadatas"]):
        raise ValueError("Missing required result columns in Chroma query results")
    ids = results["ids"]
    documents = results["documents"]
    distances = results["distances"]
    metadatas = results["metadatas"]
    search_hit_list=[]
    search_hit_lists = []
    for i in range(len(ids)):
        lengths = (len(ids[i]), len(documents[i]), len(distances[i]), len(metadatas[i]))
        if len(set(lengths)) != 1:
                raise ValueError("Misaligned result columns in Chroma query results")
        for j in range(len(ids[i])):
            search_hit_list.append(SearchHit(ids[i][j], documents[i][j], distances[i][j], metadatas[i][j]))
        search_hit_lists.append(search_hit_list)
        search_hit_list=[]
    return search_hit_lists


def display_hits(queries: Sequence[str], hits_by_query: Sequence[Sequence[SearchHit]]) -> None:
    """Print every query followed by its ranked results and distances."""

    # TODO 9: Validate that queries and result groups align. Print a clear
    # no-results message for an empty group; otherwise print rank, ID, document,
    # and distance rounded to four decimal places.
    if len(queries) != len(hits_by_query):
        raise ValueError("Queries and result groups must align in length")
    for query, hits in zip(queries, hits_by_query):
        print(f"Query: {query}")
        if not hits:
            print("No results found.")
        else:
            for rank, hit in enumerate(hits, start=1):
                print(f"Rank: {rank}, ID: {hit.identifier}, Document: {hit.document}, Distance: {hit.distance:.4f}")
        print()


def main() -> None:
    """Create, populate, query, and display the ephemeral grocery collection."""

    embedding_function = create_embedding_function()
    client = create_client()
    collection = create_collection(client, embedding_function)
    add_documents(collection)

    print(f"Collection created: {collection.name}")
    print(f"Number of documents: {collection.count()}")

    queries = normalize_queries(QUERY_INPUT)
    raw_results = query_collection(collection, queries, n_results=TOP_K)
    hits_by_query = extract_hits(raw_results)
    display_hits(queries, hits_by_query)


if __name__ == "__main__":
    main()
