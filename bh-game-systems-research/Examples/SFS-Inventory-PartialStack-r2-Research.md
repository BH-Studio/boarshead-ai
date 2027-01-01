# Partial stack transfers · Research

**Study** · Inventory-PartialStack · r2  
**APPROVED FOR DESIGN INPUT** · Synthetic rehearsal only. This example grants no authority over any project.

## 1. Producer brief

When only two of five items fit, the player sees the split before deciding whether to move them. The fictional producer chose confirmation for partial moves and retained an explanation of the result. The extra action could slow routine inventory work. A comparison with immediate transfer would show whether the preview helps players predict where their items will end up.

## 2. Scope and experience

The supplied case concerns two compatible stacks. The player requests all five items from the source. The destination holds eight and can hold ten. The preview shows two can move and three will stay. Canceling leaves both stacks unchanged and keeps the selection available. Confirming a current preview fills the destination. A second attempt explains why nothing can move.

F01 covers the amount and permission to move it. F02 covers what the player learns. Inventory supplies counts and limits. The study assumes neither a particular input device nor a networked game. A second actor changing capacity is a test of the preview rule wherever such changes are possible.

## 3. Evidence and alternatives

The exercise limits evidence to two fictional briefs. Both describe how much moves. Neither describes feedback or a capacity change during an interaction. Their order below reflects fit to the goal of using available space.

| Rank | Supplied option | Items moved in the example | Player control and cost |
| --- | --- | --- | --- |
| 1 | A01 · Fill available space | 2 | Makes progress. An immediate split could surprise the player. |
| 2 | A02 · Refuse the whole request | 0 | Keeps the source together. The player has to find another destination to make progress. |

The r2 proposal adds confirmation to A01. A player who regularly sorts loot might prefer immediate transfer. A player reserving a complete stack for a trade might prefer A02. These use cases are hypotheses. No game, marketplace listing or player account was examined.

## 4. Feature register

| ID | Feature | Priority | Disposition |
| --- | --- | --- | --- |
| F01 | Move what fits | Essential | Changed in r2 and approved for design input |
| F02 | Explain the result | Essential | Retained in r2 and approved for design input |

### F01 · Move what fits

The player can use spare capacity without committing to an unexpected split. The partial preview changes no counts. Confirmation moves the displayed quantity only if the preview is still current. If less space is available, the player sees the new amount before committing again. A full destination accepts nothing.

A01 supplies the partial move. The fictional producer added confirmation in D1 and approved the stale preview rule in D2. Inventory supplies the current counts. The choice of confirmation control remains open. C01 and C03 would catch a premature move or acceptance of a stale amount. A player should be able to predict both final counts before confirming.

### F02 · Explain the result

The preview distinguishes a possible move from a completed move. After confirmation the result gives the amount moved and the remainder. At capacity the player sees which stack is full. Canceling preserves access to the original selection.

D1 retained this behavior. The hypothesis is that visible counts reduce repeated failed attempts. Presentation owns the wording and placement. C02 would catch a success message after a blocked move. A player should be able to locate the remainder unaided.

## 5. Smallest useful comparison

Two short trials would compare immediate transfer with r2 confirmation using identical counts, layout and item type. New and frequent inventory users would predict the result before acting, then locate any remainder and explain the next step. Repeated confusion despite confirmation or consistently disruptive extra input would justify reopening the choice with the producer.

| Check | Condition | Expected observation |
| --- | --- | --- |
| C01 | Request, cancel, request again and confirm | Counts stay at 5 and 8 until confirmation. Then 3 and 10 remain, for a total of 13. |
| C02 | Retry against the full stack | Counts stay at 3 and 10. The result identifies the full destination. |
| C03 | In a separate trial, another actor adds one item after preview | The old choice moves nothing. Counts are 5 and 9. A new preview offers one item. Fresh confirmation yields 4 and 10. The total is 14 because of the addition. |

These are planned observations. No trials were run.

## 6. Decisions and design questions

| Record | Revision | Fictional decision and consequence |
| --- | --- | --- |
| Initial proposal | r1 | F01 moved the available amount immediately. F02 explained the result. |
| D1 | r1 to r2 | The producer retained F02 and requested confirmation for F01. Immediate partial movement was superseded. The edited set remained a draft. |
| D2 | r2 | The producer approved both features for design input, including preview, cancellation and the capacity recheck. |

How should a changing destination be coordinated with confirmation? How should the interface distinguish proposed counts from committed counts? These remain open. The fictional approval covers feature scope only. There is no real approver, date or timestamp.

## 7. Research record

All locators refer to the supplied offline exercise `Inventory-Review-Rehearsal.md`. No external verification was attempted. Research date unknown.

| ID | Locator | Evidence and limits |
| --- | --- | --- |
| A01 | §1 · Tool A | S · Supplied fictional fill rule only |
| A02 | §1 · Tool B | S · Supplied fictional refusal rule only |
| D1 | §2 · Partial approval plus an edit | Synthetic producer direction for the revised draft |
| D2 | §3 · Explicit research approval | Synthetic approval of r2 for design input |

The strongest evidence is the arithmetic of the supplied example. Preferences, accessibility and the cost of repeated confirmations remain untested. No other consumer has been established.
