# Integrating a game with Nakama

This is the Nakama supplement for BH Codex Harness 1.6.1.5. Nakama plans require Enhanced or Release mode and a separately attested review. See [usage and limits](USAGE.md). Use the [operator workflow](OPERATIONS.md) for normal import, approval, execution, Git exchange, review and recovery. This distribution installs instructions, validation and a limited service test. The approved game repository is where Codex writes and builds client, host, runtime, server, infrastructure and test files.

## 1. Prepare the two workspaces

**ChatGPT Project.** Use the current Project instructions, starters and K01 through K14 from the studio distribution. Refresh K12 as well as adding K14. Keep K13 as the outer milestone schema. Use the game's actual GitHub locator, accepted architecture, catalog and engineering inventory. Do design work in that Project on web, desktop or mobile.

**Game checkout.** Use the distribution's preview and apply procedure for a new or existing game. Finish or archive active work before upgrading. Review local changes, retain the real project and module catalog, commit the approved overlay and start a fresh Codex session in the game root. Do not install a second copy globally. Check the installed version and available modules.

~~~powershell
python -B Tools/BH/bh.py --version
python -B Tools/BH/bh.py preflight
python -B Tools/BH/bh.py inventory
~~~

Expect CLI 1.6.1.5 and project records 1.0.0. For a real integration, provision the pinned toolchain, SDK, service and game-specific test runners separately. Preflight checks local repository and runner conditions. It cannot tell you whether a selected Nakama service is ready.

## 2. Design one authority per mode

| Design choice | How the player enters | Who runs gameplay | Extra proof |
| --- | --- | --- | --- |
| dedicated | Authenticate, join a queue or invite, get a private seat, redeem it on the game transport | External C++ server | allocator, authority, results |
| nakama | Join a real Nakama match ID, pass the handler's admission checks and receive a baseline | Approved Go, Lua or compiled TypeScript handler | match_handler, authority, results |
| relayed | Create a relayed match, join by ID or exchange the matched token for membership | Player host or approved peer protocol | host_loss |

Use dedicated for the studio's C++ authority unless the producer approves a different model. The C++ SDK is a client library. An embedded provider module needs a supported runtime and explicit scope. A server allocator, game connection, single-use seat and result protocol are game integration work. Nakama does not infer them from a matched ticket. A relay cannot adjudicate a competitive result.

**Design prompt for the ChatGPT Project**

> Use K14 and our current game repository. Design a four-player cooperative session with a reusable C++ core, an external C++ authority and Nakama identity, parties and discovery. Trace sign-in through return to lobby, including leader loss, cancel racing a match, reconnect, expired seats and duplicate results. Show neutral contracts, provider and host ownership, authentication boundaries, exact build choices, performance budgets and executable acceptance checks. Identify every unresolved decision and separate the first useful slice from complete integration. Wait for design approval before compiling a milestone.

For multiple modes, plan separate profiles and revisions when authority or proof obligations differ. Decide if a common neutral port supports all modes without embedding provider IDs in shared game types. Explicitly budget any new provider runtime. A game that needs only built-in Nakama APIs can use runtime none.

## 3. Compile and validate the handoff

Include the normal Project, Design, Architecture and Decisions pages. Add exactly one Architecture page named NakamaIntegration. Put the serialized JSON object in its text field as a string, without Markdown. K14 specifies the complete record. The studio distribution's examples/nakama/package.json demonstrates a full dedicated design with synthetic values. Use named sibling pages for the detailed protocol, sequence, error cases, data policy and test matrix.

| Inner fields | Decision to record |
| --- | --- |
| profile, scope, topology, runtime | nakama/1, slice or integration, one of the three models, and none, go, typescript or lua |
| provider, services | ID of a declared online placement and an array of selected service names |
| server_pin, clients | Reviewed server release or commit and one SDK or bridge build ID for each package target |
| auth, entry, protocol | Authentication and linking, exact route into a session, wire contract and limits |
| recovery, persistence, authority | Reconnect, state repair, trusted writes and responsibility for each transition |
| environment, shutdown, capacity | Deployment class, cleanup and rollback, measured budgets with units |
| proof, deferred | Map from topic to automated check ID and an array of explicitly outstanding items |

