"""Course 3 challenge lab: implement similarity search from first principles.

Purpose
-------
Understand the calculations that a vector index performs before using ChromaDB.
This is a course exercise, not part of the main ``ai_engineering_lab`` package.

Rules
-----
1. Complete the TODO functions in order.
2. Use only Python and ``math``; do not use NumPy, SciPy, or a vector database.
3. Do not change ``run_verification`` merely to make a failing check pass.
4. Run the lab with:

   python3 coursera_notes/course_3_similarity_search_lab.py

5. When every check passes, answer the review questions printed by the script.

Important precision
-------------------
Negative dot product can be useful as a ranking objective, but it is not a
mathematical distance metric. Cosine distance is defined here as
``1 - cosine_similarity``; it is useful for ranking but does not satisfy every
metric axiom in all settings.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

Vector = Sequence[float]


@dataclass(frozen=True)
class Candidate:
    """A small document and its precomputed teaching vector."""

    identifier: str
    text: str
    vector: tuple[float, ...]


# These small vectors are intentionally supplied so the lab needs no model
# download. Their dimensions are teaching features, not real neural-embedding
# dimensions. Modern embedding dimensions are generally latent and should not
# be interpreted as named human features.
CANDIDATES = (
    Candidate(
        "software-lead",
        "The lead developer fixed defects introduced during implementation.",
        (0.90, 0.10, 0.20),
    ),
    Candidate(
        "software-qa",
        "The quality engineer reported a difficult software bug.",
        (0.82, 0.18, 0.10),
    ),
    Candidate(
        "summer-insects",
        "The entomologist observed insects during the summer.",
        (0.05, 0.95, 0.10),
    ),
    Candidate(
        "spider-research",
        "The arachnologist studied spiders and other arthropods.",
        (0.10, 0.90, 0.15),
    ),
)

QUERY_TEXT = "Who is responsible for a coding project and fixing mistakes?"
QUERY_VECTOR = (0.95, 0.05, 0.15)


def validate_vector(vector: Vector) -> None:
    """Reject empty vectors and non-finite components."""

    if not vector:
        raise ValueError("a vector must contain at least one component")
    if not all(math.isfinite(component) for component in vector):
        raise ValueError("vector components must be finite numbers")


def validate_pair(vector1: Vector, vector2: Vector) -> None:
    """Validate two vectors before performing a pairwise operation."""

    validate_vector(vector1)
    validate_vector(vector2)
    if len(vector1) != len(vector2):
        raise ValueError("vectors must have the same dimensionality")


def euclidean_distance(vector1: Vector, vector2: Vector) -> float:
    """Return the L2 distance; smaller values mean closer vectors."""

    validate_pair(vector1, vector2)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(vector1, vector2)))


def dot_product(vector1: Vector, vector2: Vector) -> float:
    """Return the dot-product similarity; larger values rank higher."""

    validate_pair(vector1, vector2)
    return sum(x * y for x, y in zip(vector1, vector2))


def l2_norm(vector: Vector) -> float:
    """Return a vector's magnitude, also called its L2 norm."""

    validate_vector(vector)
    return math.sqrt(sum(x**2 for x in vector))


def normalize(vector: Vector) -> tuple[float, ...]:
    """Return a unit-length copy and reject a zero vector."""

    norm = l2_norm(vector)
    if norm == 0:
        raise ValueError("cannot normalize a zero vector")
    return tuple(x / norm for x in vector)


def cosine_similarity(vector1: Vector, vector2: Vector) -> float:
    """Return cosine similarity in [-1, 1]; larger values rank higher."""

    validate_pair(vector1, vector2)
    norm1 = l2_norm(vector1)
    norm2 = l2_norm(vector2)
    if norm1 == 0 or norm2 == 0:
        raise ValueError("cannot compute cosine similarity with a zero vector")
    return dot_product(vector1, vector2) / (norm1 * norm2)


def cosine_distance(vector1: Vector, vector2: Vector) -> float:
    """Return 1 minus cosine similarity; smaller values rank higher."""

    return 1.0 - cosine_similarity(vector1, vector2)


def rank_by_cosine(
    query_vector: Vector,
    candidates: Sequence[Candidate],
    top_k: int,
) -> list[tuple[Candidate, float]]:
    """Return the top-k candidates ordered by descending cosine similarity."""

    validate_vector(query_vector)
    if top_k < 1 or top_k > len(candidates):
        raise ValueError("top_k must be between 1 and the number of candidates")

    # 1. Calculate one score per candidate.
    scores = [
        (candidate, cosine_similarity(query_vector, candidate.vector))
        for candidate in candidates
    ]
    # 2. Sort (candidate, score) pairs from highest score to lowest.
    scores.sort(key=lambda x: x[1], reverse=True)
    # 3. Return only the first top_k pairs.
    return scores[:top_k]


def _assert_close(actual: float, expected: float, label: str) -> None:
    if not math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9):
        raise AssertionError(f"{label}: expected {expected}, received {actual}")


def _expect_value_error(operation_name: str, operation: object) -> None:
    if not callable(operation):
        raise TypeError("verification operation must be callable")
    try:
        operation()
    except ValueError:
        return
    raise AssertionError(f"{operation_name}: expected ValueError")


