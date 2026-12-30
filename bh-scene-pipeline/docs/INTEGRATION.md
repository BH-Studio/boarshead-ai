# Game-owned verification

The game chooses an approved bundle. BH Scene Pipeline builds the bundle. The harness can verify what the game actually loaded and observed. The pilot has no runtime dependency on the harness and changes no harness files, installer, K13 check IDs or multiplayer plans.

## Pin the game input

1. In private build storage, run the pipeline's `validate` with the selected pilot profile and eligibility policy. Inspect the measured scene, asset ownership, provenance, fallback warnings and visual results before approving it.
2. Keep that exact `inventory.json` under the consuming game's reviewed, protected build inputs. Store the much larger GLBs and scene in private immutable storage. A change to the inventory requires review and a fresh plan.
3. Have a game-owned runner read the approved inventory bytes and supply their SHA-256 as the expected pin. Verify exact membership and the digest of each file the game actually consumes. Pass those verified bytes into the loader. A preflight against one directory cannot establish which files were subsequently used.
4. Measure behavior independently in each consumer. Assert the browser's rendered spawn and stripe against expected screen locations. Assert server spawn, nearest box intersection and miss against the approved scenario. Record positions, hit IDs, revision, adapter and consumed file digests. A manifest by itself does not prove a correct visual or simulation result.

The [preview](../preview/viewer.js) hashes the same buffers it passes into the loader. The [pilot runner](../verify.py) verifies scene bytes against the inventory and sends those exact bytes to the reader's stdin. The pilot computes a pin from the newly packaged inventory for each test. A deployed runner must take its approval from the protected game input.

## Use the existing evidence protocol

Follow the harness's [evidence protocol](../../bh-agentic-os/bh-codex-harness/project-template/Docs/Harness/EVIDENCE.md). An illustrative declaration inside the **game repository** for the web target follows.

~~~json
{
  "version": 1,
  "target": "web",
  "build": "Tools/Tests/Play/approved/inventory.json",
  "files": ["measurements.json", "bay.png"]
}
~~~

Bind this declaration to the game-owned runner. Protect the declaration, inventory, runner, game build, scenario and helpers as reviewed inputs. Pin the actual executable or client code separately as appropriate. Use a different binding and declaration for the headless target, listing just its required report files. Declare only sidecars the runner actually produces.

Write observations at `BH_RESULT` and the declared sidecars inside the check's private directory. Finish with the existing harness `write_manifest` helper, passing the reviewed build path. Do so for measured failures as well as successful measurements. Keep caches, GLBs, long logs and source projects out of the evidence directory. The standalone `results.json` is a local diagnostic, not a harness receipt.

Use the harness's result contract. Exit 0 requires all approved checks and evidence, 1 identifies a measured mismatch with valid evidence and 2 signals unavailable capability. Treat invalid evidence or runner errors as errors. Never map the pipeline CLI's exit code directly into this contract. The integrated game runner and evidence binding are future game work. No harness verification is claimed here.
