# Execution Plan - Module 5

## Files to Change

### links.py
Fill in the four empty functions:

1. **`sign(payload, key)`** - Create HMAC-SHA256 signature
   - Import `hmac` and `hashlib` at the top of the file
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
   - Return `.hexdigest()` which gives 64 lowercase hex characters

2. **`make_token(claim_id, decision, expires_at, key)`** - Build signed token
   - Construct the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign(payload, key)` to get the signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`** - Validate token structure, signature, and expiry
   - Split the token by dots; if not exactly 4 parts, return `("invalid", "", "")`
   - Parse the parts: `claim_id, decision, expiry_str, provided_sig = parts`
   - Validate the structure:
     - Claim ID matches pattern `EXP-\d+` (using `re.match`)
     - Decision is `"approve"` or `"reject"`
     - Expiry string is 1-12 digits
     - Signature is exactly 64 hex characters
   - If any validation fails, return `("invalid", "", "")`
   - Rebuild the payload from the first three parts
   - Compute expected signature with `sign(payload, key)`
   - Compare with `hmac.compare_digest(expected_sig, provided_sig)`
   - If signatures don't match, return `("invalid", "", "")`
   - Convert expiry to int and check if `now >= expiry`
   - If expired, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Record first decision only
   - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Parameters: `(new_status, claim_id)`
   - Get the cursor's `rowcount`
   - Return `True` if `rowcount == 1` (first click), `False` if `rowcount == 0` (not first)
   - Don't call `commit()`

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Run the module's locked tests
2. **`uv run pytest`** - Ensure all earlier module tests still pass
3. **`uv run approvals.py list`** - Verify a waiting claim shows with links
4. **`uv run approvals.py decide "<link>"`** - Test the decide command twice
5. **`uv run check.py`** - Run all project checks

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding new features beyond the four functions
- Not creating extra test files (the locked tests are sufficient)
- Not touching the secret key file or logging its contents
- Not implementing web server routes (those exist in the given files)
