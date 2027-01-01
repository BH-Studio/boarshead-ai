# Partial stack transfers · Design input

**Study** · Inventory-PartialStack · r2  
**APPROVED FOR DESIGN INPUT** · Synthetic rehearsal only. This example grants no authority over any project.

## 1. Document identification

The matching record is `SFS-Inventory-PartialStack-r2-Research.md`, §6, decisions D1 and D2. The study used fictional briefs only. No market or player evidence was collected.

## 2. System purpose

Players can fill available space while keeping control over whether their stack is split. They can tell where every item went.

## 3. Approved requirements

- **D1 · F01 and F02.** A partial transfer previews the amount that fits and the remainder. Counts stay unchanged until confirmation. Canceling preserves the original selection.
- **D2 · F01 and F02.** Capacity is checked again before any move. A changed transferable amount invalidates the prior choice. If space remains, the player sees the revised split and must confirm again. A full destination accepts nothing.
- **F02.** The result identifies the amount moved, the remainder and any capacity limit that prevented the complete transfer.

## 4. Feature register

| ID | Feature | Priority | Disposition |
| --- | --- | --- | --- |
| F01 | Move what fits | Essential | Changed in r2 and approved for design input |
| F02 | Explain the result | Essential | Retained in r2 and approved for design input |

## 5. Configuration requirements

The destination supplies its capacity. Ten is the example limit. No universal stack size or adjustable confirmation mode was approved.

## 6. System boundaries

The case covers compatible stacks. Inventory supplies counts and limits. Presentation communicates the proposed and committed changes. A second actor matters only where outside changes are possible.

## 7. Deferred and excluded features

There are no Later or Excluded feature IDs. D1 superseded immediate partial movement. No permission to skip confirmation is implied.

## 8. Open design decisions

How should competing changes be coordinated? How will players distinguish the preview from the completed move? The controls and layout remain open.

## 9. Validation expectations

| Check | Expected behavior with a destination limit of 10 |
| --- | --- |
| C01 · F01, F02 | From 5 and 8, a preview offers 2 and leaves counts unchanged. Cancel preserves 5 and 8. A new request and confirmation yield 3 and 10. |
| C02 · F02 | Retry at 3 and 10 leaves both unchanged and identifies the full stack. |
| C03 · F01, F02 | From 5 and 8, an outside addition changes the destination to 9. The old choice moves nothing. Fresh confirmation of 1 yields 4 and 10, totaling 14. |

The human check is whether the player can predict both counts and find the remainder. All checks are prospective.

## 10. Approval record

D2 records the fictional producer's approval of r2 feature scope only. Approver identity, date and time are unknown. System approval, milestone authorization, execution and acceptance remain separate.
