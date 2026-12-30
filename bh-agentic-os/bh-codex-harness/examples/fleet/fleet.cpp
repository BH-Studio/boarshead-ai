// Synthetic C++17 simulation. Fixed IDs and small integer ranges belong to the lab.
// The tiny command-line host uses the C runtime so it needs no engine or C++ runtime library.
#include <stdio.h>

namespace {
enum class Fault { clean, unknown_type, unstable_tie, wrong_policy, shared_damage,
                   cull_shot, hud_authority, stale_hud, repeated_hit };
#ifndef BH_FLEET_FAULT
#define BH_FLEET_FAULT clean
#endif
constexpr Fault fault = Fault::BH_FLEET_FAULT;
constexpr int none = 0;  // Only positive ship IDs are valid.

struct ShipDef { int type_id, max_hull; };
struct Ship { int id, type_id, hull, range; };

bool spawn(const ShipDef& def, int type_id, int id, int range, Ship& out) {
    if ((fault != Fault::unknown_type && def.type_id != type_id) ||
        def.max_hull <= 0 || id <= 0 || range < 0) return false;
    out = {id, type_id, def.max_hull, range};
    return true;
}

using Fleet = Ship[2];
using Score = int (*)(const Ship&);
int nearest(const Ship& s) { return s.range; }
int weakest(const Ship& s) { return fault == Fault::wrong_policy ? s.range : s.hull; }

// Both strategies use the same eligibility and stable tie-breaking rules.
int choose(const Fleet& fleet, Score score) {
    int best_id = none, best = 0;
    for (const Ship& s : fleet) {
        if (s.hull <= 0) continue;
        const int value = score(s);
        if (best_id == none || value < best ||
            (fault != Fault::unstable_tie && value == best && s.id < best_id)) {
            best_id = s.id;
            best = value;
        }
    }
    return best_id;
}

struct Match {
    Fleet ships{};
    int in_flight = none;
    int hits = 0;

    void step() {
        if (in_flight == none) {
            if (fault == Fault::repeated_hit) ++hits;
            return;
        }
        const int target_id = in_flight;
        in_flight = none;
        for (Ship& s : ships) {
            if (s.id != target_id || s.hull <= 0) continue;
            s.hull = s.hull > 10 ? s.hull - 10 : 0;
            if (fault == Fault::shared_damage) ships[0].hull = ships[1].hull;
            ++hits;
            return;
        }
    }
};

// A presenter can keep its copy across ticks. It has no reference to the match.
struct Snapshot { int a, b, hits, target; };
Snapshot snapshot(const Match& m) {
    return {m.ships[0].hull, m.ships[1].hull, m.hits, m.in_flight};
}

struct Hud {
    int a = -1, b = -1;
    bool tracer = false;
    void show(Snapshot value, bool on_screen) {
        a = value.a;
        b = value.b;
        tracer = value.target != none && on_screen;
    }
};

enum class View { headless, visible, culled, late };

void trial(const char* policy, Score score, const char* label, View view) {
    const ShipDef def{7, 100};
    Match m{};
    if (!spawn(def, 7, 1, 5, m.ships[0]) || !spawn(def, 7, 2, 12, m.ships[1])) return;
    m.ships[1].hull = 80;
    m.in_flight = choose(m.ships, score);
    const Snapshot before = snapshot(m);

    Hud display{};
    Hud* hud = view == View::visible || view == View::culled ? &display : nullptr;
    if (hud) hud->show(before, true);
    const int started = display.tracer;
    if (view == View::culled && hud) {
        hud->show(before, false);
        if (fault == Fault::cull_shot) m.in_flight = none;
    }
    const int visible = display.tracer;

    if (fault != Fault::hud_authority || hud) m.step();
    const Snapshot after = snapshot(m);
    if (view == View::late) hud = &display;
    if (hud && !(view == View::late && fault == Fault::stale_hud)) hud->show(after, false);
    m.step();
    const Snapshot idle = snapshot(m);
    Ship fresh{};
    if (!spawn(def, 7, 3, 1, fresh)) return;

    printf("%s %s %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n",
           policy, label, before.a, before.b, before.hits, before.target, started, visible,
           after.a, after.b, after.hits, after.target, display.a, display.b,
           idle.a, idle.b, idle.hits, idle.target, fresh.hull);
}

void exercise(const char* policy, Score score) {
    Fleet tied{{2, 7, 100, 5}, {1, 7, 100, 5}};
    Fleet reverse{tied[1], tied[0]};
    const int first = choose(tied, score), second = choose(reverse, score);
    reverse[0].hull = 0;
    const int survivor = choose(reverse, score);
    reverse[1].hull = 0;
    printf("%s select %d %d %d %d\n", policy, first, second, survivor, choose(reverse, score));
    trial(policy, score, "headless", View::headless);
    trial(policy, score, "visible", View::visible);
    trial(policy, score, "culled", View::culled);
    trial(policy, score, "late", View::late);
}
} // namespace

int main() {
    Ship candidate{};
    const bool created = spawn({7, 100}, 99, 3, 1, candidate);
    printf("spawn %d %d %d\n", created, candidate.id, candidate.hull);
    exercise("nearest", nearest);
    exercise("weakest", weakest);
    return 0;
}
