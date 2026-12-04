"""Unsolved Course 3 lab: structured employee search with ChromaDB.

This lab deliberately focuses on skills not fully exercised in the earlier
grocery similarity lab: converting structured rows into retrieval documents,
designing filterable metadata, combining filters with semantic ranking, and
performing safe update/delete operations.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

COLLECTION_NAME = "course3-employee-search"
MODEL_NAME = "all-MiniLM-L6-v2"

EMPLOYEES: tuple[dict[str, Any], ...] = (
    {
        "id": "employee_1",
        "name": "John Doe",
        "experience": 5,
        "department": "Engineering",
        "role": "Software Engineer",
        "skills": "Python, JavaScript, React, Node.js, databases",
        "location": "New York",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_2",
        "name": "Jane Smith",
        "experience": 8,
        "department": "Marketing",
        "role": "Marketing Manager",
        "skills": "Digital marketing, SEO, analytics, social media",
        "location": "Los Angeles",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_4",
        "name": "Michael Brown",
        "experience": 12,
        "department": "Engineering",
        "role": "Senior Software Engineer",
        "skills": "Java, Spring Boot, microservices, cloud architecture, DevOps",
        "location": "San Francisco",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_6",
        "name": "David Lee",
        "experience": 15,
        "department": "Engineering",
        "role": "Engineering Manager",
        "skills": "Team leadership, project management, software architecture, mentoring",
        "location": "Seattle",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_8",
        "name": "Chris Evans",
        "experience": 20,
        "department": "Engineering",
        "role": "Senior Architect",
        "skills": "System design, distributed systems, cloud platforms, technical strategy",
        "location": "New York",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_10",
        "name": "Alex Rodriguez",
        "experience": 18,
        "department": "Engineering",
        "role": "Lead Software Engineer",
        "skills": "Full-stack development, React, Python, machine learning, data science",
        "location": "Denver",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_12",
        "name": "Kevin Martinez",
        "experience": 10,
        "department": "Engineering",
        "role": "DevOps Engineer",
        "skills": "Docker, Kubernetes, AWS, CI/CD pipelines, infrastructure automation",
        "location": "Phoenix",
        "employment_type": "Full-time",
    },
    {
        "id": "employee_15",
        "name": "Olivia Moore",
        "experience": 12,
        "department": "Engineering",
        "role": "Principal Engineer",
        "skills": "Technical leadership, system architecture, performance optimization, mentoring",
        "location": "San Francisco",
        "employment_type": "Full-time",
    },
)

REQUIRED_FIELDS = frozenset(
    {
        "id",
        "name",
        "experience",
        "department",
        "role",
        "skills",
        "location",
        "employment_type",
    }
)


@dataclass(frozen=True)
class EmployeeHit:
    """One similarity-ranked employee result."""

    identifier: str
    name: str
    role: str
    experience: int
    location: str
    document: str
    distance: float


def build_employee_document(employee: Mapping[str, Any]) -> str:
    """Create the semantic-search text for one structured employee row."""

    # TODO 1: Validate that every REQUIRED_FIELDS key exists. Return one clear
    # sentence containing role, experience, department, skills, location, and
    # employment type. Do not include the employee ID in the semantic text.
    raise NotImplementedError("TODO 1: implement build_employee_document")


def build_employee_payload(
    employees: Sequence[Mapping[str, Any]],
) -> tuple[list[str], list[str], list[dict[str, Any]]]:
    """Return aligned IDs, documents, and filterable metadata."""

    # TODO 2: Reject an empty sequence, missing required fields, and duplicate
    # IDs. Preserve input order. Build each document with TODO 1. Metadata must
    # contain name, department, role, experience, location, and employment_type
    # but not id or skills.
    raise NotImplementedError("TODO 2: implement build_employee_payload")


def create_embedding_function() -> Any:
    """Create the local SentenceTransformer embedding function."""

    from chromadb.utils.embedding_functions import (  # noqa: PLC0415
        SentenceTransformerEmbeddingFunction,
    )

    return SentenceTransformerEmbeddingFunction(
        model_name=MODEL_NAME,
        device="cpu",
        normalize_embeddings=False,
    )


def create_client() -> Any:
    """Create an ephemeral Chroma client for this practice lab."""

    import chromadb  # noqa: PLC0415

    return chromadb.Client()


def create_collection(client: Any, embedding_function: Any) -> Any:
    """Create a cosine-distance employee collection."""

    return client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Structured employee search practice"},
        embedding_function=embedding_function,
        configuration={"hnsw": {"space": "cosine"}},
    )


def add_employees(
    collection: Any,
    employees: Sequence[Mapping[str, Any]] = EMPLOYEES,
) -> None:
    """Add aligned employee IDs, documents, and metadata to Chroma."""

    # TODO 3: Build the payload with TODO 2 and call collection.add exactly
    # once. Remember: add inserts; it is not the same operation as upsert.
    raise NotImplementedError("TODO 3: implement add_employees")


def build_senior_locations_filter(
    min_experience: int,
    locations: Sequence[str],
) -> dict[str, Any]:
    """Build an AND filter for minimum experience and allowed locations."""

    # TODO 4: Reject bool/non-int/negative experience. Reject a string passed
    # as the whole locations argument, an empty sequence, and blank locations.
    # Strip locations and return an $and containing $gte and $in conditions.
    raise NotImplementedError("TODO 4: implement build_senior_locations_filter")


def get_matching_employees(
    collection: Any,
    where: Mapping[str, Any],
) -> Mapping[str, Any]:
    """Retrieve exact metadata matches without similarity ranking."""

    # TODO 5: Reject an empty filter, call collection.get(where=...), and
    # return Chroma's raw result mapping.
    raise NotImplementedError("TODO 5: implement get_matching_employees")


def search_employees(
    collection: Any,
    query: str,
    *,
    n_results: int = 3,
    where: Mapping[str, Any] | None = None,
) -> Mapping[str, Any]:
    """Run one semantic query, optionally within a metadata-filtered pool."""

    # TODO 6: Reject a blank query and non-positive n_results. Strip the query,
    # pass it as a one-item query_texts list, include where only when supplied,
    # call collection.query exactly once, and return the raw result.
    raise NotImplementedError("TODO 6: implement search_employees")


def update_employee_record(collection: Any, employee: Mapping[str, Any]) -> None:
    """Update one existing employee by stable ID."""

    # TODO 7: Reuse TODO 2 with a one-item sequence and call collection.update
    # exactly once with aligned ids, documents, and metadatas. Changing the
    # document means its embedding must be regenerated by Chroma.
    raise NotImplementedError("TODO 7: implement update_employee_record")


def preview_and_delete(
    collection: Any,
    where: Mapping[str, Any],
    *,
    confirm: bool = False,
) -> Mapping[str, Any]:
    """Preview filter matches and delete exactly those IDs when confirmed."""

    # TODO 8: Reject an empty filter. First call collection.get(where=...).
    # Return the preview without deleting unless confirm is True. If confirmed,
    # read the flat preview["ids"] list and call collection.delete(ids=...)
    # only when at least one ID matched.
    raise NotImplementedError("TODO 8: implement preview_and_delete")


def main() -> None:
    """Create, populate, filter, and search the ephemeral employee collection."""

    embedding_function = create_embedding_function()
    client = create_client()
    collection = create_collection(client, embedding_function)
    add_employees(collection)

    where = build_senior_locations_filter(
        8,
        ["San Francisco", "New York", "Seattle"],
    )
    exact_matches = get_matching_employees(collection, where)
    print(f"Eligible employees: {len(exact_matches['ids'])}")

    results = search_employees(
        collection,
        "senior Python developer with full-stack experience",
        n_results=3,
        where=where,
    )
    for rank, (identifier, metadata, distance) in enumerate(
        zip(results["ids"][0], results["metadatas"][0], results["distances"][0]),
        start=1,
    ):
        print(
            f"{rank}. {metadata['name']} ({identifier}) - "
            f"{metadata['role']}, distance={distance:.4f}"
        )


if __name__ == "__main__":
    main()
