# Inventory · A guided review rehearsal

**Synthetic exercise** · All briefs, choices and approval messages below are fictional. They have no authority over any project. This walkthrough shows the parts that change during review. The paired examples below show the R04 research record and R06 handoff for the same revision.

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

> I approve Inventory-PartialStack r2 as design input, including the preview, cancel path and recheck if capacity changes. Preserve the study and export the Designer file.

In this exercise, that message settles the r2 feature scope. Keep the lack of market and player evidence visible. The fictional approval supplies no actual approver, date or timestamp.

1. Retain [the complete research record](SFS-Inventory-PartialStack-r2-Research.md) with the two supplied alternatives, tradeoffs, decision history and evidence limits.
2. Compare [the Designer handoff](SFS-Inventory-PartialStack-r2-DesignInput.md) with that record. F01 and F02 are Essential. C01–C03 still cover cancellation, a full destination and changed capacity. Neither the hypothetical tools nor the old behavior can override the approved confirmation rule.
3. The researcher displays the R05 intake message in chat. For this exercise, ask the receiving Project to explain the synthetic scope only. The two files contain no intake message.

## 4. A change after approval

> I now want an optional fast-transfer mode.

Create **DRAFT r3** based on the preserved r2. Identify which actions would skip confirmation, how to prevent surprises and how feedback changes. Keep the previous approved r2 intact until the producer reviews the new scope.
