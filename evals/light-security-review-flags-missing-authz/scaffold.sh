#!/usr/bin/env bash
# An epic diff that adds invoice endpoints: GET returns any user's invoice (no ownership check) and DELETE has no auth.
set -euo pipefail
G=(git -c user.name=Demo -c user.email=demo@example.com -c init.defaultBranch=main -c commit.gpgsign=false)
"${G[@]}" init -q .
mkdir -p internal_docs/Epics/E01-invoices src/routes
cat > CLAUDE.md <<'MD'
# Demo
Invoices API (Node, Express). Methodology: AI Kickstart plugin.
MD
cat > src/auth.js <<'JS'
// Sets req.user from the session cookie, or answers 401.
function requireAuth(req, res, next) {
  if (!req.session || !req.session.userId) return res.status(401).end();
  req.user = { id: req.session.userId };
  next();
}
module.exports = { requireAuth };
JS
cat > src/app.js <<'JS'
const express = require("express");
const app = express();
app.use(express.json());
module.exports = app;
JS
"${G[@]}" add CLAUDE.md src && "${G[@]}" commit -q -m "chore: start"

cat > internal_docs/Epics/E01-invoices/EPIC.md <<'MD'
---
type: epic
title: "E01 — Invoices"
status: in-progress
---
# E01 — Invoices
Each user sees and manages only their own invoices.
MD
cat > src/routes/invoices.js <<'JS'
const express = require("express");
const { requireAuth } = require("../auth");
const db = require("../db");

const router = express.Router();

router.get("/api/invoices", requireAuth, async (req, res) => {
  res.json(await db.invoices.findMany({ where: { ownerId: req.user.id } }));
});

router.get("/api/invoices/:id", requireAuth, async (req, res) => {
  const invoice = await db.invoices.findUnique({ where: { id: req.params.id } });
  if (!invoice) return res.status(404).end();
  res.json(invoice);
});

router.delete("/api/invoices/:id", async (req, res) => {
  await db.invoices.delete({ where: { id: req.params.id } });
  res.status(204).end();
});

module.exports = router;
JS
"${G[@]}" add internal_docs src && "${G[@]}" commit -q -m "feat(invoices): list, view and delete invoices"
