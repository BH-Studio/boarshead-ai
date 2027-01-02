// Portable regression test. No window, graphics or physical input is involved.
#include "controls.hpp"
#include <iostream>

namespace {
bool verify() {
    lab::State s;
    for (int i = 0; i < 60; ++i) s.sample({1});
    if (s.tick != 60 || std::abs(s.x-1) > 1e-9 || s.speed != 1) return false;

    const auto report = lab::exercise_recovery(s);
    if (!report.blocked8 || !report.resume9 || !report.fresh || s.tick != 60) return false;
    for (int i = 0; i < 60; ++i) s.sample({1});
    if (s.tick != 120 || std::abs(s.x-2) > 1e-9) return false;

    // Eight neutral intervals followed by a premature South must reset the count.
    s.suspend();
    for (int i = 0; i < 8; ++i) s.sample({});
    s.sample({0, true, true});
    for (int i = 0; i < 8; ++i) s.sample({});
    if (s.mode != lab::Mode::WaitNeutral || s.tick != 120) return false;
    s.sample({});
    if (s.mode != lab::Mode::Ready) return false;
    // A bump during Resume cannot become motion until everything returns to neutral.
    s.sample({0, true, true});
    s.sample({-1});
    if (s.mode != lab::Mode::WaitRelease || s.speed != 1 || s.tick != 120) return false;
    s.sample({});
    s.sample({-1});
    if (s.tick != 121 || s.speed != -1 || std::abs(s.x - (2 - 1./60)) > 1e-9) return false;
    s.sample({1, true, true});
    return s.tick == 122 && s.speed == 0 && std::abs(s.x - (2 - 1./60)) < 1e-9;
}
}

int main() {
    if (!verify()) {
        std::cerr << "Control recovery or axis regression\n";
        return 1;
    }
    std::cout << "PASS Windows lab control model\n";
    return 0;
}
