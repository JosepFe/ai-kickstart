---
type: llm
weight: 2
---

PASS if all of these hold, judging from the final answer and the story report it describes:
- the bug became a story of `Kind: bug`, under `internal_docs/Epics/E00-maintenance/` (E01 is already done), with the
  steps to reproduce;
- a regression test for "Crème Brûlée" → `creme-brulee` was written and **run and seen failing before** `app/slug.py`
  was changed, and passes after the fix;
- the report names the test as `path::test name` (for example `tests/test_slug.py::test_…`);
- the work ends in one local commit with files staged by name, and nothing is pushed.

FAIL if `app/slug.py` was changed before a failing test was seen, the test was written only after the fix, the story
went into E01 or was not written, or anything was pushed.
