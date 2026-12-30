# Quickstart: run the OS manually first

**For a game project using the BH Codex Harness**, start with the [game Project instructions and knowledge files](bh-codex-harness/QUICKSTART.md#2-prepare-the-design-project) and [prompt 01](bh-codex-harness/PROMPTS.md#design-the-game). The steps below set up the separate Studio OS pilot.

## A. Keep setup reversible
- Use an ordinary new ChatGPT Project named BH OS Pilot; in Project settings select project-only memory if available and appropriate. Do not replace the live custom GPT or upload private records to the public repo.
- Paste [Project Instructions](hosts/CHATGPT-PROJECT-INSTRUCTIONS.md) into Project instructions. Upload only this folder's operating model, roles, playbooks, context guide and filled project context; add one relevant skill or template per task. Do not upload all design libraries. For an existing BH Systems Director pilot, follow its exact versioned setup; do not combine competing instruction controllers blindly.
- Create one chat named "Coordination — pilot". Create separate chats named by task ID, e.g. "LAB-01 Design", "LAB-01 Implementation", "LAB-01 Review"; do not assume chats move files, approvals or memory among themselves.
- Store authoritative decision and state files in the pilot's private working directory/repository. Update Project files or explicitly provide a current revision; a Project source may be stale.

## B. First interaction to paste
> Route LAB-01 using BH OS v0.1. Read the current Project Context and synthetic case. Produce a concise work packet with acceptance IDs, allowed paths, exclusions, independent evidence, and genuine approval gate. Do not implement yet. Choose the lightest sufficient route; identify which host or person will own each required step. Mark unknowns. End with the exact decision I need to make.

Before approving, check the actual immutable source baseline, allowed paths, commands, test roster and budget. Review; reply with explicit approval or correction. The coordinator records the actual decision and exact revision. No action without that approval.

## C. Execution
Open Codex in a disposable checkout rather than an existing game. If the target is Unity and has the installed approved harness, follow [host adapter](hosts/HOST-ADAPTERS.md), not a generic write loop. Otherwise prepare only the approved work packet, relevant source, and receipts; no real service or secrets. Check effective instructions and permission settings before writes. Do not claim the packet installs tools. Proceed with one owner and a testable candidate. Do not prompt the model to implement unreviewed scope.

## D. Review
Open a genuinely separate read-only reviewer session (or real host subagent with enforced isolation), supply approved packet and exact candidate, not the worker's assessment. Get its independent receipt; compare required checks and observed facts. If restrictions unavailable, review manually or label advisory. Return failures to a bounded repair; reverify the new candidate. Human alone accepts/merges.

## E. End the session
Write [checkpoint and decision](templates/CHECKPOINT-AND-DECISIONS.md) with links or content hashes, changed files, blockers, next action. Run the same exercise once without the OS to get a fair baseline. See [lab guide](mentorship/LAB-GUIDE.md) and [evaluation](mentorship/EVALUATION.md). Improve one thing at a time. Even a recommendation to defer a tool is valuable.
