# Module 2: Code Generation Plan

## Step 1: Fill `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` and store matches with their positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] For each rule, calculate text boundaries: start = end of heading line, end = start of next heading (or end of file)
- [x] Extract text slice, strip leading/trailing whitespace
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Build dict with rule_id, title, text, full_content
- [x] Return list of rule dicts

**Why:** The handbook has a consistent format after cleaning. Finding all headings first lets us calculate boundaries accurately, so each rule's text stops at the next heading and the last rule runs to the end.

---

## Step 2: Fill `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract ids[0], distances[0], metadatas[0] from the result (Chroma wraps in lists)
- [x] For each result, build a passage dict with metadata fields plus score
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return the list of passages

**Why:** Chroma returns results as nested lists (supporting batch queries), so we extract the first element. The score clamps to [0, 1] because cosine distance can be slightly outside that range due to floating-point errors. Chroma already orders results best first.

---

## Step 3: Fill `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply using `RULE_ID.findall(reply)`
- [x] Iterate through found IDs, keeping only those in the valid set
- [x] Track seen IDs to deduplicate
- [x] Return list of rule IDs in order of first appearance

**Why:** Using a set for valid IDs gives O(1) lookup. The regex finds IDs in any context (parentheses, mid-sentence, etc.) because it uses word boundaries. Tracking seen IDs preserves order while removing duplicates.

---

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` – verify all tests pass except live test (skipped)
- [x] Check output for "passed" in summary line

---

## Step 5: Build the index
- [x] Run `uv run build_index.py` with Gemini API key in `.env`
- [x] Verify output ends with "Rules indexed: 12"

---

## Step 6: Test via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

---

## Step 7: Run checks
- [x] Run `uv run check.py` – verify all lines pass (ruff, mypy)

