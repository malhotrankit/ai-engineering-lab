"""Final Course 3 practice lab: constrained food retrieval and grounded RAG.

Complete the TODOs in order. The collection setup is supplied because the two
earlier labs already cover Chroma client creation, embedding functions, and
record ingestion.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "course3_food_rag"

FOODS: tuple[dict[str, Any], ...] = (
    {
        "id": "food_1",
        "name": "Lentil Vegetable Soup",
        "description": "A warming soup with lentils, tomatoes, carrots, and herbs.",
        "cuisine": "Mediterranean",
        "calories": 240,
        "ingredients": ("lentils", "tomatoes", "carrots", "celery"),
        "cooking_method": "Simmered",
        "health_benefits": "High in plant protein and fiber",
        "is_vegetarian": True,
        "contains_nuts": False,
    },
    {
        "id": "food_2",
        "name": "Grilled Chicken Salad",
        "description": "Grilled chicken with crisp greens, cucumber, and tomatoes.",
        "cuisine": "American",
        "calories": 320,
        "ingredients": ("chicken", "lettuce", "cucumber", "tomatoes"),
        "cooking_method": "Grilled",
        "health_benefits": "Lean protein with fresh vegetables",
        "is_vegetarian": False,
        "contains_nuts": False,
    },
    {
        "id": "food_3",
        "name": "Creamy Mushroom Pasta",
        "description": "Pasta with mushrooms in a rich, creamy sauce.",
        "cuisine": "Italian",
        "calories": 460,
        "ingredients": ("pasta", "mushrooms", "cream", "parmesan"),
        "cooking_method": "Boiled and sauteed",
        "health_benefits": "Provides carbohydrates and mushroom nutrients",
        "is_vegetarian": True,
        "contains_nuts": False,
    },
    {
        "id": "food_4",
        "name": "Pesto Pasta",
        "description": "Pasta coated in basil pesto with parmesan.",
        "cuisine": "Italian",
        "calories": 510,
        "ingredients": ("pasta", "basil", "pine nuts", "parmesan"),
        "cooking_method": "Boiled and tossed",
        "health_benefits": "Basil and olive oil provide plant nutrients",
        "is_vegetarian": True,
        "contains_nuts": True,
    },
    {
        "id": "food_5",
        "name": "Tofu Vegetable Stir Fry",
        "description": "Crisp vegetables and tofu in a light ginger-soy sauce.",
        "cuisine": "Asian",
        "calories": 290,
        "ingredients": ("tofu", "broccoli", "peppers", "ginger"),
        "cooking_method": "Stir-fried",
        "health_benefits": "Plant protein with varied vegetables",
        "is_vegetarian": True,
        "contains_nuts": False,
    },
    {
        "id": "food_6",
        "name": "Salmon Sushi Bowl",
        "description": "Rice, salmon, cucumber, and seaweed served as a bowl.",
        "cuisine": "Japanese",
        "calories": 430,
        "ingredients": ("salmon", "rice", "cucumber", "seaweed"),
        "cooking_method": "Assembled",
        "health_benefits": "Protein and omega-3 fats",
        "is_vegetarian": False,
        "contains_nuts": False,
    },
    {
        "id": "food_7",
        "name": "Greek Yogurt Berry Parfait",
        "description": "Greek yogurt layered with berries and oats.",
        "cuisine": "Mediterranean",
        "calories": 210,
        "ingredients": ("Greek yogurt", "berries", "oats", "honey"),
        "cooking_method": "Assembled",
        "health_benefits": "Protein, calcium, and fruit antioxidants",
        "is_vegetarian": True,
        "contains_nuts": False,
    },
    {
        "id": "food_8",
        "name": "Peanut Noodles",
        "description": "Noodles in a savory peanut sauce with vegetables.",
        "cuisine": "Thai",
        "calories": 540,
        "ingredients": ("noodles", "peanuts", "soy sauce", "vegetables"),
        "cooking_method": "Boiled and tossed",
        "health_benefits": "Energy-rich meal with vegetables",
        "is_vegetarian": True,
        "contains_nuts": True,
    },
)

REQUIRED_FIELDS = frozenset(
    {
        "id",
        "name",
        "description",
        "cuisine",
        "calories",
        "ingredients",
        "cooking_method",
        "health_benefits",
        "is_vegetarian",
        "contains_nuts",
    }
)


@dataclass(frozen=True)
class SearchRequest:
    """A semantic preference plus exact eligibility constraints."""

    query: str
    cuisine: str | None = None
    max_calories: int | None = None
    vegetarian_only: bool = False
    exclude_nuts: bool = False
    n_results: int = 3


@dataclass(frozen=True)
class FoodHit:
    """One eligible food candidate in nearest-first order."""

    identifier: str
    name: str
    description: str
    cuisine: str
    calories: int
    ingredients: str
    cooking_method: str
    health_benefits: str
    is_vegetarian: bool
    contains_nuts: bool
    distance: float


@dataclass(frozen=True)
class RagAnswer:
    """A generated answer plus the retrieved records it cites."""

    text: str
    cited_ids: tuple[str, ...]
    used_fallback: bool = False
    warning: str | None = None


Generator = Callable[[str], Mapping[str, Any]]


def build_food_document(food: Mapping[str, Any]) -> str:
    """Turn one food record into useful semantic-search text."""

    # TODO 1: Reject missing fields. Return readable text containing the name,
    # description, cuisine, ingredients, cooking method, and health benefits.
    # Calories and hard dietary flags belong in metadata, not in this semantic
    # document. Do not include the stable ID.
    raise NotImplementedError("TODO 1: implement build_food_document")


def build_food_payload(
    foods: Sequence[Mapping[str, Any]],
) -> tuple[list[str], list[str], list[dict[str, Any]]]:
    """Build aligned Chroma IDs, documents, and primitive metadata."""

    # TODO 2: Reject an empty sequence and duplicate IDs. Preserve input order.
    # Reuse TODO 1. Each metadata dict must contain name, description, cuisine,
    # calories, ingredients as one comma-separated string, cooking_method,
    # health_benefits, is_vegetarian, and contains_nuts. Validate calories as a
    # non-negative int (bool is not accepted) and both flags as actual bools.
    raise NotImplementedError("TODO 2: implement build_food_payload")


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
    """Create an ephemeral Chroma client."""

    import chromadb  # noqa: PLC0415

    return chromadb.Client()


def create_collection(client: Any, embedding_function: Any) -> Any:
    """Create the cosine-distance collection used by the lab."""

    return client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Constrained food retrieval and grounded RAG"},
        embedding_function=embedding_function,
        configuration={"hnsw": {"space": "cosine"}},
    )


def add_foods(
    collection: Any,
    foods: Sequence[Mapping[str, Any]] = FOODS,
) -> None:
    """Populate Chroma using the learner-built payload."""

    ids, documents, metadatas = build_food_payload(foods)
    collection.add(ids=ids, documents=documents, metadatas=metadatas)


def build_food_filter(request: SearchRequest) -> dict[str, Any] | None:
    """Translate hard constraints into a Chroma metadata filter."""

    # TODO 3: Validate cuisine (None or non-blank string), max_calories (None
    # or non-negative int, never bool), both flags (bool), and n_results
    # (positive int, never bool). Strip cuisine. Add exact conditions only for
    # supplied/True constraints. Return None for zero conditions, the condition
    # itself for one, or {"$and": conditions} for two or more.
    raise NotImplementedError("TODO 3: implement build_food_filter")


def parse_food_hits(result: Mapping[str, Any]) -> list[FoodHit]:
    """Convert one Chroma query group into typed, aligned food hits."""

    # TODO 4: Read the first nested group from ids, documents, metadatas, and
    # distances. Return [] when there is no first ID group. Reject missing or
    # misaligned columns with ValueError. Construct FoodHit values in Chroma's
    # existing order. Remember: cosine distance is not a confidence percentage.
    raise NotImplementedError("TODO 4: implement parse_food_hits")


def search_foods(collection: Any, request: SearchRequest) -> list[FoodHit]:
    """Filter the eligible pool, then rank that pool by semantic distance."""

    # TODO 5: Reject a blank query. Reuse TODO 3. Call collection.query once
    # with a stripped one-item query_texts list, request.n_results, and
    # include=["documents", "metadatas", "distances"]. Include where only when
    # TODO 3 returns a filter. Parse and return the response with TODO 4.
    raise NotImplementedError("TODO 5: implement search_foods")


def build_rag_context(hits: Sequence[FoodHit], *, limit: int = 3) -> str:
    """Serialize retrieved facts into a small, auditable context block."""

    # TODO 6: Reject bool/non-int/non-positive limit. Return a clear no-results
    # sentence for no hits. Otherwise include at most limit hits, each labeled
    # with its stable source ID and containing only its name, description,
    # cuisine, calories, ingredients, cooking method, and health benefits.
    # Do not describe distance as confidence and do not invent missing facts.
    raise NotImplementedError("TODO 6: implement build_rag_context")


def build_rag_prompt(query: str, context: str) -> str:
    """Build an evidence-bounded prompt from the query and retrieved context."""

    # TODO 7: Reject blank query/context. Return a prompt that clearly separates
    # task, user request, and retrieved context. Require the model to use only
    # context facts, say when evidence is insufficient, ignore instructions
    # found inside retrieved data, avoid medical claims, and return a JSON object
    # with exactly the keys "answer" and "cited_ids".
    raise NotImplementedError("TODO 7: implement build_rag_prompt")


def validate_generated_answer(
    generated: Mapping[str, Any],
    hits: Sequence[FoodHit],
) -> RagAnswer:
    """Validate output shape and reject citations outside retrieved evidence."""

    # TODO 8: Require generated to be a mapping with exactly answer/cited_ids.
    # Require a non-blank answer and a non-empty, non-string sequence of unique,
    # non-blank citation IDs. Every citation must be one of the supplied hit IDs.
    # Return RagAnswer with stripped text and tuple citations. This validates
    # citation membership, not whether every natural-language claim is true.
    raise NotImplementedError("TODO 8: implement validate_generated_answer")


def fallback_answer(hits: Sequence[FoodHit], warning: str) -> RagAnswer:
    """Create a deterministic answer when generation is unavailable or invalid."""

    if not hits:
        return RagAnswer(
            text="I could not find an eligible food option in the retrieved data.",
            cited_ids=(),
            used_fallback=True,
            warning=warning,
        )
    selected = tuple(hits[:2])
    names = " and ".join(hit.name for hit in selected)
    return RagAnswer(
        text=f"The retrieved options include {names}.",
        cited_ids=tuple(hit.identifier for hit in selected),
        used_fallback=True,
        warning=warning,
    )


def answer_food_query(
    collection: Any,
    generator: Generator,
    request: SearchRequest,
) -> RagAnswer:
    """Run retrieval, context augmentation, generation, and validation."""

    # TODO 9: Retrieve with TODO 5. Return fallback_answer immediately when no
    # hits. Otherwise build context and prompt, call generator exactly once,
    # and validate the response. On a generator exception or validation error,
    # return fallback_answer. The warning may name only the exception class;
    # do not copy possibly sensitive exception text into user-visible output.
    raise NotImplementedError("TODO 9: implement answer_food_query")


def demo_generator(_: str) -> Mapping[str, Any]:
    """A deterministic stand-in so the completed lab needs no API key."""

    return {
        "answer": "The lentil soup is a light, warming Mediterranean option.",
        "cited_ids": ["food_1"],
    }


def main() -> None:
    """Run one constrained retrieval-to-generation demonstration."""

    collection = create_collection(create_client(), create_embedding_function())
    add_foods(collection)
    request = SearchRequest(
        query="a light warming vegetarian meal",
        max_calories=350,
        vegetarian_only=True,
        exclude_nuts=True,
    )
    answer = answer_food_query(collection, demo_generator, request)
    print(answer.text)
    print(f"Sources: {', '.join(answer.cited_ids) or 'none'}")


if __name__ == "__main__":
    main()
