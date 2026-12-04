# Local Lab: ChromaDB Text Similarity Search

This is an unsolved local version of the Course 3 online lab. It keeps the
course's grocery dataset and `all-MiniLM-L6-v2` embedding model, but separates
the work into small functions that can be checked independently.

Do not copy the completed script from the online lab. Complete the TODOs in
`similarity_search_lab.py` in order, run the fast checker, and then run the real
Chroma integration check.

## What you will practice

- Create an ephemeral Chroma client and a cosine-distance collection.
- Attach a SentenceTransformer embedding function to the collection.
- Add documents, stable IDs, and useful metadata.
- Run single-query and batched similarity searches.
- Interpret Chroma's nested query result structure.
- Remember that Chroma returns distances: lower values rank nearer.
- Apply a metadata filter without confusing it with semantic ranking.

## Isolated setup

Use a dedicated environment so the course's pinned dependencies do not change
the main project's environment:

```bash
python3.12 -m venv .venv-course3
source .venv-course3/bin/activate
python -m pip install --upgrade pip
python -m pip install -r coursera_notes/course_3_chromadb_similarity_lab/requirements.txt
```

The first real run downloads the `all-MiniLM-L6-v2` model. No API key is
required. Keep downloaded model files in the normal local cache; do not add
them to Git.

## Work sequence

Open `similarity_search_lab.py` and complete these TODOs:

1. `build_ids` - return stable IDs `food_1`, `food_2`, and so on.
2. `build_metadatas` - create one metadata dictionary per grocery item.
3. `create_embedding_function` - configure `all-MiniLM-L6-v2` on CPU.
4. `create_collection` - attach the embedding function and use cosine space.
5. `add_documents` - add aligned documents, metadata, and IDs.
6. `normalize_queries` - accept one string or a non-empty sequence of strings.
7. `query_collection` - execute a batched query and optionally apply `where`.
8. `extract_hits` - turn Chroma's nested column-oriented result into
   `list[list[SearchHit]]`.
9. `display_hits` - print each query and its ranked ID, document, and distance.

Run the fast checks after each TODO:

```bash
python coursera_notes/course_3_chromadb_similarity_lab/check_lab.py
```

The fast checker uses fake clients and results. It checks your Python and API
logic without importing Chroma, downloading a model, or using the network.

After all fast checks pass, run the real integration check:

```bash
python coursera_notes/course_3_chromadb_similarity_lab/check_lab.py --integration
```

Finally, run the application:

```bash
python coursera_notes/course_3_chromadb_similarity_lab/similarity_search_lab.py
```

## Practice extension

After the single query `"apple"` works, change `QUERY_INPUT` to:

```python
QUERY_INPUT = ["apple", "red", "fresh"]
```

Then try a metadata-constrained query:

```python
where={"kind": "fruit"}
```

Predict the effect before running it. The filter decides which records are
eligible; the vector query ranks only the eligible records.

## Completion evidence

Submit these for review:

1. Your completed `similarity_search_lab.py`.
2. The output from the fast checker.
3. The output from the integration checker.
4. Your answers in `review_questions.md`.

The lab is not complete merely because it runs. You should also be able to
explain the nested results, the meaning of distance, and why a filter can
improve one query while hiding a useful candidate in another.

