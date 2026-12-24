# Native C++ and host implementation guide

Resolve APIs against the approved tag in the game's dependency lock. The reference audit used [Nakama C++ SDK](https://github.com/heroiclabs/nakama-cpp/tree/1d688b5decbd7e199a5a87815e228a0c12c4d85c/interface/include/nakama-cpp), including NClientInterface, NSessionInterface, realtime/NRtClientInterface, NRtDefaultClientListener and rtdata/NMatchmakerMatched. Use the [C++ guide](https://heroiclabs.com/docs/nakama/client-libraries/cpp/) for workflow. Header declarations take precedence over translated snippets. Verify the selected release before using any spelling or overload below.

## 1. Build and own the connection

- Inspect compiler, target architecture, linkage, SDK build presets, CRT and library packaging. Pin headers, binaries, transitive dependencies and configuration together. Wire CMake or the game's build system to the actual targets in that release. Avoid inventing imported target names. Verify the runtime loader on a clean host, both Debug and the approved release configuration.
- Expose provider-neutral operations such as sign-in, discover sessions, join, send intent, leave and observe events through framework ports. Define domain error categories and stable opaque IDs. The online layer translates requests and owns the SDK. A host adapter supplies configuration, protected persistence, UI and lifecycle. Inject the port into the server or gameplay via composition. Keep SDK includes private.
- Configure NClientParameters from approved host, TLS, port and client-facing server key. Construct the client using createDefaultClient. Retain client, session, realtime client and listener through their final callbacks. In the reviewed SDK, createRtClient provides the socket client. setListener receives a listener pointer. Give that listener a stable lifetime.
- On a chosen owning thread, call tick on the request client and each active realtime client at a measured cadence even in loading screens, throttled frames and pause states. The upstream example suggests approximately 50 ms. That pump is distinct from the game simulation tick. Monitor queue delay. Dispatch immutable event copies to gameplay and UI. Avoid waiting synchronously on a future whose completion requires the waiting thread.
- For each task capture an operation ID, account and connection generation. Fence the generation on teardown. Stop producing commands, disconnect, drain or discard pending work according to the pinned SDK and release listener ownership safely. Prove repeated initialization and destruction without callbacks reaching a dead scene.

## 2. Identity and tokens

| Condition | Implementation |
| --- | --- |
| Returning player | Load the protected token pair, call restoreSession, check isExpired and isRefreshExpired and compare the expected account. Treat restored data as provisional until validated by the service. |
| Access token near expiry | Serialize one authenticateRefresh operation per account. Replace both tokens atomically on success. Release eligible queued operations once. The reviewed C++ client needs explicit refresh handling. |
| Expired refresh or revoked session | Clear the unusable pair, stop the old socket and return to the approved authentication flow. Distinguish transient service errors from permanent invalidation. |
| New account | Use the approved provider, creation policy and account-link flow. Avoid automatically creating a second account after a transient failure. A guest credential needs recovery or linking before cross-device progression. |
| Sign-out or user switch | Stop queue and match work, leave subscribed resources, disconnect, call sessionLogout as appropriate and clear protected caches even on remote failure. Account for in-flight responses from the previous user. |

Implement provider-specific linking and conflict UX. Handle the case where a Steam or platform account is already bound elsewhere. Do not use an arbitrary client-provided custom ID as proof of a trusted real-world identity. Never include server runtime HTTP credentials or privileged writes in the client.

## 3. Realtime and discovery

In the reviewed C++ SDK, setConnectCallback, setDisconnectCallback and setErrorCallback report socket state. Register setMatchmakerMatchedCallback, setMatchPresenceCallback and setMatchDataCallback before sending a ticket or join. Add applicable party or notification handlers. The connect call receives the session and a status preference. Confirm transport and codec against the host and pinned SDK.

