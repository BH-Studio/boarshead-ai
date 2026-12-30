# Engine-free C++ fleet exercise

Use this optional lab to check how the [pattern guide](../../project-template/.agents/skills/bh-game-programming-patterns/SKILL.md) applies to one gameplay decision. From the distribution directory, use Python 3.12+ with a trusted C++17 compiler and linker on PATH. On Windows the Clang command uses LLVM’s LLD linker (`lld-link.exe`) to keep the build self-contained. Install it alongside Clang or use the GCC command. The process guard rejects any build that leaves a running helper. Choose one command for your toolchain.

~~~powershell
python -B examples/fleet/run.py --compiler clang++
python -B examples/fleet/run.py --compiler g++
~~~

The [driver](run.py) compiles and runs only the supplied [fixture](fleet.cpp) in a temporary directory. It prints the compiler and source hashes, checks a clean build and then builds each of eight separate faults. No installation, browser, network or model session is required.

## What the checks measure

A creation function validates a type ID against one immutable ship definition. Two targets keep independent hull values. The nearest starts at 100, the more distant at 80. A scoring function varies the selected target. Eligibility and tie-breaking apply to both policies. The match resolves a scheduled impact for 10 damage. The HUD receives a copy of the committed state.

| Targeting policy | Final hull A | Final hull B | Expected hits |
| --- | --- | --- | --- |
| Nearest eligible | 90 | 80 | 1 |
| Weakest eligible | 100 | 70 | 1 |

Each policy runs in four fresh matches. Run headless, keep the tracer visible, hide the tracer before impact, then attach the HUD after impact. The result must hold in every case. Check a new spawn, the preserved starting snapshot and an extra idle tick in each trial. Separate probes reject an unknown type without changing the output, resolve tied scores by stable ID in either storage order, skip a destroyed target and return no choice if both are destroyed.

## Interpret deliberate failures

The Python driver compares all eleven rows from each build against explicit expectations. Trial rows identify the policy and view, then report starting hulls, hit count and pending target, tracer visibility before and after culling, post-step state, HUD hulls, idle state and fresh hull. A zero target means no pending shot. A missing display reports −1 for each hull.

| Build | Required difference from clean |
| --- | --- |
| `unknown_type` | An invalid type creates a ship. |
| `unstable_tie` | The first candidate wins a tie even when its ID is larger. |
| `wrong_policy` | Weakest selects the nearest target in all four trials. |
| `shared_damage` | The first ship copies the second ship’s hull after impact. |
| `cull_shot` | Hiding the tracer deletes the simulated shot. |
| `hud_authority` | The headless and late trials defer impact until the idle tick. |
| `stale_hud` | A newly attached display never receives its initial values. |
| `repeated_hit` | The idle tick increments the hit count a second time. |

A pass requires the exact predicted measurements, including unaffected cases. Exit 0 means every control behaved as expected, 1 means a measurement differed, 2 means the compiler was unavailable and 3 indicates a build, execution, output or tool error. Keep the printed hashes with the result.

This is a synthetic native exercise. The HUD is an in-memory observer. Real geometry, rendering, browser input, network authority and game acceptance need separate checks. Keep approved gameplay rules and tuning in the game repository.
