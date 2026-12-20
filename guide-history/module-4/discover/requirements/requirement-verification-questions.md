# Requirement Verification Questions: Module 4

## Questions

### 1. Rule check order
The tests show that a duplicate wins over the deadline (FIN-008 before FIN-003). Should the meal limit check (FIN-001) also run before FIN-003 and FIN-008, or should refusals (FIN-003, FIN-008) be checked first?

**Options:**
- A. Check all three rules in document order: FIN-001, then FIN-003, then FIN-008, and return the first failure (recommended)
- B. Check refusals first (FIN-003, FIN-008), then the meal limit (FIN-001)
- C. Check the meal limit first, then refusals
- D. Other (please describe)

**Recommendation:** A. The docstring lists them as "FIN-001, FIN-003, FIN-008" and says "in this order", so I'll check them in that order and return the first rule that fails.

[Answer]: A

---

### 2. Date parsing
The claim has `expense_date` as a string (YYYY-MM-DD format). Should I parse it inside `decide_claim()` or assume the caller has already parsed it?

**Options:**
- A. Parse the string to a `date` object inside `decide_claim()` (recommended)
- B. Assume the caller passes a `date` object, not a string
- C. Accept both string and date, parsing only if needed
- D. Other (please describe)

**Recommendation:** A. The docstring says the expense_date is "YYYY-MM-DD", which suggests a string, and the test passes `claim(expense_date="2026-12-07")`. Parsing it inside the function keeps the function safe.

[Answer]: A

---

### 3. Vendor normalization
To compare vendors ignoring capitals and extra spaces, should I strip leading/trailing spaces as well as collapsing internal spaces?

**Options:**
- A. Strip leading/trailing spaces, collapse internal spaces, and convert to uppercase (recommended)
- B. Only collapse spaces and convert to uppercase
- C. Use a simple `.strip().lower()` or `.strip().upper()`
- D. Other (please describe)

**Recommendation:** A. The example shows "Cafe  Aroma " (with trailing space and double internal space) matching "CAFE AROMA". Stripping and collapsing all spaces is safest.

[Answer]: A

---

### 4. Check result details
Each check needs `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. What level of detail should the "checked" field contain?

**Options:**
- A. Human-readable comparison like "₹1,200 against limit ₹2,500 for grade 3" (recommended)
- B. Just the values: "1200, 2500, 3"
- C. A technical description: "amount=1200, limit=2500"
- D. Other (please describe)

**Recommendation:** A. The existing code in `claim_decision.py` uses human-readable checks like "category read from the receipt: meal", so I'll follow that pattern.

[Answer]: A

---

## Assumptions

1. **Empty grade is unknown**: If `claim["grade"]` is an empty string, there's no limit on the rule card, so the claim goes to manager review (the tests confirm this).

2. **Exactly at the limit passes**: The test `test_exactly_at_the_meal_limit_passes()` confirms that amount == limit is approved, so the check is `amount <= limit`.

3. **Date age is inclusive**: 30 days old passes, 31 fails. This means I calculate `(today - expense_date).days` and check if it's <= 30.

4. **Return format**: The function returns a dict with three keys: `"decision"` (string), `"decided_by"` (string), and `"checks"` (list of dicts). The tests confirm this structure.

5. **Approval requires all three rules to pass**: Only when FIN-001, FIN-003, and FIN-008 all pass does the function return `("approved", "AUTO-001")`.
