# Two-repository rehearsal

From the harness distribution, run with Python 3.12+ and Git.

~~~powershell
python -B examples/coordination/run.py
~~~

The lab creates two disposable Git repositories, installs the harness in each and uses the installed CLI. It makes no model, service or GitHub calls. All changes are in a temporary folder that is removed on exit. A clean run prints PASS, equal provider and consumer commits, a shared receipt digest and `ignored_later_revision: true`.

1. Pilot searches the [sample registry](registry.json). The lab replaces its fictional commit with the actual first revision of the BHF-Orbit fixture.
2. Pilot requests support for a custom period through [FMR-001](request.json). The provider receives a copy of the packet, updates the small Python fixture, and checks two period boundaries and the existing default.
3. The provider commits its public contract and observations, returns version 1.1.0, and the game verifies the transfer. A proposed snapshot must flag the older game pin.
4. The lab commits an intentionally faulty provider revision. The game loads the exact earlier Git object named in its own dependency record. The lab runs only its fixed synthetic function. It checks the observed phase values again.
5. The game commits the pin and new observations. The framework receives the resulting receipt. The two queues must agree, both worktrees must be clean and the revised snapshot must show zero drift.

This exercises a controlled dependency transfer. Production C++ builds, live agents, remote publication and actual game testing require their own evidence. Follow the [operator guide](../../project-template/Docs/Harness/COORDINATION.md) and [release checks](../../evaluations/COORDINATION-1.6.1.2.md) for those boundaries.
