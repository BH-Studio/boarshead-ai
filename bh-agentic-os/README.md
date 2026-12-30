# BH Agentic Studio OS · v0.1.0
**Status:** mentorship pilot / proposed operating standard · 2026-12-23

A portable operating method for a small game studio, not a new application or always-running bot. It separates creative direction and planning from implementation, verifies work independently when useful, and carries durable context between chats. It deliberately complements the existing BH Unity Harness instead of replacing it.

**Building a game with the BH Codex Harness?** Follow the [game quick start](bh-codex-harness/QUICKSTART.md) and [prompt library](bh-codex-harness/PROMPTS.md). The setup below is a separate exercise for the manual Studio OS pilot. Use one set of Project instructions per workflow.

## Start here (first 30 minutes)
1. Read [operating model](OPERATING-MODEL.md) and [quickstart](QUICKSTART.md).
2. Create a disposable ChatGPT Project for a synthetic task; paste [Project Instructions](hosts/CHATGPT-PROJECT-INSTRUCTIONS.md). Keep any active studio or game project unchanged.
3. Copy [project context](templates/PROJECT-CONTEXT.md) and [work packet](templates/WORK-PACKET.md) into that pilot; fill only the facts you know.
4. Use a new chat per outcome. Ask the coordinator to route one bounded task and return a proposal; approve only after inspecting the plan.
5. Use Codex in a disposable checkout for implementation after approval. Start with [the mentorship lab](mentorship/LAB-GUIDE.md), then compare a separate read-only reviewer with the same session reviewing itself. No auto-merge or release.

## Reading map
| File | Use |
|---|---|
| [Operating model](OPERATING-MODEL.md) | authority, lifecycle, boundaries, source of truth |
| [Routing and playbooks](PLAYBOOKS.md) | select the smallest workflow; pause and resume |
| [Context management](CONTEXT-MANAGEMENT.md) | Projects, chat turnover, handoff and memory |
| [Roles](ROLES.md) | persona vs real worker; review responsibilities |
| [Host adapter guide](hosts/HOST-ADAPTERS.md) | ChatGPT, Codex, optional OpenCode; Unity and C++/web |
| [Project Instructions](hosts/CHATGPT-PROJECT-INSTRUCTIONS.md) | paste-ready coordinator prompt |
| [Codex overlay](hosts/CODEX-OVERLAY.md) | opt-in repo-local instruction supplement; do not replace AGENTS.md |
| [Skills](skills/README.md) | load-on-demand portable skill sources |
| [Templates](templates/README.md) | context, task packet, evidence receipt, checkpoint, decision |
| [Research and adoption rationale](RESEARCH.md) | upstream references, adoption and deferrals |
| [Lab guide](mentorship/LAB-GUIDE.md) | week-by-week experiments and acceptance tests |
| [Evaluation worksheet](mentorship/EVALUATION.md) | measurements and comparison rules |
| [Synthetic case](mentorship/SYNTHETIC-CASE.md) | reproducible no-game-data exercise |
| [Roadmap](ROADMAP.md) | priorities and decision gates |

## Core proposition
One coordinator, one owner per change, versioned approved context, an independent verifier when warranted, and human acceptance. Use the existing plan entitlement first. Do not pay for or install another host just to imitate the appearance of a multi-agent team.

## Non-goals
No new always-on service, API orchestration, plugin installation, paid model calls, changes to existing game code or harness, automatic merges, publishing, production hosting, or reopened paused projects. This folder holds instructions, examples and research only. It is an initial draft for hands-on validation, not evidence of live-host compatibility.

The public repository is for reusable methods. Keep internal project context, decision references, logs, source assets, credentials, private mentorship materials, and production data out of it. The studio owns all adoption decisions. See the root license and credited external references in [RESEARCH.md](RESEARCH.md).
