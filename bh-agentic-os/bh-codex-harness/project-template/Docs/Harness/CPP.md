# Portable C++ diagnostics

Use this optional [checker](../../Tools/BH/cpp_quality.py) for one reviewed C++17 translation unit that builds without custom definitions, include paths or generated dependencies. It performs syntax and diagnostic checks only. It never links or executes the game. For other language versions, engine SDKs or target flags, use the project's existing approved build and a separately reviewed adapter. Keep link, runtime and gameplay checks separate.

From the game root, substitute the actual source path. Use forward slashes. Review the source, headers and toolchain first. A compiler can read files referenced by the source. Use the [local runner precautions](RUNNERS.md) and a disposable, low-privilege environment.

~~~powershell
python -B Tools/BH/cpp_quality.py Source/Flight.cpp --compiler clang++
python -B Tools/BH/cpp_quality.py Source/Flight.cpp --compiler clang++ --tidy
~~~

Choose `clang++` or `g++` from a trusted PATH. The checker reads a single project-relative `.cpp`, `.cc` or `.cxx` file of at most 1 MiB. It uses `-std=c++17 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror -fsyntax-only`. The optional clang-tidy step checks availability before scanning and uses an explicit configuration and literal compiler arguments. It accepts no package-supplied flags or compilation database.

| Check | Review question |
| --- | --- |
| `bugprone-use-after-move` | Does a caller keep using a resource after ownership has moved? |
| `cppcoreguidelines-pro-type-cstyle-cast` | Is the intended conversion explicit and safe for the actual range? |
| `performance-for-range-copy` | Does iteration copy an expensive value unnecessarily? |

Use the [engineering reference](../../.agents/skills/bh-game-programming-patterns/references/CPP.md) for ownership, lifecycle and architectural checks that require judgment. Read diagnostics before changing code. Keep project-specific suppression decisions explicit.

## Bind a game check

After a trusted manual run, independently verify the reported tool hashes against your approved installation. Only the coordinator binds a check. The following PowerShell example assumes the named source and the two approved tools exist. Replace the literal hash placeholders with the verified lowercase SHA-256 values before binding.

~~~powershell
$cxx = 'VERIFIED_COMPILER_SHA256'
$tidy = 'VERIFIED_TIDY_SHA256'
python -B Tools/BH/bh.py bind FlightCpp python --timeout 120 --input Tools/BH/cpp_quality.py --input Tools/BH/process_guard.py --input Tools/BH/common.py '--' -B Tools/BH/cpp_quality.py Source/Flight.cpp --compiler clang++ --compiler-sha256 $cxx --tidy --tidy-sha256 $tidy
~~~

Use K13 check kind `output`, runner `FlightCpp`, minimum 2 and expected lines `cpp.warnings` and `cpp.tidy`. For an approved compiler-only check, omit both tidy options and require just `cpp.warnings` with minimum 1. Keep the adapter and its supporting files protected. The game source is part of the candidate. A driver pin does not cover its full toolchain or headers. Keep those stable in the reviewed environment.

The helper emits passing labels only when all requested checks pass. Exit 1 reports a source diagnostic, 2 reports missing capability and 3 reports invalid input, drift, timeout or tool error. Each invocation allows up to 30 seconds per tool process and accepts up to 64 KiB of combined diagnostics per call. Tool and source digests and raw diagnostics go to local stderr. Keep them private. A standalone run is diagnostic. Only a fresh coordinator receipt for the approved candidate counts toward the milestone.
