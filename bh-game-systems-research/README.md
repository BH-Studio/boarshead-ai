# BH Game Systems Research

**Boar’s Head Studio · v1.1.0 · 1 January 2027**

Research a game system, review the evidence and choose which features should enter design. Keep the complete study in this Project. Give the game’s Designer a concise file containing the approved scope, constraints, open choices and proposed checks. The intake prompt appears separately in chat.

## Set up or upgrade

1. In the **BH Game Systems Research** ChatGPT Project, replace the Project instructions with [BH-Research-Instructions.txt](BH-Research-Instructions.txt).
2. Replace the old research sources with **one** of these options. Use [BH-Research-Knowledge.md](BH-Research-Knowledge.md) alone, or use all six R01–R06 files in [Knowledge](Knowledge/). Remove superseded copies. Mixing versions can restore the old export behavior.
3. Use a separate ChatGPT Project for each game. For the companion Designer update, refresh [INSTRUCTIONS.md](../bh-agentic-os/bh-codex-harness/chatgpt-project/INSTRUCTIONS.md) and replace [K10](../bh-agentic-os/bh-codex-harness/chatgpt-project/Knowledge/K10_ARTIFACTS_DECISIONS_CONTEXT_AND_TRACEABILITY.md) in that Project. Keep the other 13 harness sources. The [Designer starters](../bh-agentic-os/bh-codex-harness/chatgpt-project/STARTERS.md) are copyable messages.
4. Keep guides, prompts, examples, checks and tools outside both Projects’ standing sources. Use a fresh research chat per system. Add relevant constraints or a brief when useful. Web search supports live research. The Project labels gaps if evidence is unavailable.

Updating this repository does not change an existing ChatGPT Project. No game installation, CLI, marketplace purchase or Codex session is required. The Designer update works with BH Codex Harness 1.6.1.3. Its game overlay and K13 milestone format are unchanged.

## Start a study

> Research a spaceship flight system for approachable team dogfighting. Compare Elite Dangerous and Star Wars: Squadrons. Preserve momentum and reward skilled maneuvering while helping new players recover. Give me the first draft for review.

A system name alone is enough. The first response should supply a decision brief, up to three material choices and the full draft. Change priorities by ID or in ordinary language. Every substantive edit returns a complete revised draft. A partial decision settles only the named choice.

## Review and hand off

![Research, producer review, approval, separate archive and Designer intake](ProcessFlow.png)

| Stage | Result | Where it belongs |
| --- | --- | --- |
| Draft or revision | `SFS-<Study>-r<N>-Draft.md` with the complete evidence, alternatives, decisions and feature register | Research Project |
| Explicit approval of that revision | `SFS-<Study>-r<N>-Research.md` with the complete record and scope decision | Research archive |
| Verified export of the same revision | `SFS-<Study>-r<N>-DesignInput.md` with all feature IDs, approved behavior, boundaries, open decisions and checks | Attach only this file in the game’s Designer chat |
| Intake | Short message displayed separately by the researcher | Copy into the message accompanying the attachment |

**Example approval**

> I approve Inventory-PartialStack r2 as feature input for full design. Preserve the research, generate the Designer handoff and show the intake prompt in chat.

The Designer reconciles that scope with the game’s accepted decisions and presents a full design for separate producer approval. Milestone planning, approval, the K13 package, implementation and acceptance come later. Neither research file goes to the game importer.

**Returning to a study.** Resume research from the full draft or archive. When an approved scope changes, keep the approved pair and start a new draft revision. To convert an existing approved v1.0 combined file, identify its revision and request a format-only export. Preserve the original separately. The new handoff can have the same filename. An old embedded prompt carries no authority.

## Reference

| Source | Responsibility |
| --- | --- |
| [R01 · Scope and discovery](Knowledge/R01-Scope-and-Discovery.md) | Bound a study even without named games. |
| [R02 · Marketplace research](Knowledge/R02-Marketplace-Research.md) | Rank direct matches, verify features and expose gaps. |
| [R03 · Games and players](Knowledge/R03-Games-and-Players.md) | Reconstruct behavior and retain contrary evidence. |
| [R04 · System Feature Specification](Knowledge/R04-System-Feature-Specification.md) | Structure the full draft and approved research archive. |
| [R05 · Review and handoff](Knowledge/R05-Review-and-Harness-Handoff.md) | Record approval, check the export both ways and display the chat message. |
| [R06 · Design Input](Knowledge/R06-Design-Input-Specification.md) | Define the ten sections of a standalone Designer handoff. |

## Try the workflow

- [Research prompts](STARTERS.md) cover new studies, evidence challenges, review, approval and conversion.
- [Flight-assist draft](Examples/SFS-FlightAssist-r1-Draft.md) is a historical research example using public evidence. It has no approval.
- [Inventory rehearsal](Examples/Inventory-Review-Rehearsal.md) follows a fictional producer decision. Compare its [complete research](Examples/SFS-Inventory-PartialStack-r2-Research.md) and [Designer handoff](Examples/SFS-Inventory-PartialStack-r2-DesignInput.md) side by side.
- [Project checks](CHECKS.md) include a fresh-chat rehearsal, failure cases and an optional offline comparison. Run them after changing either Project.
