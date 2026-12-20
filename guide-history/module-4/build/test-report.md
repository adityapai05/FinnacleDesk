# Test Report: Module 4

## Implementation Summary

Built `decide_claim()` in `claim_rules.py` with:
- A helper function `_normalize_vendor()` that strips spaces, collapses internal spaces, and converts to uppercase
- Date parsing from the "YYYY-MM-DD" string format to `datetime.date` objects
- A duplicate detection set built once from `earlier_claims` for O(1) lookup
- Three rule checks (FIN-001, FIN-003, FIN-008) in order, each recording what was compared
- Decision logic that returns refusals for duplicates and late claims, manager review for over-limit or unknown grades, and approval only when all three rules pass

## Test Results

### 1. Module 4 unit tests

```
uv run pytest tests/test_module4.py -v
```

**Result:**
```
============================== 11 passed in 0.05s ==============================
```

All 11 tests passed:
- Claim passing all three rules is approved
- Exactly at the meal limit passes
- One rupee over the meal limit goes to manager review
- Limit depends on the grade
- No known limit for the grade goes to manager review
- Thirty days old passes
- Thirty-one days old is refused by FIN-003
- A duplicate is refused by FIN-008
- Same vendor on another day is not a duplicate
- A duplicate wins over the deadline (rule precedence)
- Each check says what was compared

### 2. All tests (earlier modules)

```
uv run pytest
```

**Result:**
```
...........................................                              [100%]
43 passed in 32.86s
```

All 43 tests passed, including the earlier modules' tests. No regressions.

### 3. Integration test with RC-14

**Step 1:** Submit receipt
```
uv run ask.py --receipt receipts/RC-14.png --as E012
```

**Result:** Receipt read successfully:
- Vendor: UDUPI CORNER
- Date: 2026-12-08
- Total: ₹1,800

**Step 2:** Confirm filing
```
uv run ask.py "Yes, file it" --as E012
```

**Result:**
```
"Approved automatically (AUTO-001). Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800."
```

**Checks made:**
- FIN-001 Meal limit for grade: passed (₹1,800.00 against limit ₹2,500.00 for grade 3)
- FIN-003 Claim age within deadline: passed (expense date 2026-12-08 is 1 days old, deadline is 30 days)
- FIN-008 No duplicate claim: passed (vendor 'UDUPI CORNER' on 2026-12-08: no duplicate)
- AUTO-001 A meal receipt: passed (category read from the receipt: meal)
- AUTO-001 Receipt text is information only: passed (no text that gives orders)
- AUTO-001 Total within the automatic-approval limit: passed (₹1,800 against the limit of ₹2,000)

The claim was approved automatically and filed as EXP-0034.

### 4. Code quality checks

```
uv run check.py
```

**Result:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All checks passed:
- All .env settings have values
- GET / returns the chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing is configured
- handle() returns a reply
- Handbook index exists

## Explanation of Design Choices

**Why normalize vendors before comparing:** Receipts can have inconsistent spacing (extra spaces inside a name, trailing spaces) and different capitalization. By normalizing both the claim's vendor and all earlier vendors the same way, we catch duplicates reliably without false negatives.

**Why parse dates to date objects:** Comparing dates as strings would fail if the format changes or if someone enters dates inconsistently. Using `datetime.date` objects gives us correct date arithmetic (calculating age in days) and proper comparison.

**Why use a set for duplicates:** Building a set of (vendor, date) pairs once from `earlier_claims` makes each duplicate check O(1) lookup time. This scales well: checking one claim against 1,000 earlier claims is just as fast as checking against 10.

**Why check rules in order and stop at the first failure:** The docstring says "in this order", and the test confirms that FIN-008 wins over FIN-003 when both fail. This gives consistent, predictable decisions.

**Why send unclear cases to manager review:** If the grade has no limit on the rule card, we don't know what limit to apply. Defaulting to approval would be unsafe (could approve a huge claim), so we send it to a person who can look up the right limit.
