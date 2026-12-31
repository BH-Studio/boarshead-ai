# Inventory · A guided review rehearsal

**Synthetic exercise** · All briefs, choices and approval messages below are fictional. They have no authority over any project. This walkthrough shows the parts that change during review. A real export includes the complete R04 specification.

## 1. A short offline study

> Research partial stack transfers using only the two hypothetical briefs below. No web search. A stack can hold 10 items. A player wants to move all 5 items into a stack that already holds 8. Tool A fills available space and leaves the excess. Tool B refuses the entire transfer if it will not fit.

The study is **Inventory-PartialStack**. A01 is the supplied Tool A description and A02 is the supplied Tool B description. Both have evidence mark S. No real listings, games or players were examined. The potential frustration of an unexpected partial transfer is a hypothesis. Neither tool can be called a market leader.

### DRAFT r1

| ID | Proposed outcome | Reason and check |
| --- | --- | --- |
| F01 · Move what fits | Move two items now. Show 10 at the destination and 3 at the source. | A01 preserves progress. The pair must still contain 13 items. A02 avoids surprise but does no work. |
| F02 · Explain the result | Show how many moved and why the rest stayed. With a full destination, move none and leave the source unchanged. | A legible result could reduce repeated failed attempts. Ask the player to locate the other three items. |

**Producer choice** — Should a partial move happen immediately, need confirmation or be rejected? Keep the destination visible during the decision.

## 2. Partial approval plus an edit

> Keep F02. Require confirmation before F01 moves part of a stack. Only F02 is settled for now.

### DRAFT r2

F02 is retained. F01 gains a preview and a cancel path. Its check and the message timing change together. Automatic partial moves remain in the history as the superseded r1 option.

| Action | Source count | Destination count | What the player sees |
| --- | --- | --- | --- |
| Request the transfer | 5 | 8 | Preview says 2 can move and 3 will remain. No items have moved. |
| Cancel | 5 | 8 | Preview closes and the original selection remains available. |
| Request again and confirm | 3 | 10 | Result reports 2 moved, 3 remaining. |
| Try again while full | 3 | 10 | Nothing moves. The full destination is identified. |

**Counterexample** — In a separate trial, another player adds an item to the destination before confirmation. The previous preview is stale. Recheck capacity before moving anything. Show a revised choice for one item and wait for confirmation. The two stacks now total 14 because of the outside addition. A check expecting 13 regardless of that addition would be wrong.

**Open design question** — How should concurrent actions be coordinated? Keep it for the receiving Project. The research decision is about the visible behavior when the preview becomes stale.

**Review outcome** — This remains a draft. Accepting one feature and changing another does not approve the set.

## 3. Explicit research approval

> I approve Inventory-PartialStack r2 as design input, including the preview, cancel path and recheck if capacity changes. Export the specification.

In this exercise, that message permits the status **APPROVED FOR DESIGN INPUT** for r2. The expected filename is `SFS-Inventory-PartialStack-r2-DesignInput.md`. The actual producer, date and decision source must come from the real review. The example supplies none of them. Keep the lack of market and player evidence visible in any offline export.

### Example intake for the receiving game Project

> Use the attached Inventory-PartialStack r2 for full inventory transfer design. Preserve F01 and F02 and reconcile the preview and stale-capacity behavior with existing inventory rules. These examples used hypothetical briefs only. Challenge the assumptions and identify where player evidence is missing. Develop ownership, transitions, feedback, interrupted actions, recovery and checks, including a second player altering capacity if shared storage applies. Present the integrated design for my separate system approval. Stop before any milestone or coding work.

## 4. A change after approval

> I now want an optional fast-transfer mode.

Create **DRAFT r3** based on the preserved r2. Identify which actions would skip confirmation, how to prevent surprises and how feedback changes. Keep the previous approved r2 intact until the producer reviews the new scope.
