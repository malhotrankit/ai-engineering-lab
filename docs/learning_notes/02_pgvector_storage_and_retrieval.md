# 02 - pgvector storage and retrieval (week 2, 8-9 Dec 2026)

Task 8: interview notes. Rules:
- Answer FROM MEMORY first, 2-3 sentences each, the way you would say it out loud.
- Only after writing, look things up to fix gaps (mark corrections with "FIX:").
- Where it fits, end with something you actually built, saw or measured.

Time box: about 15 minutes. If short on time, do the starred (*) ones first.

---

## Schema design

### 1. * Why did you use two tables (documents + chunks) instead of one?

A:

### 2. Why vector(768) and not the model's full 3072 dimensions?

A:

### 3. What is an index, and why was a separate index on chunks.document_id unnecessary in your schema?

A:

### 4. How do you make ingestion idempotent (re-running it does not create duplicates)?

A:

## Retrieval

### 5. * Walk me through what happens when a question is asked (question -> top-k chunks).

A:

### 6. * Vector search always returns k rows. What problem does that cause, and how do you guard against it?

A:
(your numbers: iPhone question best distance 0.15; weather question 0.48-0.52, flat)

## Bugs you hit (good interview stories)

### 7. * Tell me about a bug you debugged this week.
(pick one: the script that hung because a helper opened a second connection,
 or the embedding API returning 1 vector for 4 texts)

A:

### 8. Why should a helper function receive the database connection instead of opening its own?

A:

## Python

### 9. What does zip do with lists of different lengths, and why does that matter in your pipeline?

A:

### 10. Why must enumerate come before filtering out blank chunks?

A:
