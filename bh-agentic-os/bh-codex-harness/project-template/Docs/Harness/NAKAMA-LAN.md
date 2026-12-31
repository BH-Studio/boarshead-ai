# Nakama LAN validation · 1.6.1.1

Use this optional workstation procedure for an explicitly approved development service. It is independent of game verification, installation and chat startup. No running game or model is needed. The existing [loopback-only probe](NAKAMA.md) and its binding remain unchanged.

**Scope and consent.** Health sends one unauthenticated GET. The full check can create two new custom accounts and delete just those accounts. Use it only where both actions are authorized. Creation, deletion and hooks may have side effects such as log entries. Stop if a game, server or network is shared with real users, if the server is ambiguous, or if test accounts are inappropriate. Neither mode opens the console, alters a service configuration, accesses a database or starts a server.

**Transport.** This release supports unencrypted HTTP and WebSockets only on a trusted, isolated development network. The server key and session tokens cross the network in cleartext. Confirm the endpoint out of band. Use a disposable test service and a development-only socket.server_key. Do not use a console password, runtime key or production key. Never put credentials in the profile, a prompt, a command, a repository, a screenshot or a log.

## 1. Prepare the operator profile

Start in the distribution root in PowerShell 7.2+ with native Python 3.12+ and assertions enabled. In an installed game set `$probe` to `Tools/BH/nakama_lan.py`. The optional PowerShell launcher stays in the studio distribution. Keep files local and private outside Git and cloud sync. Use absolute paths without links, junctions or path traversal.

~~~powershell
$hostIp = Read-Host 'Approved private IPv4 address'
$lab = Join-Path $HOME ('bh-lan-' + [guid]::NewGuid().ToString('N'))
$profilePath = "$lab.json"
@{version=1; host=$hostIp; port=7350; allow_plaintext=$true} |
  ConvertTo-Json | Set-Content -LiteralPath $profilePath -Encoding utf8NoBOM
$probe = 'project-template/Tools/BH/nakama_lan.py'
$target = @('--profile', $profilePath, '--endpoint', "$($hostIp):7350")
~~~

Read the profile back and compare the address to the authorized game server. Use only the four fields shown. The probe rejects unapproved endpoints, URLs, DNS names, public addresses, unexpected ports, duplicate fields and extra settings. The permitted hosts are literal RFC 1918 IPv4 addresses with last octet 1–254, plus 127.0.0.1 for a local lab. Only the game API on 7350 is eligible. The explicit endpoint must match. The clients disable proxies and do not follow redirects.

## 2. Check health first

~~~powershell
python -I -B $probe @target --out "$lab-health"
if ($LASTEXITCODE) { throw 'Stop and inspect health evidence' }
~~~

The expected response is HTTP 200 and an empty JSON object from `/healthcheck`. Record the printed manifest SHA-256 separately and run the offline verification in step 4. A health pass confirms reachability. Stop here if you lack approval for account creation and self-deletion.

## 3. Run a single disposable relay

Use an isolated environment. Install the pinned client before making any key available. No package or browser installation is needed for health or offline verification. If a trusted interpreter already has the specified package, set `$py` to its absolute path and skip installation.

~~~powershell
python -I -B -m venv "$lab-venv"
if ($LASTEXITCODE) { throw 'Environment setup failed' }
$py = Join-Path "$lab-venv" 'Scripts/python.exe'
& $py -I -B -m pip --isolated install --disable-pip-version-check --only-binary=:all: 'websockets==16.0'
if ($LASTEXITCODE) { throw 'WebSocket client setup failed' }
~~~

Run the following command in a private interactive terminal. It asks for the development server key with input hidden. Omit `--prompt-key` only when the current process already receives the key privately through `BH_NAKAMA_TEST_KEY`. Do not enable shell tracing. Do not pass both sources. The key is never a CLI argument. Preserve the exit code and printed manifest digest.

~~~powershell
& $py -I -B $probe @target --out "$lab-relay" --confirm-disposable --prompt-key
$relayExit = $LASTEXITCODE
~~~

The [account driver](../../Tools/BH/nakama_lan.py) checks health, creates two random identities, verifies each new account, refreshes both sessions and checks identity continuity. The [relay client](../../Tools/BH/nakama_wire.py) verifies a two-way exchange in one relayed match. It disconnects B, observes departure, reconnects B under the same account with a new socket session, rejoins the same match and resends one command. The synthetic receiver must see two copies and apply the command once. Both peers leave and close their sockets.

In a cleanup block the driver rechecks ownership of each positively created account using its own bearer token, custom identifier, generated username and verified user ID when available. It requests self-deletion and checks that authentication with creation disabled reports the identity missing. A failed check on one account does not prevent a cleanup attempt for the other. A failed response during account creation may leave ownership uncertain. The driver never deletes by username or by reading an older report. No retries or broad cleanup are performed.

## 4. Recheck evidence offline

~~~powershell
$digest = Read-Host 'Original relay manifest SHA-256'
python -I -B $probe --verify "$lab-relay" --manifest-sha256 $digest
if ($LASTEXITCODE) { throw 'Hold the result and inspect private evidence' }
~~~

Use the corresponding directory and original digest for each run. The manifest covers exactly `summary.json` and `cleanup.json`. The summary includes a run ID, scope, tools and configuration digests, status, stages, observations and account totals. The cleanup journal privately records generated usernames before each creation attempt. Do not share it. A saved hash helps detect later changes. It cannot attest to the honesty of the service or local process. Keep the original console digest separately from the evidence.

| Exit | Interpretation |
| --- | --- |
| 0 | PASS for the named mode. Relay requires three sockets, two matching command deliveries, one application, two creations, two confirmed removals and clear cleanup. |
| 2 | BLOCKED by missing prerequisites, unavailable service or incorrect arguments. No automatic retry. |
| 3 | HOLD. A measurement, local safeguard, ownership, cleanup or evidence condition is unresolved. Missing or incomplete output also requires review. |

If an account may remain, **stop**. Preserve the private journal and have the service owner reconcile only that run's unresolved records before another attempt. A hard interruption can occur before a manifest is written. Do not use the admin console or database for automated cleanup. Once evidence is secured, the temporary interpreter can be retired. Use a fresh directory for any separately authorized new run.

## Operator shortcut

In the studio distribution, `validate_nakama.ps1` wraps one of the two modes, stores the original digest in a sibling file named after the output directory with a .sha256 suffix, and immediately rechecks the result. Use the [Python procedure](../../Tools/BH/nakama_lan.py) or this wrapper once per mode. Do not run both against the same service as separate trials. On Windows use PowerShell 7 with `-NoProfile`. Pass `-UseProcessKey` only for a securely pre-provisioned key and only together with `-ConfirmDisposable`. Otherwise the confirmed relay prompts privately in an interactive terminal.

Neither this procedure nor the older test proves server-side deduplication, damage authority, game SDK integration, matchmaking, durability, capacity, encryption or a game milestone. Use separate approved game-specific measurements for those claims.
