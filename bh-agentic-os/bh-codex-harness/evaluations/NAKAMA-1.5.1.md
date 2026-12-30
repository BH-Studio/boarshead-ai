# Nakama LAN validation plan · 1.5.1

Use a disposable checkout and private result directories. The [operator procedure](../project-template/Docs/Harness/NAKAMA-LAN.md) is opt-in. Ordinary regression tests must not require a live target or keys. Keep a real-service qualification separate from the offline suite and from any test of a studio workstation.

## Execute the plan

From the distribution directory use Python 3.12+ with assertions enabled.

~~~powershell
python -B verify_release.py
python -B -m unittest discover -s tests -p 'test_nakama*.py' -v
python -B -m unittest discover -s tests -v
~~~

On a clean native Windows checkout the [release validator](WINDOWS-1.4.1.md) can run the full regression suite, upgrade, process and browser steps together. It cannot initiate a live Nakama run.

| ID | Check | Required result |
| --- | --- | --- |
| N1 | [Endpoint and credential constraints](../tests/test_nakama_lan.py) | Reject invalid host, wrong port, hostname, mismatch, credential fields, duplicate keys, non-local and linked profile paths, redirects and reused evidence. Default health has no credential or account operation. Missing prerequisites prevent authentication. |
| N2 | [Identity and cleanup](../tests/test_nakama_lan.py) | Require a new account, recheck the identity after refresh and before deletion, refuse foreign identities and preserve a private journal. Exercise lost response, interrupt, failed self-deletion and uncertain absence. Never declare success if cleanup remains unresolved. |
| N3 | [Realtime controls](../tests/test_nakama_wire.py) | Match user, session, match ID, payload and opcode. Reject stale rejoin, wrong membership or leave, malformed input, replay under another user, unexpected responses and oversized messages. Confirm two deliveries with one receiver application and closed sockets. |
| N4 | [Private evidence](../project-template/Tools/BH/nakama_lan.py) | Verify the original manifest digest, exact file membership and bytes offline. Reject a replacement, extra file and wrong manifest. Check test output for sensitive fields. A verified failed record remains a failure. |
| N5 | Disposable Nakama and PostgreSQL | Create a fresh local lab with one private API and no public listener. Verify health with zero user changes. Run a confirmed relay once. In this disposable lab alone, independently count inserted and deleted test identities, verify the starting user count was restored and remove the lab. Repeat on an isolated private address through the PowerShell wrapper. Do not access a studio database or admin interface. |
| N6 | Regression | Match the full inventory including all 155 prior cases. Exercise Windows PowerShell, the original loopback tests, process management, links, CRLF, browser evidence, flight, native and Wasm replay. Run 1.5.0 → 1.5.1 with customization and byte-exact rollback. Verify the current operator manual and distribution links. |
| N7 | Workstation follow-up | Verify approved host, release, private profile, API reachability, consent, disposable credentials, fresh outputs and rechecked cleanup on the designated LAN. Report this independently. Hosted test results do not certify a workstation, its routing or the intended service. |

Record each status and the first failed stage. A skip or missing capability cannot be counted as a pass. Keep gameplay authority, account persistence, rendering and performance claims separate. See the [release record](../review/VERIFICATION.md) for executed results.
