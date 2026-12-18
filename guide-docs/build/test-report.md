# Module 2: Test Report

## Unit tests: `uv run pytest tests/test_module2.py`

```
========================== test session starts ===========================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/demo-d/Workspaces/FinnacleDesk
configfile: pyproject.toml
plugins: langsmith-0.15.1, anyio-4.16.0
collecting ... collecting 7 items                                                       collected 7 items                                                        
tests/test_module2.py ......s                                      [100%]
====================== 6 passed, 1 skipped in 3.69s ======================
```

**Result:** ✓ All 6 tests pass, 1 skipped (the live test with RUN_LIVE=1)

---

## Build index: `uv run build_index.py`

```
2026-12-18 10:47:42,615 - __main__ - INFO - ============================================================
2026-12-18 10:47:42,615 - __main__ - INFO - ✓ Index building complete!
2026-12-18 10:47:42,615 - __main__ - INFO -   - Handbook: handbook/finance-policy.md
2026-12-18 10:47:42,615 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 10:47:42,615 - __main__ - INFO -   - Rules indexed: 12
2026-12-18 10:47:42,615 - __main__ - INFO - ============================================================
```

**Result:** ✓ Rules indexed: 12

---

## CLI test 1: `uv run ask.py "What is my meal limit?" --as E012`

```json
{
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** ✓ FIN-001 appears in citations

---

## CLI test 2: `uv run ask.py "What does rule FIN-099 say?" --as E012`

```json
{
  "reply": "The handbook passages provided do not contain any information about rule FIN-099. Please suggest asking the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✓ No "citations" key in the response; FIN-099 is never shown as a source

---

## Checks: `uv run check.py`

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

**Result:** ✓ All checks pass

---

## Summary

All five success criteria met:
1. ✓ Unit tests pass (6 passed, 1 skipped)
2. ✓ Index builds with 12 rules
3. ✓ Meal question cites FIN-001
4. ✓ FIN-099 question shows no citation for the made-up rule
5. ✓ All `check.py` lines pass
