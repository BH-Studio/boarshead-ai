# BH C++ engineering standard

Use this checklist when writing or reviewing portable game code. Apply the approved project dialect, compiler targets, error policy, style and build system. Changes to those choices or to acceptance checks go to the producer. The [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines) provide background. The rules below stand on their own.

## SOLID review questions

Choose the questions a change can affect. Give a concrete counterexample or test for each material risk. A value type, free function or exhaustive switch can suffice.

| Principle | Question | Check |
| --- | --- | --- |
| Single responsibility | Could changing a HUD label alter damage? | Replay identical inputs with the presenter detached. Compare committed damage. |
| Open-closed | Can the existing rule handle another tuning variant? | Load two definitions and exercise both through the same rule. Extract a Strategy only for differing algorithms. |
| Liskov substitution | Do interchangeable policies preserve eligibility, refusal and tie-breaking guarantees? | Run each against destroyed targets, no candidates and equal scores in reversed order. Different scores may select different eligible targets. |
| Interface segregation | Can a stationary target receive damage without implementing movement? | Compile a consumer with only the damage contract. Remove dependencies that require dummy operations. |
| Dependency inversion | Can the rules run without the browser, graphics or provider SDK? | Build and link a headless consumer. Let the host supply adapters through narrow contracts owned by the portable layer. |

## Construction and variation

Resolve a stable type ID in a validated catalog. Pin its revision for replay and keep it alive while borrowed. A factory function can construct a complete value before registering it. Reject unknown IDs, duplicate definitions and invalid ranges before publishing entities or events. Keep live counters and deadlines per instance. Test two instances and a fresh spawn after mutating the first.

For a Strategy, keep shared eligibility and stable tie-breaking outside a replaceable scoring function. For a Decorator, specify the wrapped operation's lifetime and preserve refusal semantics. If two effects add 5 and double a base of 10, the two orders yield 30 and 25. Test the approved order, removal and reset. Ask the producer to resolve unspecified stacking rules.

## Inspect the affected code

- **Contracts.** Express units, coordinate spaces and ID domains in types or named conversions. Initialize every field. Validate ranges, lengths, enum values, overflow and narrowing before mutating state. Specify the outcome on failure and exercise it.
- **Lifetime.** Prefer values and scoped resource ownership (RAII). Give a resource a single owner unless callers demonstrably share its lifetime. Document borrowed pointers, references and views, especially across container growth, deferred callbacks and shutdown. Cancel subscriptions or invalidate stale callbacks before teardown.
- **Boundaries.** Keep title policy, engine objects, provider SDK types and platform input outside the portable mechanism. Build a real consumer against its public header. Inspect its link dependencies as well as includes. Exchange versioned fields with explicit sizes and encoding across storage, network and host boundaries. Never serialize a raw C++ object layout.
- **Ordering.** Identify the writer of shared data, synchronization and iteration order. Capture immutable inputs per tick. Define tie-breaking when two events compete. Avoid relying on address order, unordered container iteration or which worker finishes first.
- **Failure paths.** Keep errors consistent with the approved target. Contain exceptions within a compatible runtime. Test repeated initialization, partial construction, failed load and teardown where those paths changed.

## Match the check to the risk

| Risk | Evidence to inspect or propose |
| --- | --- |
| Interface or portability regression | Build each claimed target with its pinned settings. Check changed files against the project's formatter and warning policy. Confirm the intended test executable actually ran. |
| Static defect | Use the target's matching compilation database for selected [clang-tidy checks](https://clang.llvm.org/extra/clang-tidy/). Inspect findings such as use after move. Explain any narrow suppression. A missing translation unit leaves a coverage gap. |
| Invalid access or undefined behavior | Where supported, exercise spawn, destroy, restart and failure paths under AddressSanitizer and UndefinedBehaviorSanitizer. Record the instrumented build and exercised cases. |
| Race or shutdown regression | Use a separate supported ThreadSanitizer build for threaded code. Vary interleavings and check cancellation, join and shutdown. |
| WebAssembly bridge | Check lengths, ownership and numeric conversion at the boundary. Reacquire JavaScript views after memory growth. Test both an actual browser host and the native consumer when claiming both. |

Use the [installed C++ diagnostic](../../../../Docs/Harness/CPP.md) only for sources within its supported scope. A single translation unit cannot establish whole-project linkage or runtime safety. Use existing approved tests and bindings. A recommendation does not authorize tool installation, reformatting unrelated code, changing warnings or modifying protected runners. Record exact tool, configuration, build, target, result and gaps. Missing required evidence blocks the claim. An unavailable optional diagnostic remains untested. A clean analysis cannot establish gameplay correctness.
