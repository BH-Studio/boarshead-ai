#pragma once
#include <algorithm>
#include <cmath>

namespace lab {
struct Input {
    float strafe = 0;
    bool resume = false;  // South or Enter
    bool brake = false;   // South or Space
};

enum class Mode { WaitNeutral, Ready, WaitRelease, Fly };

struct State {
    Mode mode = Mode::Fly;
    int neutral = 0;
    int tick = 0;
    double x = 0;
    float speed = 0;

    void suspend() {
        mode = Mode::WaitNeutral;
        neutral = 0;
    }

    // Input clock continues while the simulated clock is frozen.
    void sample(Input input) {
        const bool idle = !input.resume && !input.brake && !input.strafe;
        switch (mode) {
        case Mode::WaitNeutral:
            neutral = idle ? neutral + 1 : 0;
            if (neutral == 9) mode = Mode::Ready;
            return;
        case Mode::Ready:
            if (input.resume && !input.strafe) mode = Mode::WaitRelease;
            else if (!idle) suspend();
            return;
        case Mode::WaitRelease:
            if (idle) mode = Mode::Fly;
            return;
        case Mode::Fly:
            speed = input.brake ? 0.f : std::clamp(input.strafe, -1.f, 1.f);
            x = std::clamp(x + speed / 60.0, -7.0, 7.0);
            ++tick;
            return;
        }
    }
};

struct Recovery {
    bool blocked8 = false;
    bool resume9 = false;
    bool fresh = false;
};

inline Recovery exercise_recovery(State& s) {
    const auto initial = s;
    const auto frozen = [&] {
        return initial.tick == s.tick && initial.x == s.x && initial.speed == s.speed;
    };
    s.suspend();
    s.sample({1});  // Held input on return
    for (int i = 0; i < 8; ++i) s.sample({});
    Recovery result;
    result.blocked8 = s.mode == Mode::WaitNeutral && frozen();
    s.sample({});
    result.resume9 = s.mode == Mode::Ready && frozen();
    s.sample({0, true, true});
    s.sample({0, true, true});
    const bool consumed = s.mode == Mode::WaitRelease && frozen();
    s.sample({});
    result.fresh = consumed && s.mode == Mode::Fly && frozen();
    return result;
}
} // namespace lab
