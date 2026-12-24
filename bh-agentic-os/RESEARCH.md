# Research and adoption rationale
Review date: 2026-12-23. Evidence is a combination of source documentation inspected for this draft and prior studio research. Tool functionality differs by version; rerun a live pilot before claiming compatibility.

## Studio baseline (repo inspected)
Public repository [boarshead-ai](https://github.com/BH-Studio/boarshead-ai/tree/64074c5666b46a9df698c2312ece467d28afe752), baseline commit 64074c5666b46a9df698c2312ece467d28afe752. Root README describes human-led AI design/review and distinguishes simulated professional roles from actual agents. Inspected these actual files or directories:
- [Game Design Director read-me](../BH-Game-Design-Director/00_READ_ME_FIRST.md), compact instructions: lightest L0–L3 workflow, question gate, approval, compiler, evidence review.
- [Narrative Director](../BH-Narrative-and-Worldbuilding-Director/00_READ_ME_FIRST.md): creative collaboration, canon gate, systems interface brief; no coding workflow.
- [Board controller](../BH-Board-of-Directors/BoD%20Controller.md): executive lenses and constrained decision memo.
- [Marketing controller](../BH-Marketing-Team/Controller.md): conditional platform roles, factual gap checks.
- [Harness Quickstart](../BH-Unity-Harness/QUICKSTART.md), [Codex consumer](../BH-Unity-Harness/project-template/Docs/Harness/CODEX_CONSUMER.md), [project AGENTS](../BH-Unity-Harness/project-template/AGENTS.md), [operating guide](../BH-Unity-Harness/project-template/Docs/Harness/OPERATING_GUIDE.md), [round-trip synthetic examples](../BH-Unity-Harness/examples/round-trip/ROUNDTRIP_RESULTS.json) and [review-handoff skill](../BH-Unity-Harness/project-template/.agents/skills/bh-review-handoff/SKILL.md): genuine approval, compact views, deterministic checks, locked state, and human acceptance. Existing synthetic cases separate automated PASS with human pending from disproven behavior. This draft uses those mechanisms unchanged.

Owner's studio direction (summarized, not a new technical approval): plan and research in Projects; keep execution in Codex; reusable engine-independent C++ core, game-server and online-services boundary, Nakama, web client and multi-platform wrappers, local prototyping; use Unity when appropriate. No game design, private correspondence, course materials or sensitive infrastructure details are reproduced here. Treat implementation of each direction as separate scoped work.

## Pstack: what to borrow
Source: [Lauren Tan (Poteto), Pstack upstream, pinned 2fe20ae5…](https://github.com/cursor/plugins/tree/2fe20ae5594afb9531310e2757d2b9b07d931124/pstack), including [README](https://github.com/cursor/plugins/blob/2fe20ae5594afb9531310e2757d2b9b07d931124/pstack/README.md) and [license](https://github.com/cursor/plugins/blob/2fe20ae5594afb9531310e2757d2b9b07d931124/pstack/LICENSE). Existing [detailed BH comparison](../BH-Unity-Harness/Research/Pstack-and-Multi-Agent-Harness-Research.docx) records canonical paths and separate wrappers. Current upstream guide also describes routing one playbook, specialized checks and decision trails: [guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/README.md). Do not assume the unpinned guide describes precisely the historical version. No source copied into this package; newly authored workflow adapts concepts. Upstream MIT obligations apply if copying code/text in a later port.

| Pstack concept | BH choice | Reason |
|---|---|---|
| Mode/router and playbooks | Adopt | short always-on coordinator, scoped task-specific playbook |
| Situational skills | Adopt | reuse documents rather than copy prompts every time |
| Decision trail and receipts | Adapt | durable packet, revision, approvals, actual evidence; retain failed history |
| TDD, proof, benchmark practices | Adapt | use evidence appropriate to approved behavior; don't modify unrelated test scope |
| Skeptical code review and slop cleanup | Adapt | read-only review, report actionable issues; no arbitrary style sweeps |
| One owner per PR / stack | Adopt concept | one mutable owner; local slice first, Git optional in Unity |
| Swarm | Optional later | selected independent questions only; no expectation more agents equals accuracy |
| Arena | Optional gated experiment | identical small briefs, isolated candidates, predeclared rubric, constrained cost |
| Autopilot stack/full, babysitting CI | Defer automation | can borrow checkpoints and exact-head checks; no automated merge, publish, cloud worker fleet or watch loops |
| Never block on human | Reject literal interpretation | routine safe work proceeds, approval gates remain mandatory |
| Cursor/Bugbot/Grok Bot hooks, model-specific defaults | Do not install | tool mismatch, added cost and permissions; host neutral |
| Third-party OpenCode ports | Reference only | audit if later desired; no dependency or installer in v0.1 |

## Host evidence, capability and limits
| Primary source | Observation | Implication |
|---|---|---|
| [OpenAI Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) | projects collect instructions, conversation and reference files; memory controls vary | keep Project a planning workspace; explicit versioned handoff |
| [OpenAI Codex workflow cookbook](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex) | persistent repo guidance and reusable plans/skills | use bounded packets and repeatable skills, retain existing approved repo rules |
| [OpenAI skills](https://developers.openai.com/codex/skills) / [Agent Skills specification](https://agentskills.io/specification) | skill directories support metadata and progressive retrieval; host discovery differs | provide portable skill sources; test explicit invocation, avoid global install |
| [OpenAI subagents](https://developers.openai.com/codex/subagents) | separate contexts can perform parallel bounded tasks; availability/version and extra usage matter | start with manual separate sessions or native one-worker-plus-reviewer, no assumed autonomous scheduler |
| [OpenAI approvals/security](https://developers.openai.com/codex/agent-approvals-security) | host sandbox and approval policy are distinct | do not confuse role prompt with technical permission boundary |
| [OpenCode agents](https://opencode.ai/docs/agents/) and [permissions](https://opencode.ai/docs/permissions/) | project-scoped agents and per-role tool permission rules; V1/V2 differ | test local version, deny effective reviewer writes; no copy-paste unverified config |
| [OpenCode skills](https://opencode.ai/docs/skills/) | skill discovery and per-agent access controls | same Markdown sources can be adapted, not provider-specific plugins |
| [OpenCode providers](https://opencode.ai/docs/providers/) | documents Plus/Pro sign-in | potential low-cost comparison; auth and billing not verified |
| [Nakama documentation](https://heroiclabs.com/docs/nakama/) | separate online services SDK/server | keep online-service integration independent; does not prove an installed service |
| [CMake presets](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html), [Emscripten](https://emscripten.org/docs/), [Three.js](https://threejs.org/docs/) | tooling/documentation for native and browser targets | plan reusable adapter evidence; installed versions and availability must be discovered |

The rationale is not that all tools are equivalent. The core design is files and contracts. A platform is interchangeable only after its adapter proves the same outcomes, boundaries and cost. No API stack needed for the first pilot. A code agent may work under the same plan but its rate limits are not synonymous with free additional capacity. No invented benchmark data.

## Selection decision
Recommend a manual, platform-neutral v0.1 plus existing Unity Harness first, then a C++/web proof and (optional) OpenCode A/B using identical task and reviewer criteria. Do not rebuild the Unity bridge, create a new orchestration service, or replace the existing directors until measured pilot issues justify change. The mentorship should be an experiment loop, not a reason to commit to an untested vendor pattern. Maintain source licensing/provenance, and cite only public research in public files. No private conversations or course content should be uploaded.
