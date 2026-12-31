# Multi-repository qualification

Run in a clean studio clone with Git and Python 3.12 or newer. Keep commit 812306f28ee3ec24bc79526ef9a60e3d289b9236 available for the previous distribution. Run each command from the harness directory. Investigate any nonzero exit.

~~~powershell
python -B verify_release.py
python -B examples/coordination/run.py
python -B -m unittest discover -s tests -p test_registry.py -v
python -B -m unittest discover -s tests -p test_fmr_rejections.py -v
python -B -m unittest discover -s tests -p test_coordination.py -v
python -B evaluations/upgrade_check.py
python -B -m unittest discover -s tests -v
~~~

| Stage | Check | Pass condition |
| --- | --- | --- |
| MR-0 | Two isolated Git roots, configured identities, lock and active state | No neighboring checkout edits from either CLI. Existing work and plan data survive a request. |
| MR-1 | Strict registry shape, roots, revisions, graph, pins, target names | Malformed data, collisions, forbidden edges and cycles fail. Reverse impact and drift match the fixture. |
| MR-2 | Local plus shared search, classification, create, extend and promote | Exact duplicates blocked. Approximate matches remain advisory. A promotion has two named games and a matching source. |
| MR-3 | Request identity and transfer | Bad digest, wrong project, wrong origin, stale response, wrong fixture mode and altered history stop without replacing local state. |
| MR-4 | Positive and negative outcomes | Wrong version, dirty checkout, stale summary, missing check, failed check and mismatched pin stop. Decline and rejection close their IDs. A later faulty provider revision cannot change the pinned lab build. |
| MR-5 | Roles and K13 isolation | Only the approved Architecture/FrameworkDependencies page activates the extra runner guidance. Recheck schema equality and the Project instruction size. |
| MR-6 | Installation and repair | Upgrade the customized 1.6.1.1 fixture, validate the old package, reapply with zero changes and roll back byte for byte. Compare the full test inventory. Run the [native Windows validator](WINDOWS-1.4.1.md) separately. |

For a private trial start with one approved shared module. Record the current API, prior pin, game and owner repository identities, and a negative consumer case. Review the provider commit, confirm the actual compiler or package resolver consumed it, exercise integration and return a receipt. Verify the old pin still reproduces the baseline. Review changed scope, data compatibility, API and target evidence separately. Keep private evidence out of this distribution. A synthetic pass alone qualifies no game or live environment.

See [the verification record](../review/VERIFICATION.md) for completed runs and outstanding checks.
