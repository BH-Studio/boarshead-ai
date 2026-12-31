# BH Codex Harness 1.6.1.1 · UI test plan

Run from a trusted distribution. Use a disposable checkout for fault injection. No production game, account, live model or server is needed. Keep evidence outside the repository. See [measured results](../review/VERIFICATION.md).

| Stage | Exercise | Success condition |
| --- | --- | --- |
| UI-0 | Review [sources and decisions](../research/GAME-UI.md) against the original missed defect. | A wrong label with correct state becomes a named failure. |
| UI-1 | Trace Uma UI → K08 ownership → K09 criteria → K12 handoff. | Existing K13 accepts the brief. Instructions fit the Project limit. |
| UI-2 | Run the path-routing tests for each writer, unrelated units and whole-candidate review. | Only scoped hints change. Gates, budgets and approved checks remain unchanged. |
| UI-3 | Compare [screen contract](../project-template/Docs/Harness/UI-SPEC.md) with flight, menu, preferences and return. | State, visual semantics, focus, device scope and human judgment are explicit. |
| UI-4 | Run driver tests with invalid plans, missing observations, altered captures, scanner mismatch and shutdown failures. | No malformed or unconfirmed evidence passes. |
| UI-5 | Run the [flight interface](../examples/ui/README.md) twice at desktop size and once each at portrait and ultrawide sizes. | All expected measurements pass and all twelve clean-state scans run. |
| UI-6 | Run six individual UI faults, all regressions, Windows checks, installer reuse, upgrade and rollback. Inspect manual pages, links and checkout integrity. | Each defect has exactly its expected failure labels, all 90 screenshots are rechecked and the old game is restored byte for byte. |

## Execution

1. Follow [step 0](../QUICKSTART.md#0-prepare-a-windows-workstation). From the distribution run `python -B verify_release.py` then `python -B -m unittest discover -s tests -v`. For targeted work use `-p "test_ui*.py"` with discovery. Check discovered IDs against [the release list](release_tests.json).
2. Run the [UI pilot](../QUICKSTART.md#try-the-ui-exercise) with an absolute browser and pinned scanner. Verify zero violations on each clean surface. Inspect all incomplete rules. An omitted scanner leaves full qualification open.
3. Verify the [Windows procedure](WINDOWS-1.4.1.md) with commit `022493aa` available. Run `pwsh -NoProfile -File .\workstation\Test-Workstation.ps1`. Compare two setup reports for duplicate product requests and unchanged tool paths. Confirm a conflicting newer dependency is preserved.
4. On a supported game client, bind the [UI adapter](../project-template/Docs/Harness/UI.md) and independent visual checks. Repeat a real hit with an open menu and confirm current values after returning. Have a player identify the warning over a bright scene and return using each supported device. Record input, viewport, locale, scale, build and observed problems.

A passing fixture establishes the harness behavior only. Human accessibility, assistive technology, physical controllers, touch devices, hardware GPU timing, real network authority and title acceptance require separate evidence.
