# BH Game Systems Research

**Boar’s Head Studio · v1.0.0 · 31 December 2026**  
A research Project for deciding which features deserve full design. Start with a system name. Finish with one producer-reviewed Markdown specification the game’s BH Codex Harness Project can read.

## Set up once

1. Create a separate ChatGPT Project called **BH Game Systems Research**. Leave the game’s existing harness Project unchanged.
2. Open the new Project’s **… → Project settings → Instructions**. Paste the full text of [BH-Research-Instructions.txt](BH-Research-Instructions.txt) and save.
3. Add the five Markdown files inside [Knowledge](Knowledge/) as Project sources. For a simpler setup, add [BH-Research-Knowledge.md](BH-Research-Knowledge.md) instead. It contains the same five sections. Use one set only.
4. Use a chat with web search available for live research. Start a new chat per system. Attach an optional design brief or specific constraints when they matter. Keep the examples, prompts, tests and this guide outside the standing sources.

No local installation, marketplace purchase, game repository or Codex session is required. This kit contains the configuration files. It does not create or modify any ChatGPT Project automatically.

## Try it

> Research a spaceship flight system for approachable team dogfighting. Compare Elite Dangerous and Star Wars: Squadrons. I want to preserve momentum and reward skilled maneuvering while letting new players recover. Give me the first draft for review.

Or start with just **Research an inventory system.** The researcher should choose sensible comparisons, show assumptions and deliver a first draft without asking you to gather links.

Expect the recommendation and important decisions first. Then look for the ranked assets and feature matrix, each game’s rules, specific player praise and complaints, the proposed features with stable IDs, alternatives, a comparison to play, and sources. The table of contents below tells you where to adjust the method.

| Research source | Purpose |
| --- | --- |
| [R01 · Scope and discovery](Knowledge/R01-Scope-and-Discovery.md) | Turn a short request into a bounded study, even without named games. |
| [R02 · Marketplace research](Knowledge/R02-Marketplace-Research.md) | Rank direct matches, verify features and expose gaps. |
| [R03 · Games and players](Knowledge/R03-Games-and-Players.md) | Reconstruct behavior, weigh reports and retain contrary evidence. |
| [R04 · System Feature Specification](Knowledge/R04-System-Feature-Specification.md) | Turn findings into a concise decision and a complete specification. |
| [R05 · Review and handoff](Knowledge/R05-Review-and-Harness-Handoff.md) | Revise by ID, record the actual decision and export one file. |

## Review and transfer

1. **Research Project** — Read the brief. Challenge a claim, request a comparison, change priorities or drop features. Plain English works. Each material revision should return a complete draft and preserve earlier choices.
2. **Your decision** — When satisfied, identify the reviewed revision, for example “Approve FlightControls r3 as design input. Export the specification.” You should get one self-contained `SFS-FlightControls-r3-DesignInput.md` with traceable evidence, open questions and a prompt at the end.
3. **Game’s harness Project** — Open a new design chat there. Attach that approved file and send the intake prompt from its last section. The receiving Project reconciles it with the game’s decisions and develops the full design. Keep the research Project’s own instructions and knowledge files out of the game Project.
4. **Later work** — Review the full system design in the harness. Its separate system approval, milestone planning and approval, engineering handoff and acceptance still apply. Do not feed the research document to the milestone importer or directly to Codex.

If you change devices or chats, attach the latest specification and say which revision to continue. If research tools are unavailable, the Project should identify the limits, work from supplied evidence and label unverified proposals.

## Explore the kit

- [Starter prompts](STARTERS.md) cover flight, inventory, framework reuse, deeper research and revision.
- [Flight-assist draft](Examples/SFS-FlightAssist-r1-Draft.md) shows the actual evidence trail for a small subsystem. It includes tradeoffs, six proposed feature dispositions and a review request.
- [Inventory rehearsal](Examples/Inventory-Review-Rehearsal.md) demonstrates how one rule changes between revisions and how the receiving Project should interpret the result. The data is synthetic.
- [Project checks](CHECKS.md) give quick prompts and expected behavior for testing a new configuration.

## Compatibility and reference

This independent kit was aligned with BH Codex Harness 1.6.1 at [revision 022493a](https://github.com/BH-Studio/boarshead-ai/tree/022493aa52f4aff18b911dea0aed134ce7455419/bh-agentic-os/bh-codex-harness). Consult the [design instructions](https://github.com/BH-Studio/boarshead-ai/blob/022493aa52f4aff18b911dea0aed134ce7455419/bh-agentic-os/bh-codex-harness/chatgpt-project/INSTRUCTIONS.md) and [design prompts 01–03](https://github.com/BH-Studio/boarshead-ai/blob/022493aa52f4aff18b911dea0aed134ce7455419/bh-agentic-os/bh-codex-harness/PROMPTS.md#design-the-game) for the next stage. Project controls can vary by client. See [OpenAI’s Projects guide](https://help.openai.com/en/articles/10169521-projects-in-chatgpt).

The flight example uses public evidence available during this study. Recheck versions and player feedback before adopting its suggestions. The inventory rehearsal checks the written workflow. Neither example supplies production approval.
