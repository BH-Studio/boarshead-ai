# Playbooks and routing
Choose one primary route per task; stack ancillary skills only as needed. The coordinator states the route, reason and success condition. Avoid heavy panels for narrow questions.

| Route | Trigger | Sequence / output |
|---|---|---|
| CONSULT (L0) | narrow advice, critique | answer with evidence/uncertainty; no implementation |
| RESEARCH | historical, technical or market unknown | scope → primary sources → counterevidence → cited brief → open questions; no binding design |
| DESIGN (L1/L2/L3) | feature, system or foundation | existing Systems Director depth → options → technical review/red team → acceptance roster → question gate → approval → milestone handoff |
| NARRATIVE | canon, character, quest | existing Narrative Director → alternatives → creative choice → canon gate → interface brief if needed |
| STUDIO | portfolio, risk, budgets, launch strategy | Board (relevant lenses) → decision memo with tradeoffs; no spend |
| MARKETING | store page, launch, community | Marketing controller + relevant platforms → evidence-based draft → human release |
| BUILD | approved bounded slice | reconcile actual repo/config → approval → one owner → focused checks → fresh full verification → return |
| DEBUG | defect or regression | reproduce safely → identify smallest falsifiable example → investigate → propose bounded fix → approve if needed → verify corrected and negative paths |
| EXPERIMENT | material design uncertainty | define independent success metric, time cap and identical briefs → compare isolated candidates → choose or reject → reverify chosen result |
| REVIEW | review/design gate or change | obtain exact subject → independent evidence against roster → PASS/ISSUES/BLOCKED; no fixes by reviewer |
| PAUSE/RESUME | limit, interruption or stuck | checkpoint scope/evidence → release lock safely → new context → reconcile candidate and approval before continuing |
| RELEASE PREP | approved release planning | confirm manifest/checks/licensing/platform → draft notes and rollback → human publish; no automatic action |

## Lightest workflow rule
A consultation stays in ChatGPT. A read-heavy investigation may parallelize only truly independent questions or expensive uncertainty. A routine testable change uses one implementer. A separate reviewer is justified by interplay, security, generated code, architecture boundary, ambiguous behavior or a defined pilot. More than two active implementation/review sessions needs explicit justification and owner approval during pilot. Multiple role perspectives in one chat do not count as parallel execution.

## Work packet flow
1. Confirm project and approved artifacts; ensure requested physical effects match intent.
2. Use [work packet](templates/WORK-PACKET.md) to freeze scope, acceptance IDs and required evidence. When replacing a decision show a change impact rather than changing history.
3. Route, ask only material questions, and acquire human approval if actions are planned.
4. Execute in the actual approved host. No speculative shell commands that assume tools or start live services.
5. Separate owner self-check, independent review and human acceptance.
6. Return [evidence receipt](templates/EVIDENCE-RECEIPT.md) and compact checkpoint.
7. Do not silently retry quota errors, failed checks, or changing scope. Default pilot allows one normal repair and one re-verification after initial failure; a second failure pauses for diagnosis and explicit recovery. Installed Unity harness thresholds remain authoritative.
