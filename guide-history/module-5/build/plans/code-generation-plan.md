# Code Generation Plan - Module 5

## Steps

### Step 1: Add imports to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` at the top
- [x] Add `import re` at the top (for pattern matching claim IDs)

### Step 2: Implement sign() function
- [x] Replace the `raise NotImplementedError` line
- [x] Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `.hexdigest()` to get 64 lowercase hex characters

### Step 3: Implement make_token() function
- [x] Replace the `raise NotImplementedError` line
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

### Step 4: Implement check_token() function
- [x] Replace the `raise NotImplementedError` line
- [x] Split token by dots and check for exactly 4 parts
- [x] If not 4 parts, return `("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `^EXP-\d+$` using `re.match()`
- [x] Validate decision is `"approve"` or `"reject"`
- [x] Validate expiry_str matches pattern `^\d{1,12}$`
- [x] Validate provided_sig matches pattern `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Rebuild payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry to int: `expiry = int(expiry_str)`
- [x] Check if expired: `if now >= expiry`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 5: Implement record_decision() function
- [x] Replace the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE with cursor: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return `rowcount == 1` (True if first click, False otherwise)

### Step 6: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] If any fail, debug and fix

### Step 7: Run all tests
- [x] Run `uv run pytest -v`
- [x] Verify all tests from earlier modules still pass

### Step 8: Test with approvals.py commands
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

### Step 9: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass

### Step 10: Document test results
- [x] Write test report with quoted output from each test run
