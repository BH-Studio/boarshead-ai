# BH C++ engineering standard

Use this checklist when writing or reviewing portable game code. Apply the approved project dialect, compiler targets, error policy, style and build system. Changes to those choices or to acceptance checks go to the producer. The [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines) provide background. The rules below stand on their own.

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
