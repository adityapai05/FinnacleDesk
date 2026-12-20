# Test Report - Module 5

## Implementation Summary

Implemented four functions in `links.py`:

1. **`sign()`** - Creates HMAC-SHA256 signatures using `hmac.new()` and returns the hex digest
2. **`make_token()`** - Builds tokens in the format `claim_id.decision.expires_at.signature`
3. **`check_token()`** - Validates token structure, signature (using `hmac.compare_digest()`), and expiry
4. **`record_decision()`** - Updates claim status with a guarded UPDATE that ensures only the first click records

## Test Results

### Module 5 Tests
```
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/demo-d/Workspaces/FinnacleDesk
configfile: pyproject.toml
plugins: langsmith-0.15.1, anyio-4.16.0
collecting ... collected 9 items                                                              
tests/test_module5.py .........                                          [100%]
============================== 9 passed in 0.02s ===============================
```

**Result:** All 9 Module 5 tests passed.

### All Tests
```
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/demo-d/Workspaces/FinnacleDesk
configfile: pyproject.toml
testpaths: tests
plugins: langsmith-0.15.1, anyio-4.16.0
collecting ... collecting 0 items                                                             collected 59 items                                                             
tests/test_given_approvals.py .......                                    [ 11%]
tests/test_given_handler.py ....                                         [ 18%]
tests/test_given_receipts.py .........                                   [ 33%]
tests/test_module3a.py .......                                           [ 45%]
tests/test_module3b.py ............                                      [ 66%]
tests/test_module4.py ...........                                        [ 84%]
tests/test_module5.py .........                                          [100%]
============================= 59 passed in 23.86s ==============================
```

**Result:** All 59 tests passed, including earlier modules.

### Approval List
```
1 claim(s) waiting for the manager:
EXP-0034  Ishaan Malhotra (E015)
  CAFE AROMA, 2026-12-02, ₹1,840, meal
  Failed: FIN-001 Meal limit for grade (₹1,840.00 against limit ₹1,500.00 for grade 1)
  Approve: http://127.0.0.1:8000/approve?t=EXP-0034.approve.1797916522.a019d386ac847f9af742b2b3381708ed8d5b841395d32972f3541d0e43bfad75
  Reject:  http://127.0.0.1:8000/approve?t=EXP-0034.reject.1797916522.3b5787bb16aae1ae07ac52ed54a81ce9205d0236506827e3ce0a960c4a290a7c
```

**Result:** A waiting claim is shown with Approve and Reject links.

### First Decision
```
Decision recorded: approved
```

**Result:** First click records the decision as approved.

### Second Decision (Same Link)
```
Decision already recorded: approved. Nothing was changed.
```

**Result:** Second click changes nothing, confirming "first click wins" behavior.

### Project Checks
```
============================================================
Results: 9/9 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** All project checks passed.

## Key Security Features Verified

1. **HMAC-SHA256 signatures** prevent link forgery (any character change breaks the signature)
2. **Timing-safe comparison** with `hmac.compare_digest()` prevents timing attacks
3. **First click wins** via guarded UPDATE ensures only one decision is recorded
4. **Secret key protection** - the key never leaves `links.py` and is not logged or printed
