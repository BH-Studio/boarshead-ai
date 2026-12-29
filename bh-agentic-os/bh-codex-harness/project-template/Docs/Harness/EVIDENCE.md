# Evidence from a local runner

The producer selects the target, test, required observations, build and exact files **before** approving a plan. The runner measures the actual behavior. BH checks identity, membership and bytes. A matching hash cannot establish honest rendering, quality of an assertion or safety of the host.

## Upgrading a runner

Finish or archive active work before updating the harness. Retain old receipts as historical records. Start a new plan and rerun every visual claim. Keep contract 1.0.0 and existing K13 check IDs. No new service, model or chat-start operation is necessary.

Each check owns a new directory in private runtime storage. BH opens stdout and stderr there. Write the one required `result` file at `BH_RESULT` for observations or JUnit. For a whole-line output check, emit only stdout and stderr. Move caches and incidental logs outside the check folder. Any additional file requires a declaration. Do not write into another check or the parent run directory. See [runner setup and cancellation](RUNNERS.md).

## Declare a visual or engine check

For example, a game might protect `Tools/Tests/Play` in K13 and declare `web` as a target. Review and commit the adapter, immutable build input, scenario and the following `Tools/Tests/Play/web.evidence.json`. List every required file, including any additional machine-readable engine report. The demonstration uses the scene script as its build input. For a packaged game pin the exact packaged artifact or a reviewed inventory that the adapter verifies against the actual files it opens.

~~~json
{
  "version": 1,
  "target": "web",
  "build": "Tools/Tests/Play/scene.js",
  "files": ["trace.json", "t0.png", "t9.png", "t10.png"]
}
~~~

Bind from the game root using a trusted adapter and interpreter. This example assumes the project supplies `capture.py` and its prerequisites. Add separate input pins for helpers, scenarios and libraries.

~~~powershell
python -B Tools/BH/bh.py bind WebCheck python --input Tools/Tests/Play/capture.py --evidence Tools/Tests/Play/web.evidence.json --timeout 60 '--' -B Tools/Tests/Play/capture.py
~~~

BH pins the declaration and the referenced build. Supply one declaration per binding. Files ending in `.evidence.json` are reserved. The declaration, build and any lifecycle policy must be tracked, protected and outside unit write scope. A different build needs a fresh plan. Target IDs start with a letter or digit and may use letters, digits, dot, underscore or hyphen, up to 64 ASCII characters.

Runner example after capturing the observations, trace and frames in the current check directory, before exit, including a measured failure:

~~~python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("Tools/BH").resolve()))
from evidence import write_manifest
write_manifest(Path("Tools/Tests/Play/scene.js"))
~~~

The helper checks the supplied build's digest and writes a new `evidence.json` using the run and check IDs, candidate, plan, target, build SHA-256 and sorted name/hash pairs. BH independently derives the required list from the binding. A short manifest cannot redefine success. The adapter is responsible for verifying which build actually ran and asserting the semantics of every required report. Test each engine or architecture separately.

## Integrity and decisions

- Allow 1–64 sidecars per declaration. Use flat portable ASCII names of 1–120 characters starting with a letter or digit, with dots, hyphens and underscores permitted. No path components, device names, case collisions, reserved files, hard links, symbolic links, junctions or special files.
- Maximum 16 MiB per file and 64 MiB per check, including direct output. The specification and manifest each have a 64 KiB limit. Only stdout and stderr may be empty. These are collection limits. Use OS quotas for a hard limit during execution.
- Exit 0 requires all expected results. A mismatched observation or explicit exit 1 with valid measured evidence is a `FAIL`. Exit 2 reports unavailable capability (`BLOCKED`). Invalid or skipped evidence, other exits, timeouts and unsafe cleanup are `ERROR`. Only measured failures can enter bounded repair. A dependent check waits for all prerequisites.
- The coordinator checks the directory again before advancing. It reopens the final receipt and recomputes the exact set and hashes at review, check, return, acceptance, reconciliation and publication of the active final run. Keep all completed evidence until the last export. If bytes or pins drift, preserve the original records, inspect the cause and start a new plan. Never edit receipts to force a match.
- Use the private local receipt to resolve each portable artifact number in order, starting at 1 for each run. Portable summaries retain SHA-256 values, approved observations, platform, check and target metadata. Raw captures, local filenames, log lines and arbitrary scanner output stay local. Check all producer text, tracked paths and reviewer notes for private data before committing a return.

The coordinator trusts the reviewed adapter and operating system. It cannot authenticate a compromised host, prevent every concurrent filesystem change or infer gameplay from an image. Require independent reproduction for high-risk claims and retain human judgments for feel and readability.
