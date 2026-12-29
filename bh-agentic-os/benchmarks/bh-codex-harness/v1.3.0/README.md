# BH 1.3.0 · Offline Three.js fixture dependency

This directory supplies the pinned local browser build for the [optional playtest pilot](../../../bh-codex-harness/examples/playtest/README.md). It is separate from the frozen v1.2.0 Raven suite. No files here are installed into production games.

- [Three.js r160](https://github.com/mrdoob/three.js/blob/r160/build/three.min.js) is preserved from the studio playtest review kit under its [MIT license](THREE-LICENSE.txt). Keep the notice with copies. This legacy build is for repeatable local testing only.
- SHA-256 of `three.min.js` is `170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa`.
- Run the [driver](../../../bh-codex-harness/examples/playtest/run_pilot.py) from the harness distribution. Store receipts, screenshots, traces and private paths outside the repository.