Recognized services are parties, matchmaker, listing, chat, storage, leaderboards, friends, groups, notifications, wallet, rpc and tournaments. Identity and socket are already mandatory for full integration. A slice needs at least one relevant proof mapping and a nonempty deferred list. For example, a first real client slice can cover identity and socket while deferring gameplay. Avoid presenting a thin slice as a working multiplayer game.

**Complete integration** requires milestone or release level, no deferrals, an online provider, an adapter and a server placement for dedicated authority. Require each of identity, socket, admission, two_peer, reconnect, shutdown, capacity, the topology topics above, every selected service, runtime when used and target/NAME for each target. Each mapped observations or junit check must require the corresponding exact nakama.TOPIC value. For example, require nakama.reconnect and nakama.target/native as distinct assertions. Map to check IDs, not runner names. A check can measure several obligations.

The extension is opt-in for compatibility. An unmarked package receives ordinary K13 checks. If its work involves Nakama, stop and request a revised marked handoff before implementation. Validation checks declarations, placement and coverage. Review the actual versions, runner behavior and evidence separately.

From a game checkout use the approved incoming file, then inspect the generated pages before committing anything. The example variable below names a local producer-supplied file.

~~~powershell
$package = 'D:\Handoff\approved-package.json'
python -B Tools/BH/bh.py validate $package
python -B Tools/BH/bh.py import $package
~~~

Confirm the profile under Docs/BH/Architecture/MILESTONE/rREVISION/NakamaIntegration.md. Review the immutable package under Docs/BH/Milestones. Publish authorized records to the game repository, read the branch and commit back, and pin reviewed runners before planning. Prepare the plan from that committed package. Record producer approval against its exact digest before execution. Bind pre-existing trusted helpers. If a milestone must first create a new runner, stage and review that helper in an earlier unit or revision before binding it for a fresh plan.

## 4. Implement within the game

| Work | Codex entry point | What the implementation must deliver |
| --- | --- | --- |
| Client, platform and UX | [bh-nakama-client](../../.agents/skills/bh-nakama-client/SKILL.md) and [API guide](../../.agents/skills/bh-nakama-client/references/CLIENT.md) | Locked SDK, actual build wiring, session and socket ownership, queue, join, state exchange, recovery and shutdown |
| Server and online | [bh-nakama-server](../../.agents/skills/bh-nakama-server/SKILL.md) and [server guide](../../.agents/skills/bh-nakama-server/references/SERVER.md) | Provider configuration, registered handlers or coordinator, authority, admission, validation, storage and result recovery |
| Tests and review | [bh-nakama-verify](../../.agents/skills/bh-nakama-verify/SKILL.md) and [evidence matrix](../../.agents/skills/bh-nakama-verify/references/EVIDENCE.md) | Real clients and selected topology, controlled failures, per-target results, measurements and honest limits |

**Codex implementation prompt**

> Follow AGENTS.md and the current approved package. Read the NakamaIntegration profile and the protocol pages. Use bh-placement, bh-implement and the Nakama skills that own this unit. Implement the working dependency wiring, behavior and failing regression tests in the assigned paths. Preserve the dependency direction. If a provider hook, runtime language, SDK version or new path is missing approval, return the specific conflict. Report changed files, evidence, outstanding player validation and untested environments. Do not deploy or change the approved design.

The C++ client must service both callback pumps and explicitly handle token refresh. Register listeners before issuing work. Check the ticket and generation on a match event. A relayed matched token and an authoritative match ID use different join calls. Dedicated play needs its own admission. Track connection identity separately from account identity. Test losing the service socket independently from losing the C++ game connection.

## 5. Establish a private lab

