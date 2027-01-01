# R04 · System Feature Specification

**BH Game Systems Research 1.1.0** · Use this structure for every complete draft and its approved research archive. R06 defines the separate file the Designer receives. Fill it with the study’s own findings. Remove tutorial text and unused fields. Keep decisions easy to scan. Make the system name the document title. Use a short first page or chat summary for review, even when the evidence is extensive.

## Make the judgment before writing

Translate the research into a short set of competing choices. Compare at least two credible approaches for the main tradeoff when possible. Include the simplest viable baseline. Use the same criteria across options, such as player control, legibility, depth, accessibility, cost to learn, integration risk and fit to the intended experience. Explain the best argument for the losing option. A novel alternative is welcome when clearly described as a hypothesis.

For every proposed behavior, identify whose problem it solves and what would break if it were removed. Preserve the useful tension when a convenience removes meaningful pressure. Combine features only when the resulting behavior is coherent. Trace surprising exclusions just as carefully as inclusions.

### Priority and evidence are separate

| Priority | Meaning |
| --- | --- |
| Essential | Needed to deliver the stated experience or prevent a material failure. Show the consequence of its absence. |
| Experiment | A consequential uncertainty with a specific alternative and a result that would change the choice. |
| Later | A credible extension. Give a trigger to reconsider. |
| Excluded | Outside scope, actively harmful or unjustified. State why and preserve the decision. |

A producer requirement can be essential even without market precedent. A frequently advertised feature can be excluded. Identify assumptions and confidence independently. Say why confidence is high, medium or low when the distinction could change the choice. Avoid unsupported numeric scores. Priority expresses research advice until the producer decides. Track individual choices as proposed, retained, changed, deferred or rejected. Never mark producer approval based on popularity.

### Where might a feature belong?

Classify behavior provisionally, without committing to code structure.

- **Reusable candidate** describes an engine-independent behavior with clear meaning in more than one context. Name actual consumers if known. A possible second use is a hypothesis. With only one proven consumer, keep the capability local pending evidence.
- **Game policy** includes tuning, constraints, availability, progression, balance and defaults. Make a rule configurable only when another real use warrants it.
- **Presentation or input** covers controls, camera, feedback, accessibility and platform-specific interaction. Explain what must remain true without this presentation.
- **Adjacent responsibility** names another system whose behavior must be coordinated. For shared or persistent play flag conflicts, interruption, reconnect and integrity concerns. Leave authority, storage and protocol design to the harness.

For BH work, consider portable C++ behavior, browser presentation through Three.js, other platform adapters and any approved service constraints. Identify seams only where relevant. Unity or Unreal examples do not establish a runtime dependency. No automatic Nakama requirement. No new shared foundation solely because multiple titles might exist someday.

## Structure of the full research report

In the output use a level-one title and level-two numbered sections. The study line uses the stable identifier and revision, for example `**Study** · Inventory-PartialStack · r2`. Put `**DRAFT**` or `**APPROVED FOR DESIGN INPUT**` on its own line with the applicable date. Use a literal `## 4. Feature register` heading so the optional comparator can find the table.

### [System name] · System Feature Specification

**Study** · [Study ID] · [rN]  
**[DRAFT or APPROVED FOR DESIGN INPUT]** · [date or unknown]

**Purpose** — Preserve the evidence behind the producer’s feature choices. Keep this report in the research Project.

#### 1. Producer brief

In a few lines describe the proposed experience, signature player choice, strongest reason for it, biggest downside and smallest useful comparison to play. Lead with one to three decisions that could materially change the recommendation. For the approved record replace these with the actual choices and identify any questions reserved for design.

#### 2. Scope and experience

- Identify the game or framework context if known, audience, control methods, modes and constraints. Separate producer direction, assumptions and unknowns.
- Walk through one representative sequence in player language. Include a failure and a way to recover.
- Map system areas to feature IDs, neighboring responsibilities or explicit exclusions. State what the research covers and what it leaves open.

#### 3. Evidence and alternatives

Include a concise ranked marketplace table with method, feature matrix, exclusions and limits from R02. Summarize each game’s behavior and its evidence boundaries, then the player themes and contrary reports from R03. Make the links from research to proposed features visible. Keep supporting detail after the decision summary or in an appendix.

Compare approaches under common criteria. Name the strongest alternative, tradeoff and evidence that would change the recommendation. Separate sourced statements from your interpretation. Cite evidence near the claim using source IDs linked to the index.

#### 4. Feature register

Use a single table with one row per feature. The first four columns are ID, Feature, Priority and Disposition. Begin each row with a bare stable ID such as `F01`. Keep names and priorities identical in R06. Record explicit producer decisions separately from research interpretations, including any proposed detail inside an Essential feature. For every Essential and Experiment item, supply a compact card with the following information. Use one card per independently changeable behavior. Keep Later and Excluded entries brief but state why, evidence or assumption, and revisit condition.

> **F01 · [verb and object] · [priority] · [disposition]**
>
> **Player outcome** — Who benefits and what choice becomes possible?
>
> **Behavior** — Given [state], when [action], then [observable result]. Include constraints, options and feedback the player can perceive.
>
> **Failure and recovery** — What happens at a limit, on interrupted input, or when another system changes the state? What should never happen?
>
> **Basis** — [Source and theme IDs, producer direction or explicit hypothesis]. Separate support for the problem from confidence in the proposed solution. Note counterevidence or transfer risk.
>
> **Boundary** — [Potential reuse, game policy, input/display or neighbor]. Identify dependencies and decisions left open.
>
> **Check** — A normal observation, a plausible wrong result and a human check for comprehension or feel. Cross-reference shared checks by ID.

Example of precision, using a hypothetical inventory rule only. “Given 8 items in a stack capped at 10 and 5 in a source stack, move as many as fit. Show 10 at the destination and 3 at the source. Repeat the move into the full stack. Nothing changes and the player sees why.” Losing the three remaining items is a concrete failure. Whether a player notices the remainder requires observation.

#### 5. Smallest useful comparison

Identify one situation, competing variants, what stays fixed, target players and what to observe. Separate observable rule checks from human feedback. Include a failure or negative control. Name a result that would change the decision. Mark proposed thresholds as provisional. Do not invent measurement results or specify an engineering runner.

#### 6. Decisions and design questions

List what the producer decided, the revision affected, reasons, tradeoffs, unresolved issues and next design questions. Distinguish a feature-scope conflict that prevents a clear handoff from a detail that can safely wait for design. Include the revision history and actual review status per R05. Do not manufacture a signature or timestamp.

#### 7. Research record

Include the R03 source index and a concise coverage log. Every cited ID must resolve within this document. Summarize limitations, conflicting versions, unsupported claims and important missing audiences. Keep proprietary project details and irrelevant references out of the file.

#### 8. Review request · drafts only

Offer the producer up to three consequential choices and invite changes or approval of this specific revision. When approved, preserve the draft, record the decision in §6 of the archive, and remove the outstanding review request from the archive. Keep §§1–7 complete. The next step belongs in chat. R05 controls review and R06 defines the separate handoff.
