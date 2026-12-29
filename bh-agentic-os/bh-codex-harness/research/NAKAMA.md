# Nakama multiplayer source review

This is the design provenance for harness 1.1.0. The links below resolve to Heroic Labs documentation and upstream source. They informed the [ChatGPT design guide](../chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md), the [installed engineering workflows](../project-template/Docs/Harness/NAKAMA.md) and the [example handoff](../examples/nakama/README.md). Recheck documentation against the version used by each game.

## Multiplayer and lifecycle

| Official source | How it affects the harness |
| --- | --- |
| [Session-based multiplayer](https://heroiclabs.com/docs/nakama/concepts/multiplayer/session-based/) | Separate service discovery and coordination from the game session. Require an explicit assignment and game-server path for external C++ authority. |
| [Authoritative multiplayer](https://heroiclabs.com/docs/nakama/concepts/multiplayer/authoritative/) | Design a runtime match with a registered lifecycle, roster validation, tick budget, dispatch, leave semantics and explicit termination. |
| [Client relayed multiplayer](https://heroiclabs.com/docs/nakama/concepts/multiplayer/relayed/) | Require a host or peer policy, handling for host loss and a clear limit on trusted outcomes. |
| [Matchmaker](https://heroiclabs.com/docs/nakama/concepts/multiplayer/matchmaker/) and [parties](https://heroiclabs.com/docs/nakama/concepts/parties/) | Separate group membership, leader actions, queue ticket, matched callback, join token or ID and confirmed participation. Include cancellation races. |
| [Sessions](https://heroiclabs.com/docs/nakama/concepts/session/) and [C++ SDK guide](https://heroiclabs.com/docs/nakama/client-libraries/cpp/) | Restore and refresh credentials deliberately, test revocation, drive both callback pumps and check teardown under real host conditions. |

## Server extension and deployment

| Official source | How it affects the harness |
| --- | --- |
| [Server runtime](https://heroiclabs.com/docs/nakama/server-framework/introduction/) and [TypeScript runtime](https://heroiclabs.com/docs/nakama/server-framework/typescript-runtime/) | Embedded extensions use Go plugins, Lua modules or compatible JavaScript bundles. Keep C++ authority external. Check runtime and compiler compatibility at deployment. |
| [Hooks](https://heroiclabs.com/docs/nakama/server-framework/introduction/hooks/) and [server-to-server RPC](https://heroiclabs.com/docs/nakama/server-framework/runtime-examples/server-to-server/) | Establish where to validate a request. Distinguish player context from privileged server operations. Keep service credentials out of the client. |
| [Storage engine](https://heroiclabs.com/docs/nakama/concepts/storage/) and [access controls](https://heroiclabs.com/docs/nakama/concepts/storage/permissions/) | Record ownership and rights, identify the trusted writer, use version checks and test concurrent or repeated updates. |
| [Installation](https://heroiclabs.com/docs/nakama/getting-started/install/docker/) and [configuration](https://heroiclabs.com/docs/nakama/getting-started/configuration/) | Pin images, ensure database readiness, run migrations and check the loaded service. Isolate lab endpoints, separate key purposes and plan teardown. |

## Source checks

These snapshots identify the API surface inspected. They were reviewed separately and do not constitute a tested release combination. Choose mutually compatible versions and capture their exact build identities in the game.

- [C++ headers at 1d688b5](https://github.com/heroiclabs/nakama-cpp/tree/1d688b5decbd7e199a5a87815e228a0c12c4d85c/interface/include/nakama-cpp) cover session restoration, client and realtime ticks, refresh, listener ownership, distinct solo and party queue signatures, matched token versus ID, presence and match data. The [upstream README](https://github.com/heroiclabs/nakama-cpp/blob/1d688b5decbd7e199a5a87815e228a0c12c4d85c/README.md) provides build and event-pump context.
- [Go runtime at cc0243d](https://github.com/heroiclabs/nakama-common/blob/cc0243df52a54b5a62f0d6d48b690fe89142c3ac/runtime/runtime.go), [TypeScript declarations](https://github.com/heroiclabs/nakama-common/blob/cc0243df52a54b5a62f0d6d48b690fe89142c3ac/index.d.ts) and [realtime protocol](https://github.com/heroiclabs/nakama-common/blob/cc0243df52a54b5a62f0d6d48b690fe89142c3ac/rtapi/realtime.proto) inform the handler map, lifecycle and wire envelope fields.
- [HTTP mappings at 50fa3bf](https://github.com/heroiclabs/nakama/blob/50fa3bfe5bb7e9b254ac559c9ae44672a68d64b2/apigrpc/apigrpc.proto), [session handling](https://github.com/heroiclabs/nakama/blob/50fa3bfe5bb7e9b254ac559c9ae44672a68d64b2/server/api_session.go), [WebSocket handshake](https://github.com/heroiclabs/nakama/blob/50fa3bfe5bb7e9b254ac559c9ae44672a68d64b2/server/socket_ws.go) and [match pipeline](https://github.com/heroiclabs/nakama/blob/50fa3bfe5bb7e9b254ac559c9ae44672a68d64b2/server/pipeline_match.go) inform the optional PowerShell probe. Recheck bearer header support and the enabled routes on the selected server version.
- [JavaScript socket at c7ae5c9](https://github.com/heroiclabs/nakama-js/blob/c7ae5c9f5123f41d1572668deeeb48a11756e574/packages/nakama-js/socket.ts) provides a host-specific comparison for browser messaging. An approved game must still prove its actual WebAssembly or browser bridge.

The nakama/1 profile, topic names, C++ reservation example, negative controls, protected bindings and loopback-only lab rules are BH engineering choices. They are not Nakama features or guarantees. This release does not vendor the SDKs or install a service. The [verification record](../review/VERIFICATION.md) distinguishes source review from executed tests.
