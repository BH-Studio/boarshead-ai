# Windows workstation setup · BH Codex Harness 1.6.1.4

Use the [workstation installer](../Install-BH-HarnessTools.ps1) in a trusted, full clone of [boarshead-ai](https://github.com/BH-Studio/boarshead-ai). Keep these helper files beside it. This prepares a Windows x64 development PC for automation, C++ and browser testing. Design in ChatGPT needs no local tools. The [game installer](../install.py) is a separate step.

## First run

Open an ordinary x64 PowerShell terminal outside the Codex sandbox as the user who will develop the game. From `bh-agentic-os\bh-codex-harness` choose one command.

~~~powershell
# Local review only
.\Install-BH-HarnessTools.ps1

# Review, provision missing prerequisites, recheck and run compiler tests
.\Install-BH-HarnessTools.ps1 -Install
~~~

Windows PowerShell 5.1 can launch a working PowerShell 7.2+ or bootstrap it with `-Install`. This runtime must be available before the full review can run. Windows App Installer supplies WinGet for missing system tools. If WinGet itself is unavailable, restore it through your normal Windows software management process. Review organizational policy and installer prompts. The script does not bypass execution policy, change link privileges, force a restart or perform bulk upgrades.

`-Install` accepts WinGet source and package agreements and can use Visual Studio Installer, npm, PyPI and Playwright downloads. Run as a normal user and approve expected UAC prompts. Reopen your terminal and editors after installations. The script adjusts PATH in its child process only. Product installers may update their own PATH entries. Use the full reported paths where a global command resolves to a different tool.

## What's covered

| Area | Review and missing-tool behavior |
| --- | --- |
| Core | Windows x64, PowerShell 7.2+, Git and x64 Python 3.12+ with assertions. Python 3.13 is the WinGet fallback only on a machine without a detected Python. There is no 3.13 ceiling. |
| Build | Check Visual Studio or Build Tools for x64 MSVC headers, libraries, linker, developer shell and a complete Windows SDK. Add missing components to one eligible instance. Use Build Tools on a clean machine. Close Visual Studio before making component changes. |
| Native and WebAssembly | Check Node.js with npm, CMake, Ninja, and LLVM with `clang++`, `lld-link`, `wasm-ld` and a wasm32 target. Report optional `clang-tidy`. Prefer working tools including Visual Studio bundles. Run the [diagnostic](../examples/engineering/README.md), [parity](../examples/parity/README.md) and [fleet](../examples/fleet/README.md) controls. |
| Codex | Reuse the native CLI, including discoverable desktop, editor and npm installations. If absent, install `@openai/codex` in a private prefix. [Local preflight](../codex_install.py) checks CLI version, ChatGPT sign-in and the bundled model catalog. Sign-in remains interactive and separate. |
| Browser and relay | Check importable Playwright 1.62.0, Pillow 13.0.0, matching Chromium, and websockets 16.0 for the relay. Reuse complete compatible environments and browser caches. Provision missing dependencies in managed user environments. No global pip installs. |
| UI accessibility | Check [axe-core 4.14.1](https://www.npmjs.com/package/axe-core/v/4.14.1) locally. If missing, verify the official npm archive against the pinned SHA-512 digest and the scanner against its SHA-256 digest. Keep the scanner, metadata and license together outside the game. No npm lifecycle hooks run for this package. |
| Distribution and permissions | Run [release verification](../verify_release.py), verify the pinned sibling Three.js fixture and use [readiness.py](../readiness.py) for local checks including hard links, symlinks and junctions. Restore missing fixtures from the matching checkout. |
| Scope | GitHub CLI is optional. Editors, engines, Docker, WSL, database and Nakama server installation are outside this workstation profile. There is no model request, token benchmark, server connection or game edit. |

## Reading the result

The console prints the private JSON report path under the user temporary directory. `Before` records the initial review, `Checks` the final review, `Tools` the selected paths, `RequestedProducts` the WinGet, Visual Studio, Codex and axe-core provisioning attempts, and `Blockers` the outstanding required checks. Lab results are in `Checks` and `Tools`. Explicitly skipped capabilities and informational checks do not count as required. Keep paths and diagnostics local.

- **Exit 0** means the selected checks passed. Continue to [release verification](../QUICKSTART.md#1-check-the-release) and then [game installation](../QUICKSTART.md#3-install-or-upgrade-one-game). Use the reported `Tools.Codex` for `--codex`.
- **Exit 2** means review the blockers and rerun after resolving them. The first review can show missing tools that are fixed in the second pass. Check the final result. If the runtime itself is missing the full report is unavailable.
- Other errors can indicate invalid arguments, a missing checkout or an unwritable report path. Use an unused filename for `-ReportPath`.

The script checks actual versions and capabilities before installing. It searches PATH, standard installation folders, the registry, Python launcher listings, Visual Studio instances and known user caches. It does not scan every drive. Expose a custom or portable installation on PATH, or supply its path before using `-Install`. An incomplete, too-old or ambiguous installation requires repair or explicit selection. A newer exact-pin conflict is preserved and reported. If the selected Python cannot use the release wheels, point to an already installed compatible interpreter. The script does not install another Python to work around a package conflict.

## Run the offline UI checks

After setup, use the JSON report to launch the [UI exercise](../examples/ui/README.md) from the harness folder. The browser and scanner may come from different releases. The paths in the report are authoritative.

~~~powershell
$report = Get-Content -Raw -LiteralPath (Read-Host 'Private JSON report path') | ConvertFrom-Json
$tools = $report.Tools
if (!$tools.Axe -or !$tools.Chromium -or !$tools.BrowserPython) { throw 'Resolve the browser lab checks first.' }
$out = Join-Path $env:TEMP "bh-ui-$([guid]::NewGuid())"
& $tools.BrowserPython -B examples/ui/run.py --browser $tools.Chromium --axe $tools.Axe --out $out
if ($LASTEXITCODE) { throw "Inspect the UI results in $out" }
~~~

The installer searches versioned lab caches and common local and global npm locations. If an existing scanner is newer, incomplete or altered and no exact copy is available, it preserves that installation and reports a blocker. Use `-AxePath` to select a known-good file. The approved `axe.min.js` SHA-256 is `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c`. These checks complement player testing for readability and input comfort.

## Options

| Option | Purpose |
| --- | --- |
| `-PythonPath`, `-BrowserBasePython` | Select an existing x64 Python executable for core checks or prefer one for building the labs. |
| `-AxePath` | Select a local `axe.min.js` with the approved digest. An invalid explicit selection blocks automatic fallback. |
| `-LlvmBin`, `-CodexPath` | Select the LLVM bin directory or reviewed native `codex.exe`. Multiple compatible CLIs require an explicit choice. |
| `-SkipCodex` | Prepare for manual game installation with `--manual`. |
| `-SkipBrowser`, `-SkipSmokeTests` | Exclude the browser and axe-core labs or skip the three compiler exercises. Capability checks still run for compilers. |
| `-IncludeOptional` | Require GitHub CLI and install it if absent with `-Install`. |
| `-RelayTools` | Provision only the isolated relay dependencies when run without `-Install`. Other missing prerequisites still appear in the full review. |
| `-ValidateWindows` | Also run [Windows qualification](../QUICKSTART.md#windows-release-qualification) in a clean checkout with the browser lab and pinned UI scanner. |
| `-HarnessRoot`, `-ReportPath` | Select the matching checkout or distribution and an unused report filename. |

New lab files and compiler evidence live under `%LOCALAPPDATA%\BoarsHeadStudio\HarnessTools\1.6.1.4`. Compatible 1.6.1 tools are reused in place. To repeat the installer regression checks without downloading software, run `pwsh -NoProfile -File .\workstation\Test-Workstation.ps1` from the harness folder. These tests exercise mocked installation decisions separately from the release test inventory.
