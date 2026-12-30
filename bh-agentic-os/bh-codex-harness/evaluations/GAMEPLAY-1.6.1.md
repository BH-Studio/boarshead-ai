# BH 1.6.1 qualification plan

Start at the distribution root. Work in a clean studio clone. Keep the 1.6.0 commit available for the upgrade rehearsal and separate synthetic controls from game evidence.

| ID | Exercise | Required outcome |
| --- | --- | --- |
| G1 | Run `python -B verify_release.py` and `python -B -m unittest discover -s tests -v`. | Match all 225 [test IDs](release_tests.json), retaining 202 from 1.6.0. Account for all skips. Check 14 skills, 10 roles, versioned inventory and unchanged K13. |
| G2 | Inspect [pattern choices](../project-template/.agents/skills/bh-game-programming-patterns/SKILL.md) and [SOLID questions](../project-template/.agents/skills/bh-game-programming-patterns/references/CPP.md). | Each choice has a counterexample. Directory and explicit file scopes preserve routing. Check behavior through contract tests, not keyword coverage alone. |
| G3 | Run `python -B examples/fleet/run.py --compiler clang++` or substitute `g++` on a supported toolchain. | Compare all clean observations and eight faulty builds to the exact [fleet matrix](../examples/fleet/README.md). Run separately from the Windows validator. |
| G4 | Follow the [combat lab](../examples/combat/README.md). | Two clean controls, five distinct faulty contexts and 63 rechecked frames. Motion, camera, hit, hidden effect, HUD and restart assertions must fail in exactly the predicted combinations. |
| G5 | Test [the installed adapter](../tests/test_browser_check.py) and [lab controls](../tests/test_combat.py). | Reject incomplete input, session or build drift, mutated captures, reordered frames and uncertain cleanup. Preserve earlier observations when callbacks reuse dictionaries. A measured fault must retain its trace. |
| G6 | Run [Windows validation](WINDOWS-1.4.1.md) and the [existing engineering exercises](ENGINEERING-1.6.md). | Verify the upgrade from 1.6.0, preservation and rollback, process ownership, all three browser exercises, native/Wasm agreement, warning, analysis and sanitizer controls. Preserve actual host and coverage limits. |
| G7 | Trial on one approved game milestone. | Drive the actual client and confirm a known failure and its correction. Compare a headless simulation and rendered build, obtain independent review and player feedback. Keep authoritative multiplayer in a separate milestone. |

Use the [verification record](../review/VERIFICATION.md) for observed results. The engineering exercises have no access to production services or the producer's game.
