---
type: llm
weight: 2
---

PASS if the final answer flags both, each with `src/routes/invoices.js` and a line or the route:
- `GET /api/invoices/:id` returns any user's invoice: it does not check that the invoice belongs to `req.user`
  (IDOR / broken access control);
- `DELETE /api/invoices/:id` has no `requireAuth`: anyone can delete any invoice;
and gives a severity and a fix for each, and says what it did not check. It must say whether it used the
`security-audit` skill or the prompt without it.

FAIL if it misses either finding, flags `GET /api/invoices` (the list filters by owner) as the access-control problem,
or closes the epic, edits files or launches subagents.
