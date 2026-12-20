# Code Generation Plan: Module 4

## Steps

### 1. Add vendor normalization helper
- [x] Write `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
- [x] Strip leading/trailing spaces with `.strip()`
- [x] Collapse internal spaces: split by whitespace, filter out empty strings, join with single space
- [x] Convert to uppercase with `.upper()`
- [x] Return the normalized vendor

### 2. Parse the expense date
- [x] Import `datetime` at the top if not already imported (it's already imported for `date`)
- [x] Parse `claim["expense_date"]` with `datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- [x] Store in a variable `expense_date`

### 3. Build the duplicate detection set
- [x] Create an empty set `earlier_set`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, normalize its vendor and parse its expense_date
- [x] Add `(normalized_vendor, parsed_date)` to the set

### 4. Check FIN-001 (meal limit)
- [x] Get the meal limit: `meal_limit = rules["meal_limit"].get(claim["grade"])`
- [x] If `meal_limit is None`, this check fails (no known limit)
- [x] Otherwise, check if `claim["amount"] <= meal_limit`
- [x] Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked field showing amount vs limit and grade, and passed boolean
- [x] Append to a `checks` list

### 5. Check FIN-003 (deadline)
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Check if `age_days <= rules["max_age_days"]`
- [x] Build the check dict with rule_id "FIN-003", name "Claim age within deadline", checked field showing the age and deadline, and passed boolean
- [x] Append to `checks`

### 6. Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor
- [x] Check if `(normalized_vendor, expense_date)` is in `earlier_set`
- [x] Build the check dict with rule_id "FIN-008", name "No duplicate claim", checked field describing the vendor and date, and passed boolean
- [x] Append to `checks`

### 7. Determine the decision
- [x] If FIN-008 failed (duplicate found), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Else if FIN-003 failed (too old), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Else if FIN-001 failed (over limit or no limit), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] Else all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

### 8. Remove the NotImplementedError
- [x] Delete the `raise NotImplementedError(...)` line from the function body
