# Local runner isolation and cancellation

A verification binding executes code with the coordinator's OS permissions. Review the executable, scripts, dependencies and literal arguments before binding. Use a disposable checkout, a separate low-privilege account and fresh copies of saves and settings. Keep the runner and its policy in protected scope. Deny external network access at the OS or container boundary. Run only against explicitly approved disposable services. Never target the developer's open editor, live client, real accounts or system-wide input.

## Every local check

BH rechecks pins and launches the argument vector from the game root with closed input, private stdout and stderr, a fresh temporary profile and a limited environment. It passes absolute search paths, basic OS and locale variables, explicit check context including `BH_RUN` and `BH_RESULT`, and fixed Python, Git and PowerShell controls. It replaces home, temp and profile paths. Install dependencies into the pinned interpreter's environment. User-site modules, inherited endpoints, proxies and shell credentials are unavailable by default.

The only inherited test key is `BH_NAKAMA_TEST_KEY` for the exact [Nakama relay binding](NAKAMA.md). It requires the name `NakamaRelayProbe`, PowerShell Core, the single pinned script, the approved flags and optional numeric port and duration. The relay script fixes the host to IPv4 loopback. Use a short-lived disposable test key and remove it after the authorized run. Codex workers and reviewers follow a separate launch path.

The binding timeout and remaining verification budget both apply. BH uses a dedicated POSIX session and process group, or a Windows Job Object assigned before the adapter starts. Failure to establish the job stops the launch. BH checks for surviving group or job members even when the adapter exits successfully. It stops owned processes only. The adapter must close any separately launched browser or engine itself. Do not detach processes, break away from the job or start unrelated services.

These controls reduce accidental state and credential sharing. They cannot keep a hostile executable from reading other files or using the network. POSIX group control cannot recover escaped descendants or guarantee cleanup after a coordinator crash. A failed cleanup invalidates the run. Inspect and retire the disposable environment before retrying.

## Interactive adapters

For startup and simulation limits, pin one reviewed `lifecycle.json` under `Tools/Tests/` alongside the adapter. The file must be at most 4096 bytes. This sample gives the fixture five seconds to start, twenty to run and two to clean up.

~~~json
{
  "version": 1,
  "startup_seconds": 5,
  "run_seconds": 20,
  "cleanup_seconds": 2,
  "endpoints": []
}
~~~

For a project that supplies the two example files, bind them from the installed game root before planning.

~~~powershell
python -B Tools/BH/bh.py bind InputSmoke python --input Tools/Tests/InputSmoke/run.py --input Tools/Tests/InputSmoke/lifecycle.json --timeout 30 '--' -B Tools/Tests/InputSmoke/run.py
~~~

Use whole seconds from 1 through 86400 for startup and run and 1 through 10 for cleanup. The earlier overall deadline still applies. BH rejects extra fields, duplicate endpoints and non-loopback origins. Supply at most 16 literal origins such as `http://127.0.0.1:7350` or `ws://127.0.0.1:7350`, each with a port from 1 through 65535. BH passes the list as JSON in `BH_ENDPOINTS`. The adapter must enforce that list, including redirects. An empty list means offline. This declaration cannot constrain arbitrary network calls on its own.

1. Open only the owned fixture. Save a copy of its settings. When ready, write the exact ASCII text of `BH_LEASE` without a newline to the path in `BH_READY`. This starts the simulation clock when BH observes the marker.
2. Poll for the file named by `BH_CANCEL` during startup and simulation. Keep blocking calls shorter than the cleanup allowance. BH creates this file on timeout or interruption. Stop issuing input immediately.
3. In a `finally` block, release held input, restore and verify settings and shut down owned clients. Only after those steps succeed, write the same lease to `BH_CLEAN`. Use fresh regular files and keep the markers out of the evidence directory. Missing or stale acknowledgements prevent success.
4. Write only the authorized evidence in `BH_RUN`. A cancelled run cannot pass, even if the adapter exits zero after restoring state. BH grants the cleanup allowance on cancellation before escalating to bounded process termination. A forced stop may interrupt restoration. Check the fixture independently.

The markers report adapter state. They cannot prove that an input was released. The distribution's `tests/test_process_guard.py` exercises cancellation during a held input, checking the disposable setting and input state after shutdown. Repeat the test against each real adapter before relying on its cleanup.
