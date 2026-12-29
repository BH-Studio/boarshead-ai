# BH Codex Harness 1.4.0 validation plan

**Scope** — Run the released source in clean temporary Git repositories, using synthetic accounts, disposable settings and a local browser fixture. Use no production game, live model, hosted scan, account secret or external service. Freeze the installer payload before running. Preserve the K13 contract and the two frozen benchmark directories. Record host, version, totals, failures, skips and limitations in [release assurance](../review/VERIFICATION.md).

## Procedure and decision rules

From the distribution root, use Python 3.12+ with assertions enabled, Git and a private temporary directory. Keep global Git configuration out of the run. On a Windows validation host install PowerShell 7 to enable the relay fixtures. No administrator account is required.

~~~powershell
python -B verify_release.py
if ($LASTEXITCODE) { throw 'Release check failed' }
python -B -m unittest discover -s tests -v
if ($LASTEXITCODE) { throw 'Regression failed' }
~~~

| Test | Action | Required outcome |
| --- | --- | --- |
| S1 | Inspect the [policy lab](../examples/security/README.md) before planning. Remove an approval, route, expected assertion, pin or protection. Try a sensitive file inside broad unit scope. | Inspection makes no changes or calls. Missing coverage blocks progress. Unconfigured ordinary work remains available. |
| S2 | Exercise Alice acting on Bob's account, then grant Alice a reward. Close the database, reopen it three times and retry. | Denial leaves no row. Exactly one reward of 10 survives the retries. Both named observations reach closure. |
| S3 | Test source checks, secret-like fixture text, dependency pins and container declarations. Run the CLI with a loose constraint, then correct and replan. | The exception identifies the policy rule. No value or raw report leaves the checkout. A fresh subject passes and the prior failure remains identifiable. |
| E1 | Pin a target, build, trace and capture. Test fresh closure and review, human acceptance and export. | Receipt covers every file. Portable references resolve locally by hash without revealing the raw contents or sidecar names. |
| E2 | Modify or remove proof, add a file, shorten the manifest, reuse a run ID, change target/build metadata and exercise unsafe names, links, duplicate or excessive files. | Every invalid set stops collection or a subsequent decision. Replacing a required image cannot survive return or acceptance. |
| E3 | Exercise an absent capability, timeout, skipped or malformed result, nonmatching observation and unmet prerequisite. | Unavailable check is blocked. Invalid evidence and infrastructure errors stop repairs. Measured assertion failures identify target and assertion. No dependent launch after failure. |
| R1 | Set fake credentials and profile data, try a relay namesake, test local endpoint restrictions, stale markers, cancellation with a held input and an uncooperative child. | No unintended inheritance. Reject unsafe endpoints and incomplete cleanup. Restore owned input/settings on cooperative cancellation. Bound termination and spare unrelated processes. |
| B1 | Follow the [browser pilot](../examples/playtest/README.md) using a reviewed local Chromium build. Run the controls, repeat and clean closure. | Clean controls repeat. Detect delayed, frozen and stuck cases separately. Deny dependent launch. Reject substituted and missing pictures through real coordinator commands. |
| U1 | Apply 1.3.0 then 1.4.0 in a disposable checkout with a custom catalog, limits, protected path and binary. Validate the old package. Preview and roll back. | Preserve user files, no second changes, old checkout restored byte for byte outside installer/runtime and Git. |
| D1 | Check both operator guides, internal navigation, release links, payload hashes and the final Git tree. | Navigation resolves and only the intended distribution changes. |

Treat any unexpected pass, lost user data, unexplained regression or leaked fixture value as a release blocker. Record skipped platforms explicitly. Fixture results apply only to the named environment. Before relying on Raven, repeat the suite and cancellation tests there. Real game checks need their own build and target evidence.
