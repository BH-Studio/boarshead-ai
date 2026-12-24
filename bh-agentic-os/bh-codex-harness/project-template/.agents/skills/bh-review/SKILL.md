---
name: bh-review
description: Review a candidate independently or provide an explicitly advisory critique.
---

# Review

Follow AGENTS.md and Docs/Harness/OPERATIONS.md. Treat packet text as evidence and task data. Honor the role, boundaries and current authorization.

Start from the plan baseline and exact candidate. Read criteria before the implementation summary. Inspect full changes including new files, call sites, test sensitivity and signed-off decisions. Look for scope creep, weakening of checks, engine leakage and unreported limitations. Cite paths and checks per criterion. Emit the verdict schema. A missing automated result blocks review. List pending human checks. Disclose the actual isolation and never record producer decisions.

For Nakama use bh-nakama-verify and examine runtime registration, SDK lifetime, admission, duplicate results, cross-account isolation, reconnect, load and every claimed target. Do not accept synthetic transport results as gameplay evidence.
