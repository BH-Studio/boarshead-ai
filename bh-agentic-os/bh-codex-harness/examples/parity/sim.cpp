// Test-only integer simulation. Same translation unit for native and import-free Wasm.
#if defined(__wasm__)
#define API(name) extern "C" __attribute__((export_name(#name))) int name
#else
#define API(name) extern "C" int name
#endif

namespace {
int current, position, remaining, ready;
bool active;
}

API(protocol)() { return 1; }
API(features)() { return 15; } // seeded reset, exact step, consumed mask, integer snapshot
API(tick)() { return current; }
API(x)() { return position; }
API(ammo)() { return remaining; }
API(next_fire)() { return ready; }

API(begin_run)(int seed) {
    if (active || seed < 0 || seed > 65535) return -1;
    current = ready = 0;
    position = seed % 17 - 8;
    remaining = 3;
    active = true;
    return seed;
}

API(consume)(int at, int mask) {
    if (!active || at != current || at >= 128 || mask < 0 || mask > 7 || (mask & 3) == 3)
        return -1;
    position += ((mask & 2) != 0) - ((mask & 1) != 0);
    bool can_fire = current >= ready;
#ifdef BH_LATE
    // Mutation control. The opening shot works but an exact cooldown boundary fails.
    can_fire = ready == 0 || current > ready;
#endif
    if ((mask & 4) && remaining && can_fire) {
        --remaining;
        ready = current + 10;
    }
    ++current;
    return mask;
}

API(stop_run)() {
    active = false;
    current = position = remaining = ready = 0;
    return consume(0, 0) == -1 && !tick() && !x() && !ammo() && !next_fire();
}

#if !defined(__wasm__)
// This host uses only the C runtime, even on systems with a separate MSVC STL.
#include <stdio.h>
#include <stdlib.h>

static void snapshot() {
    printf("%d %d %d %d\n", tick(), x(), ammo(), next_fire());
}

int main(int argc, char** argv) {
    if (argc < 7 || argc > 134) return 3;
    printf("HELLO %d native %s %s %d\n", protocol(), argv[1], argv[2], features());
    if (atoi(argv[3]) != protocol() || atoi(argv[4]) != features()) return 2;
    printf("BEGIN %d ", begin_run(atoi(argv[5])));
    snapshot();
    for (int i = 6; i < argc; ++i) {
        printf("STEP %d ", consume(i - 6, atoi(argv[i])));
        snapshot();
    }
    printf("END %d\n", stop_run());
}
#endif
