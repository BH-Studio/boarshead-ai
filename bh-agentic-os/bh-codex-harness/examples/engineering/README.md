# C++ diagnostic controls

Run from the harness distribution in a trusted checkout with the native toolchain on a reviewed PATH. The default checks a clean conversion and requires the compiler to identify an ignored parameter. It needs Python 3.12+ and a C++17 compiler. No game, model call, network access or package installation is involved.

~~~powershell
python -B examples/engineering/run.py --compiler clang++
python -B examples/engineering/run.py --compiler clang++ --tidy
~~~

Use `--compiler g++` for GCC. Add either or both optional runtime checks where the toolchain supports them.

~~~powershell
python -B examples/engineering/run.py --compiler g++ --ubsan --asan
~~~

| Option | Control that must pass | Fault the check must identify |
| --- | --- | --- |
| Default | Explicit conversion, parameter consumed | An unused parameter promoted to a compiler error |
| `--tidy` | Read-only pointer preserved, all three checks available | A C-style cast discarding const, flagged by [Type.4](https://clang.llvm.org/extra/clang-tidy/checks/cppcoreguidelines/pro-type-cstyle-cast.html) |
| `--ubsan` | Addition stays within the signed integer range | Signed integer overflow |
| `--asan` | Read at the first valid index | A one-element heap overrun |

The runtime options compile and execute only the built-in tiny controls in a temporary directory. Each sanitizer uses a separate native build. The ASan control measures heap bounds and disables leak detection for that single fixture so it can run under process tracing. Test leaks separately on an appropriate host. These controls establish diagnostic sensitivity on the selected host. They do not test any game code.

Check the final process exit. Exit 0 covers every requested pair, 1 indicates an unexpected control outcome, 2 indicates a missing tool or capability, and 3 indicates a tool, runtime or evidence error. An unrelated crash cannot satisfy the named fault. Save the printed driver hashes with the local run. See the [installed C++ diagnostic](../../project-template/Docs/Harness/CPP.md) for a game check.
