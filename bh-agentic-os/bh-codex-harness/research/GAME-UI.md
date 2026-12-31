# UI-0 · Game interface research and adoption

Reviewed December 31, 2026 for the 1.6.1.1 interface pilot. The original Three.js training range measured a gauge. In a separate experiment, a new text label stuck at 100% while hull fell to 90 passed all 36 original checks. A separate HTML observation detected the mismatch at impact, reattachment and idle. The new [UI exercise](../examples/ui/README.md) turns this gap into a repeatable regression.

## Reference decisions

| Source | Useful idea | BH decision and limit |
| --- | --- | --- |
| [Game UI/UX](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/game-ui-ux) | Connect screen transitions, layout priorities and focus. | Require a screen brief with a return path and a size matrix. Keep the host toolkit in the adapter. |
| [Three.js Game UI Designer](https://www.skills.sh/majidmanzarpour/threejs-game-skills/threejs-game-ui-designer) | Group status around the player's task and protect the sightline. | Review spatial cues and HTML controls separately. Keep title art, visual assets and asset tools in the game. |
| [Input Systems](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/input-systems) | Route logical actions by context and device. | Cover ownership changes and rebinding. Report simulated controller commands separately from hardware. |
| [Accessibility](https://www.skills.sh/addyosmani/web-quality-skills/accessibility) | Combine automation with keyboard checks and human assessment. | Use native control semantics, explicit assertions and local scans. Preserve manual review of unresolved issues. |
| [Playwright Python](https://playwright.dev/python/docs/locators) | Target accessible roles and names. | Reuse the existing Python environment and fixed viewport. Test actual displayed text independently from the name. Keep arbitrary code out of scenario data. |
| [axe-core](https://github.com/dequelabs/axe-core/blob/develop/doc/API.md) | Audit a rendered state and distinguish violations from incomplete analysis. | Pin 4.14.1 locally. Inspect the dialog after it opens. Keep the package out of production and the default game payload. |
| [Xbox text](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/101), [contrast](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/102), [navigation](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112) | Context affects readability and focus. | Test a bright sky as well as dark space, larger type, a clear return path and a visible focused control. Player feedback remains a separate decision. |

These are design references. The BH skills are original, have no runtime connection to the skill catalog and require no third-party agent installation. The [release plan](../evaluations/UI-1.6.1.1.md) separates semantic, rendered, input and human proof. Use the existing browser driver for pixel-level checks and the UI driver for semantic controls. A UI scan cannot establish that a rendered cockpit instrument is readable.

Keep reusable widget code in the consumer until two distinct uses justify promotion. The existing browser tools are enough for this pilot. Further image review requires a specific unanswered question and a budget.
