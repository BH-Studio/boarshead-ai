// Disposable Node host. Refuse imports, unknown capabilities or a changed module.
"use strict";
const [file, session, digest, version, features, seed, ...masks] = process.argv.slice(2);
const bytes = require("node:fs").readFileSync(file);
if (require("node:crypto").createHash("sha256").update(bytes).digest("hex") !== digest)
    throw new Error("Unexpected Wasm build");
const moduleBytes = new WebAssembly.Module(bytes);
if (WebAssembly.Module.imports(moduleBytes).length) throw new Error("Expected zero imports");
const sim = new WebAssembly.Instance(moduleBytes).exports;
console.log("HELLO", sim.protocol(), "wasm", session, digest, sim.features());
if (Number(version) !== sim.protocol() || Number(features) !== sim.features()) process.exit(2);
const state = () => [sim.tick(), sim.x(), sim.ammo(), sim.next_fire()];
console.log("BEGIN", sim.begin_run(Number(seed)), ...state());
for (const [tick, mask] of masks.entries())
    console.log("STEP", sim.consume(tick, Number(mask)), ...state());
console.log("END", sim.stop_run());