1. The producer approves a disposable environment and local runbook. Select an actual [Nakama installation](https://heroiclabs.com/docs/nakama/getting-started/install/docker/) and compatible database. Pin images, runtime builder and migrations. Review the [configuration](https://heroiclabs.com/docs/nakama/getting-started/configuration/). Do not reuse a development database containing real players.
2. Use the reviewed game provisioning process to bring up the isolated database, wait for readiness, run the version-matched migration and start Nakama with the selected configuration and runtime. Keep administrative ports private. Bind the test service to loopback only. Verify service health, runtime registration and a benign authenticated operation before starting peers.
3. For dedicated work, provide the real allocator or approved local implementation and matching C++ process. Confirm the active build, ready state, seat lifetime, transport endpoint and result writer. For Nakama authority, verify that the intended match handler loaded and produced an authoritative match. For relay, verify host policy.
4. Use isolated identities and fresh fixtures. Supply test configuration privately at runtime. Keep signing, runtime, console and database keys separate from the client-facing socket key. Never use production credentials or include secrets in commands, Git or returns. Use a controlled runner for live work. Nested Codex workers do not launch services or run network probes.

### Supervised LAN validation

Use the [LAN procedure](NAKAMA-LAN.md) for a remote development host or for a fresh disposable lab with account cleanup. Start with health. Only the confirmed run creates two identities, tests reconnect and receiver deduplication and requests deletion of its own accounts. It stays outside automatic verification. The coordinator's loopback binding and key forwarding rules remain unchanged.

### Optional legacy loopback relay probe

Use only when explicitly authorized to create disposable users. This PowerShell 7.2+ probe uses HTTP and WebSockets on 127.0.0.1, default port 7350. Require a reviewed instance allowing custom authentication, session refresh, WebSocket bearer authentication and direct relayed matches. Verify the port is the intended private instance with no forward to another environment. The probe creates two random accounts on every attempt. Logout does not delete accounts. Discard the entire lab and its test data through the approved cleanup process afterward.

Provision BH_NAKAMA_TEST_KEY privately in the coordinator environment only for the authorized check. Use the test instance's socket.server_key. Never use runtime.http_key. The coordinator passes this variable only to the exact NakamaRelayProbe binding below with the pinned script, PowerShell Core and approved flags. The optional port and duration must be numeric. Inspect the script and bind the exact name and file from the game root before the plan.

~~~powershell
python -B Tools/BH/bh.py bind NakamaRelayProbe pwsh --input Tools/BH/Test-NakamaRelay.ps1 --timeout 120 '--' -NoProfile -NonInteractive -File Tools/BH/Test-NakamaRelay.ps1 -ConfirmDisposable -Port 7350
~~~

Binding prepares a local command. It does not execute it. For an approved relay transport slice use a check like this and map an appropriate topic such as socket to RelayTransport. Include the matching automated criterion and unit. Leave game client, gameplay and other outstanding proof in deferred.

~~~json
{
  "id": "RelayTransport",
  "criterion": "Transport",
  "runner": "NakamaRelayProbe",
  "profile": "feature",
  "after": [],
  "kind": "observations",
  "expect": ["relay.auth-refreshed", "relay.two-way", "relay.leave-logout"],
  "minimum": 3
}
~~~

The coordinator supplies a fresh BH_RESULT and runs the binding during authorized verification. The probe checks custom login and refresh, two sessions, a relayed create and join, peer presence, bidirectional challenges, leave acknowledgements and logout. It emits the receipt only on success. A failure names the stage. Check service configuration, runtime restrictions, port, WebSocket support and version compatibility before repeating. Remove the temporary environment variable after testing. Forced termination can interrupt cleanup. Retire the disposable lab even on failure.

This test uses a raw transport. It cannot establish game SDK behavior, matchmaking, dedicated allocation, authority, security, performance or production readiness. A game that disallows custom login or relayed matches should use its own approved checks. Never weaken its policy to run this probe.

## 6. Verify and return

Run the game-specific checks through verified local bindings. Use two real game clients, the selected service and the actual authority. Exercise rejected inputs, denied admissions, disconnects during each transition, stale session replacement, retry after a partial result, shutdown and capacity budgets. Deliberately fail a control to show assertions detect regressions. Keep evidence per target. Run final closure on the exact candidate, then conduct the independent review required by the plan.

**ChatGPT return prompt**

> Read the published candidate and approved Nakama profile at these exact GitHub locators. Compare each proof topic to the corresponding test implementation and receipt. Identify which platform, service, simulation and player experience were actually exercised. Separate mock, transport and game evidence. Check authority, recovery, duplicate results and unresolved risks. Recommend accept, revise, defer or reject. Leave the acceptance decision to me.

Return the candidate, evidence matrix, deployment and rollback limitations, human criteria and open decisions through the game's usual GitHub return. Do not attach raw account records or credential-bearing logs. Confirm teardown, private data disposal and unresolved production obligations separately.

For scoped match traces see [target validation](TARGETS.md). Require a disposable environment and independently verified server origin before making a provider claim.
