# Windows validation · 1.6.1.4

Use this release check for a Windows workstation or a disposable native Windows runner. It runs on demand. It never invokes a live model, opens an existing game, touches the live Nakama server or starts the live token benchmark. The PowerShell checks use script wrappers and a disposable HTTP/WebSocket fixture on loopback.

## Prepare

Use native Windows Python 3.12+ with assertions enabled, Git and PowerShell Core 7.2 or newer. Start in a clean, trusted clone of the studio repo with the 1.6.1.1 commit `812306f2` available locally. The upgrade rehearsal reads that commit from local history. A shallow copy may need to fetch it separately. Keep the checkout path short and close unrelated Git operations. The test suite creates temporary sibling directories. Grant ordinary user write access to the parent directory. No elevated shell, global tool update or security policy change is required.

From the repository root run the following in PowerShell.

~~~powershell
Set-Location bh-agentic-os/bh-codex-harness
python -B readiness.py --json
~~~

The [readiness command](../readiness.py) checks the Python interpreter, Git, PowerShell, hard links, symlinks, junctions, Playwright, Pillow and Chromium presence. It launches no browser, installs nothing and makes no network request. Exit 0 indicates available prerequisites. Exit 2 identifies gaps. An installed browser can still be unable to start. A missing browser dependency can be addressed by the optional temporary environment below.

## Run the full validation

~~~powershell
python -B validate_windows.py --with-browser
~~~

This option authorizes downloads for a temporary Python environment with Playwright 1.62.0, Pillow 13.0.0 Playwright Chromium and checksum-verified axe-core 4.14.1 from the npm registry. Only the isolated environment receives packages. Setup needs access to the package index and Chromium download service. The browser then drives the offline Three.js fixture. The temporary environment is removed on completion. The supplied Three.js asset stays untouched. For a CRLF checkout, the pilot converts line endings in memory and requires the original pinned SHA-256 before it writes any executable copy. The original Three.js pilot, the [flight pilot](../examples/flight/README.md) and the [combat pilot](../examples/combat/README.md) use this temporary environment. The [compiler and timing checks](../examples/parity/README.md) and [fleet exercise](../examples/fleet/README.md) run separately.

For a fully provisioned offline workstation, use the Python interpreter that owns the pinned packages and pass the full path to its reviewed browser executable.

~~~powershell
python -B validate_windows.py --browser 'D:\ApprovedTools\Chromium\chrome.exe' --axe 'D:\ApprovedTools\axe-core\axe.min.js'
~~~

Omitting both browser options runs all independent non-browser checks and records the missing browser stage as blocked. Use `--out` for a **new** private folder outside the repository. By default, each run creates a unique folder under `Documents/Codex` in the user's home directory. Keep it private. The shell reports its location and the number of verified evidence files. The tool leaves the release and active game configurations unchanged.

## Interpret the report

| Phase | Required proof |
| --- | --- |
| Release and source | Installer file hashes, stable record format, version and clean harness tree. Verify the commit in the report against the intended revision. The local tool never updates Git or checks remote freshness. |
| Host | The installed PowerShell must execute without profiles. Native Windows and link capabilities must be available. Initial browser readiness is separate from the temporary browser environment. |
| Suite | All 113 [original test IDs](windows_baseline.json) plus 69 additions through 1.5.1, [engineering and replay cases](ENGINEERING-1.6.md) and [gameplay controls](GAMEPLAY-1.6.1.md). The report separates the original and added groups. All discovered names must match the [current inventory](release_tests.json). Missing, duplicate, failing, errored or skipped cases prevent a full pass. Inspect the PowerShell results, including installer repair and rollback. |
| [Windows controls](windows_controls.py) | Check live process handles during timeout and final Job Object handle closure. Verify no surviving descendants, the unrelated control's survival, stable handle counts after twenty cycles and junction rejection. These four results are outside the suite count. |
| UI | Verify [the full UI matrix](UI-1.6.1.1.md), six faults, checked PNGs and all twelve clean-state audits. Track incomplete findings for manual review. |
| Coordination | Check the [two-repository round trip](COORDINATION-1.6.1.2.md), registry, conflicting transfers and mismatched pins. |
| [Upgrade](upgrade_check.py) | Install the exact 1.6.1.1 distribution from local history. Customize protected paths, limits, catalog and a binary. Apply 1.6.1.4, validate the old K13 package, preview a second time and restore the original files byte for byte. |
| [Browser](../examples/playtest/README.md) | Complete a clean and a deliberately defective plan. The defective plan must fail the three seeded controls and block the dependent case. The clean candidate must reach REVIEW and reject both altered and missing evidence. The flight pilot must catch loss of thrust release, incorrect roll and frozen rendering. Combat must recheck 63 PNGs and distinguish all five faults, with clean controls before and after. |

Read `validation.md`, `summary.json`, `test-results.csv` and `evidence-manifest.json` in the result directory. The manifest inventories every other evidence file and is checked after writing. Hashes establish consistency within the retained run. Keep verbose logs, captures and environment details on the validation host. Share only the reviewed, redacted outcome.

A complete pass returns **GO** and exit 0. A missing requirement, failed assertion, infrastructure fault, unavailable old revision or skipped test results in **HOLD**. The tool stops early on a failed release check or unsupported host. Inspect the phase, correct the environment in scope and rerun in a fresh folder. If symlink creation is denied with WinError 1314, validate that case on an approved symlink-capable host. Hard links and junctions remain independently testable. Do not weaken Windows protections to obtain a green result.

A hosted Windows pass applies to that tested image and source. It does not certify a particular workstation installation or live game services. See the [release evidence](../review/VERIFICATION.md) for the recorded scope.

See the [separate Nakama test plan](NAKAMA-1.5.1.md) for opt-in service checks. Windows regression testing exercises only local fixtures. No server key is required.