def run_verification() -> None:
    """Check correctness and important edge cases after implementation."""

    _assert_close(
        euclidean_distance((0.0, 0.0), (3.0, 4.0)),
        5.0,
        "Euclidean 3-4-5 check",
    )
    _assert_close(
        euclidean_distance((1.0, 2.0), (1.0, 2.0)),
        0.0,
        "Euclidean self-distance",
    )
    _assert_close(dot_product((1.0, 2.0, 3.0), (4.0, -5.0, 6.0)), 12.0, "dot product")
    _assert_close(l2_norm((3.0, 4.0)), 5.0, "L2 norm")

    normalized = normalize((3.0, 4.0))
    _assert_close(normalized[0], 0.6, "normalized first component")
    _assert_close(normalized[1], 0.8, "normalized second component")
    _assert_close(l2_norm(normalized), 1.0, "normalized vector length")

    _assert_close(cosine_similarity((1.0, 0.0), (0.0, 1.0)), 0.0, "orthogonal cosine")
    _assert_close(cosine_similarity((2.0, 0.0), (8.0, 0.0)), 1.0, "parallel cosine")
    _assert_close(cosine_similarity((1.0, 0.0), (-1.0, 0.0)), -1.0, "opposite cosine")
    _assert_close(cosine_distance((1.0, 0.0), (-1.0, 0.0)), 2.0, "cosine distance")

    _expect_value_error("dimension mismatch", lambda: dot_product((1.0,), (1.0, 2.0)))
    _expect_value_error("zero-vector normalization", lambda: normalize((0.0, 0.0)))
    _expect_value_error("zero-vector cosine", lambda: cosine_similarity((0.0, 0.0), (1.0, 0.0)))
    _expect_value_error("invalid top_k", lambda: rank_by_cosine(QUERY_VECTOR, CANDIDATES, 0))

    ranked = rank_by_cosine(QUERY_VECTOR, CANDIDATES, top_k=2)
    identifiers = [candidate.identifier for candidate, _score in ranked]
    if identifiers != ["software-lead", "software-qa"]:
        raise AssertionError(
            "ranking: expected ['software-lead', 'software-qa'], "
            f"received {identifiers}"
        )
    if ranked[0][1] < ranked[1][1]:
        raise AssertionError("ranking scores must be in descending order")

    # For normalized vectors: dot(a, b) == cosine(a, b), and
    # squared_L2(a, b) == 2 - 2 * cosine(a, b).
    unit_a = normalize((3.0, 4.0))
    unit_b = normalize((4.0, 3.0))
    _assert_close(
        dot_product(unit_a, unit_b),
        cosine_similarity(unit_a, unit_b),
        "unit-vector identity",
    )
    _assert_close(
        euclidean_distance(unit_a, unit_b) ** 2,
        2.0 - (2.0 * cosine_similarity(unit_a, unit_b)),
        "L2/cosine identity",
    )


REVIEW_ANSWERS = (
    (
        "1. For each implemented score, does a larger or smaller value rank higher?",
        "Euclidean and cosine distances rank smaller values higher. Dot-product "
        "and cosine similarities rank larger values higher. L2 norm measures "
        "magnitude and is not a pairwise retrieval score in this lab.",
    ),
    (
        "2. Why can dot product and cosine similarity produce different rankings?",
        "Dot product is sensitive to vector magnitude, while cosine similarity "
        "compares direction independently of magnitude. Large-magnitude vectors "
        "can therefore rank differently under dot product.",
    ),
    (
        "3. When do dot product and cosine similarity become equivalent?",
        "When both vectors are L2-normalized to unit length, their dot product "
        "equals their cosine similarity.",
    ),
    (
        "4. Why is cosine similarity undefined for a zero vector?",
        "Cosine similarity divides the dot product by both vector magnitudes. A "
        "zero vector has magnitude zero, so the calculation would divide by zero.",
    ),
    (
        "5. Why must stored and query embeddings have the same dimensionality?",
        "Pairwise calculations require corresponding components from the same "
        "embedding space. Different dimensions cannot be compared component by "
        "component and may indicate incompatible embedding models.",
    ),
    (
        "6. Why should an application follow the embedding model's recommended metric?",
        "The model's training and normalization determine which geometry represents "
        "similarity. A different metric can reorder neighbors and reduce retrieval "
        "quality, so follow the recommendation and verify it with application evals.",
    ),
    (
        "7. What does a high similarity score prove, and what does it not prove?",
        "It proves only that the model placed two vectors close together under the "
        "configured metric. It does not prove factual correctness, exact equivalence, "
        "task relevance, citation support, authorization, or causation.",
    ),
)


def main() -> None:
    try:
        run_verification()
    except (AssertionError, ValueError) as error:
        print(f"LAB INCOMPLETE: {error}")
        raise SystemExit(1) from error

    print("All automated checks passed.")
    print(f"Query: {QUERY_TEXT}")
    for position, (candidate, score) in enumerate(
        rank_by_cosine(QUERY_VECTOR, CANDIDATES, top_k=2),
        start=1,
    ):
        print(f"{position}. {candidate.identifier}: {score:.4f} — {candidate.text}")

    print("\nReview questions and answers:")
    for question, answer in REVIEW_ANSWERS:
        print(question)
        print(f"Answer: {answer}\n")


if __name__ == "__main__":
    main()
