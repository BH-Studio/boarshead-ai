# Local security checks

Enable these checks per game when the producer approves the scope. With no policy or reserved check, existing milestones continue unchanged. Installation and ordinary chats do not launch scans. The built-in check uses the local Python standard library and has no model, service or account dependency.

## Plan the coverage

1. Start with the distribution's `examples/security/policy.json`. Replace all fixture values. Record the project and synthetic flag, producer, approval reference and zoned timestamp. Keep assets, the trust boundary and the abuse case specific to the game. This records a decision and does not authenticate the approver.
2. Commit the approved file at `Tools/Tests/Security/policy.json`. Put it or its containing directory in the milestone's `protected` list. Commit the test inputs before planning. Keep the runner and test logic outside implementation scope.
3. Set `always` to include every applicable risk. Path keywords and server or online placements add conservative hints. An innocuous filename can hide a sensitive change. Review the proposed work with a human. The harness checks actual changed paths again during scope validation.
4. Fill all five `routes` entries. Each triggered risk needs named checks. Each custom check ID needs an `evidence` entry with its exact runner, kind and expected observations or test names. Put those checks earlier in the package and list them directly in `SecurityPolicy.after`. Bind reviewed, pinned test runners individually. Use assertions on authoritative state, including a denied request with no write and a retry after reconnect.
5. Add an automated criterion and a check whose ID and runner are both `SecurityPolicy`, with kind `observations`, minimum 1 and expect `["security-policy-pass"]`. Assign the check to a unit. The built-in check can cover dependencies only for the supported inventory and image formats. Use a separate approved test for other manifests.
6. Run the planning command from the game root. It reads the package and policy and reports risks, required check IDs, file counts and protection. `ready` describes package coverage only. The normal plan checks local bindings, hashes and tracked inputs. An absent required policy or incomplete route blocks progress.

~~~powershell
$py = python -c "import sys; print(sys.executable)"
& $py -B Tools/BH/bh.py security Docs/BH/Milestones/M01/r1/package.json
& $py -B Tools/BH/bh.py bind SecurityPolicy $py --input Tools/BH/security.py --input Tools/Tests/Security/policy.json '--' -B Tools/BH/security.py
~~~

Use the same Python executable for the coordinator and the built-in runner. Reapprove changes to the policy or its test expectations, rebind and plan again. Diagnostic profiles do not advance the milestone. Full verification requires all checks.

## Interpret the evidence

Declare explicit project-relative paths under each of the four `files` keys. Leave unused groups empty. No globs or directory traversal. Up to 64 unique ordinary UTF-8 files are permitted, each at most 1 MiB, 20,000 lines and 8,192 characters per line, with 4 MiB total. No empty, linked, private harness or top-level Secrets inputs. The policy itself is limited to 64 KiB.

| Scope | Reported rule | Meaning |
| --- | --- | --- |
| Every declared file, including `text` | SECRET-LITERAL | A common literal assignment or private key header was recognized. Investigate privately. |
| `python` | PY-ASSERT, PY-SYNTAX | The AST contains an assertion that optimization could remove, or parsing failed. No target code is executed. |
| `requirements` | DEP-PIN | Use one exact numeric package pin per line. Only blank lines and full-line comments are ignored. |
| `dockerfile` | IMAGE-PIN, IMAGE-USER, IMAGE-FORMAT | The supported subset is one digest-pinned FROM and one positive numeric USER. Extra instructions and parser directives need a different reviewed check. |

The runner emits a pass observation or sorted rule IDs, with no source lines or matched values. Missing or unsafe inputs block measurement. A measured failure requires inspection, a scoped fix and fresh evidence on the corrected candidate. If a protected fixture needs correction, obtain producer approval and start a fresh plan. Keep detailed investigation reports in private storage outside the worktree. Return only reviewed findings and retest references. If a real credential is suspected, stop and follow the studio's incident process before sharing any material.

Pins establish a syntax policy only. No package is resolved, installed or checked against CVE feeds. No image is built or verified. Pattern checks can miss issues or flag harmless text. For release reviews choose an independently reviewed local analyzer, dependency inventory or specialist assessment appropriate to the game. Agree on scope, access, data handling, runtime and model budget before any broader scan or hosted review. Keep those operations separate from ordinary chats.
