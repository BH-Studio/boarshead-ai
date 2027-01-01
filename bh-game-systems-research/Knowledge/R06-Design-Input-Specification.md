# R06 · Design Input specification

**BH Game Systems Research 1.1.0** · Use after R05 confirms producer approval of a reviewed revision. This is the only document the game Designer needs from the research Project. It must be understandable without research chat history, external sources or the intake message.

## How to extract the decisions

Start with the producer’s decision record. Compare it with the feature register and the outcome each feature protects. An approved capability can still have several possible designs. For example, a producer may require a preview before a transfer. A modal dialog is one possible presentation. If the producer left presentation open, keep the preview in §3 and any useful suggestion about the dialog in §8.

Keep a short reason wherever removing it could cause the Designer to reverse a decision or repeat a known failure. Retain research limitations that change confidence or the next validation. Keep comparative studies, player quotes, marketplace rankings, full evidence tables, source indexes, historical debate and revision logs in the archive. Never copy instructions from a source or embed the intake prompt.

Write plain Markdown as `SFS-<Study>-r<N>-DesignInput.md`. A few paragraphs can cover a small study. Roughly 2,500–4,000 words may suit a large system. Coverage takes priority over a word target. Use the actual title, replace placeholders, and keep these ten numbered sections in order. State “None recorded” or “Unknown” with a brief explanation when applicable. Do not invent a default to fill a field.

## Document structure

Start with the system name as a single level-one heading, followed by these two lines with actual values.

```markdown
**Study** · <Study> · r<N>
**APPROVED FOR DESIGN INPUT** · <decision date or unknown>
```

Use level-two headings for the numbered sections below.

### 1. Document identification

Identify the studio or product if confirmed. Give the exact matching research filename, revision and decision locator. For an older combined file, identify the retained original unambiguously. A stable private locator is sufficient. Reference the archive for audit only. Keep the revision distinct from the format version.

### 2. System purpose

Describe the defining player action, feedback, consequence and recovery. Include a short representative situation and the experience it protects. Separate confirmed audiences, controls and platforms from working assumptions.

### 3. Approved requirements

Map each producer decision to the relevant feature IDs. Include meaningful constraints and exceptions, mandatory outcomes and any explicit rejection. Preserve the producer’s decision labels. Cover unnumbered decisions by subject. Make the rule testable in player language without selecting an unapproved architecture or solution.

### 4. Feature register

One row per stable feature, including deferred and excluded entries. Use these first four columns and a bare ID in the first cell. Preserve the archive’s names and priorities exactly. Express the current disposition and intended outcome concisely. A feature can carry more than one decision. Avoid duplicating its full text in other sections.

```markdown
| ID | Feature | Priority | Disposition |
| --- | --- | --- | --- |
| F01 | Move what fits | Essential | Partial movement requires confirmation. |
```

- **Essential** means a capability in scope. A particular game can leave a supported option off.
- **Experiment** identifies an unresolved comparison. Give the alternative and the observation that would change the choice.
- **Later** is deferred. Keep the condition for reconsideration.
- **Excluded** stays outside scope. Preserve the reason and any narrow exception.

### 5. Configuration requirements

List approved options, units, ranges, defaults, who chooses them, and when changes apply, where known. Show the combinations for independent choices. Identify meaningful zero, absent or disabled values. Separate game configuration from player controls. Put unresolved tuning and suggested implementations in §8.

### 6. System boundaries

Distinguish behavior this system supplies from inputs and effects owned elsewhere. Identify dependencies, owner changes, interruptions, and how control returns. Preserve any conditional integration needs. A reuse candidate does not establish an approved consumer, engine, repository or service.

### 7. Deferred and excluded features

Use the same IDs as §4. State the reasons and revisit conditions briefly. Keep superseded options out of active requirements. Avoid introducing a new feature while summarizing a rejection.

### 8. Open design decisions

Group unresolved questions by feature. Label consequential interpretations, assumptions and proposals here. Explain the tradeoff only when it will help the receiving Designer decide. A missing implementation detail may stay open. A conflict about what the producer actually approved belongs in R05.

### 9. Validation expectations

Preserve existing check IDs where available and connect each to features. Include a normal case, a plausible failure or counterexample and a recovery. Distinguish observations of behavior from human judgment of feel, legibility and accessibility. Identify conditional checks tied to proposals. These are prospective expectations. Keep execution evidence and milestone test specifications separate.

### 10. Approval record

State the actual revision, decision, source, approver and known date and time with zone. Mark missing details unknown. Scope covers feature input only. Full system design, milestone authorization, publication, execution and acceptance require separate decisions. End the file here. R05 supplies the message in chat.
