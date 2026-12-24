# Quick start

## 1. Verify the distribution

Check out the studio repository and open bh-agentic-os/bh-codex-harness in PowerShell. Use a trusted Python 3.12+ installation. The installer and tests use the standard library. A model account is optional for the offline exercise.

~~~powershell
python -B verify_release.py
python -B -m unittest discover -s tests -v
~~~

Read [the lab](examples/lab/README.md) before authorizing unattended execution. On Windows use a short local checkout path and enable long-path support in Git where needed. Avoid cloud-sync conflicts. Keep the distribution separate from any game repository.

## 2. Create a design Project for one game

Paste [INSTRUCTIONS.md](chatgpt-project/INSTRUCTIONS.md) into the ChatGPT Project instructions and add all K01 through K14 files from [Knowledge](chatgpt-project/Knowledge). Use [STARTERS.md](chatgpt-project/STARTERS.md). Give the Project the current game repo locator and specific accepted decisions. Keep its active revision and external files current across devices. No global GPT or Codex settings need to change.

## 3. Preview a game installation

From the distribution folder set the intended game root, a stable project ID and its actual supported target list. Example paths are local examples only. Use a separate, clean Git repository with a normal named branch. Run the exact same options at preview and apply. Read the full file list before confirming.

~~~powershell
$game = 'D:\Games\Example'
$options = @('--target', $game, '--project', 'Example', '--platform', 'native')
$preview = python -B install.py preview @options | ConvertFrom-Json
$preview.changes
$preview.token
~~~

After inspection, apply with the printed digest.

~~~powershell
python -B install.py apply @options --confirm $preview.token
~~~

PowerShell users can also invoke Install-BH.ps1 with the same arguments. Set BH_PYTHON to the full executable path when python is unavailable. A fresh preview is required after drift. Existing project configuration and module seeds are preserved on reinstall. A preview collision needs a deliberate merge or migration in a separate clean checkout. No automatic takeover of existing instructions.

Review .bh/project.json, .bh/modules.json, AGENTS.md, local agents and skills. Set protected paths and attainable budgets. Review line endings and ignored local data with Git. Commit the overlay once. Start a fresh Codex session at the game root so it discovers the game instructions. The direct operator handbook is [OPERATIONS.md](project-template/Docs/Harness/OPERATIONS.md).

## Nakama setup for new or existing games

For an existing installation, finish or archive active work first. Preview and apply the current overlay with the original game ID and synthetic setting. Review the diff, preserve project and catalog seeds, commit approved tooling and open a fresh Codex session. Refresh the Project instructions, K12 and starter prompts, and add K14. Keep K13 and existing package versions at 1.0.0. Confirm the CLI reports 1.1.0.

Read [NAKAMA.md](project-template/Docs/Harness/NAKAMA.md) for install checks, the three Codex workflows, design contract and optional disposable service probe. Review the [example](examples/nakama/README.md) before compiling the first real Nakama package. Other games use their existing handoff unchanged.

## 4. Exchange one approved milestone

1. Run python -B Tools/BH/bh.py preflight and inventory from the game. In ChatGPT decide ownership, acceptance, runner IDs and scope. Approve the system first and then the milestone.
2. Produce one K13 package file and import it using the [GitHub exchange](github/EXCHANGE.md) procedure. Bind reviewed local runners using [verification profiles](profiles/VERIFICATION.md). Confirm that the game branch on GitHub matches HEAD.
3. Plan from the committed revision. Inspect the plan, get explicit execution authorization and record its exact digest. Begin one unit manually or use the optional bounded Codex CLI loop. Run all required checks. A separate review precedes human acceptance.
4. Return the knowledge, commit the inspected result and reconcile. Verify the committed pointer. Give its exact locator to ChatGPT for engineering and design review. Record the producer decision, publish the resulting acceptance and review the catalog update.

## 5. Recover or remove the overlay

If the latest apply was interrupted, use its preview token to roll back. The installer verifies all managed paths and backups before replacing or removing any installed file. A later edit stops rollback. Preserve the edited files and resolve them deliberately. Do not remove an active harness or its local state.

~~~powershell
python -B install.py rollback --target $game --confirm $preview.token
~~~

Rollback covers the last local install transaction. It leaves user work, runtime, backups and empty directories. Inspect .bh/install before staging any subsequent changes, especially when rollback removed the payload's .gitignore. For already shared versions use the game repository's reviewed Git migration process. Never reset an entire game to uninstall tooling.