| Operation | SDK mapping and invariants |
| --- | --- |
| Direct relay | createMatch establishes the creator's participation. Share the returned ID through the approved invite channel. Other clients call joinMatch with metadata. Validate self and initial presences. |
| Listing | Use the API client's listMatches, with approved size, authoritative filter, label or query. Treat the list as an observation. The server still decides admission. Handle stale or full results. |
| Solo queue | addMatchmaker receives minCount, maxCount, query, string and numeric properties and countMultiple before callbacks in the audited C++ overload. Store the returned ticket. removeMatchmaker cancels that ticket. Validate these positions in your build. |
| Parties | createParty, joinParty and the listener's presence, leader, join request, data and close events maintain the ephemeral roster. The leader calls addMatchmakerParty with partyId, query, minCount, maxCount, string and numeric properties and countMultiple. The query position differs from the solo call. Cancel through removeMatchmakerParty with the party ID and returned ticket. All members handle matched events. Reconcile leadership and queue ownership on departure. |
| Matched result | Match the callback to a current ticket and generation. For a relayed result with token, use joinMatchByToken. For a Nakama-authoritative match ID, use joinMatch with approved metadata. Reject mismatched authority or ambiguous response. A matchmaker ticket is never a join credential. |
| Dedicated assignment | Follow the approved control protocol. A lobby ID can name a Nakama coordination match. Fetch a user-bound reservation, validate compatibility, connect over the game transport and complete the headless server handshake. Do not send simulation inputs to a lobby or assume a relayed token grants admission to the C++ process. |

Handle the race where cancellation precedes ticket acknowledgement or arrives after a match was found. Remember the request generation, remove late tickets when still valid and explicitly decline or release late assignments. A disconnected queue request is no longer pending on the service. Requeue only under the approved policy. Distinguish party membership from match membership.

## 4. Active match and recovery

- Maintain a map of connection presences keyed by session, with a separate account mapping. Merge the initial self and roster with queued join and leave events. A second login or replacement session must not remove the current connection when an old leave arrives.
- For Nakama match traffic, use sendMatchData with the approved opcode and bytes. The inspected C++ API accepts optional destination presences. Validate all received sizes, versions, sender roles and opcodes before decoding. Keep session data outside deterministic state. Distinguish the SDK's binary bytes from any base64 encoding used by a JSON transport. A send is not a game acknowledgement.
- Queue input as intent with stable request IDs, sequence and tick. On snapshot, replace the baseline, remove acknowledged intent and replay only still-eligible local inputs. On a gap or invalid base, request a full resync. Rate-limit retries and bound buffered data. A player becomes active only after baseline synchronization.
- On socket loss, invalidate the generation, freeze irreversible actions, refresh or authenticate as needed, reconnect with bounded backoff and jitter, re-establish subscriptions and request a new admission or rejoin. Preserve the distinction between losing the Nakama socket and losing the gameplay connection. Define recovery for each independently.
- Restore approved social features. For chat, establish membership, subscribe, paginate history with cursors, handle edits, deduplicate message IDs and honor block and moderation policy. Reconcile friend, group, party and notification state after reconnect. Persist cursor scope per account and channel.

## 5. Platform seams

| Host | Required integration test |
| --- | --- |
| Native C++ | Compile and link the actual dependency, exercise both callback pumps, disconnect during load and verify repeated shutdown under a memory diagnostic. |
| Browser and WebAssembly | Prefer an approved JavaScript SDK bridge when native transport support is unavailable. Specify byte ownership, promise cancellation, page visibility, secure WebSocket policy and reload behavior. Test a real browser and host origin. |
| Unity | Use an explicitly approved managed SDK or C ABI adapter. Own callbacks on the right thread, cancel scene-bound work and test reload, suspend and resume. |
| Unreal | Use an approved plugin or external integration module. Bind and unbind delegates with object lifetime. Test packaged builds and travel across maps. |
| Mobile and consoles | Verify each approved SDK and storefront flow independently. Exercise suspend, token expiry, account switching and platform restrictions. Keep restricted materials private. |

Choose exactly one owner for a host's live socket. A C++ core and a host SDK must not silently open parallel sessions. See the official [JavaScript](https://heroiclabs.com/docs/nakama/client-libraries/javascript/), [Unity](https://heroiclabs.com/docs/nakama/client-libraries/unity/) and [Unreal](https://heroiclabs.com/docs/nakama/client-libraries/unreal/) guides.
