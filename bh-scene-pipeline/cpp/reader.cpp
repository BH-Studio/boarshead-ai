// Read a prevalidated bh.scene/1 file. Standard C++17 and nlohmann/json only.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <nlohmann/json.hpp>

namespace bh {
using Json = nlohmann::json;
using Vec = std::array<double, 3>;
using Quat = std::array<double, 4>;

void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}

template<std::size_t N = 3>
std::array<double, N> numeric(const Json& input) {
    require(input.is_array() && input.size() == N, "invalid vector length");
    std::array<double, N> out{};
    for (std::size_t i = 0; i < N; ++i) {
        require(input.at(i).is_number(), "expected number");
        out[i] = input.at(i).get<double>();
        require(std::isfinite(out[i]) && std::abs(out[i]) <= 1e6, "invalid component");
    }
    return out;
}

Vec positive(const Json& value) {
    auto out = numeric(value);
    for (auto x : out) require(x >= 1e-6, "invalid size or scale");
    return out;
}

Vec sub(Vec a, Vec b) { return {a[0]-b[0], a[1]-b[1], a[2]-b[2]}; }
Vec add(Vec a, Vec b) { return {a[0]+b[0], a[1]+b[1], a[2]+b[2]}; }
Vec mul(Vec a, double s) { return {a[0]*s, a[1]*s, a[2]*s}; }
Vec cross(Vec a, Vec b) {
    return {a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]};
}
Vec rotate(Quat q, Vec v) {
    Vec u{q[0], q[1], q[2]};
    auto t = mul(cross(u, v), 2);
    return add(v, add(mul(t, q[3]), cross(u, t)));
}

struct Pose {
    Vec position, scale;
    Quat q;

    explicit Pose(const Json& row, bool marker = false)
        : position(numeric(row.at("position"))),
          scale(marker ? Vec{1,1,1} : positive(row.at("scale"))),
          q(numeric<4>(row.at("rotation"))) {
        double norm = 0;
        for (auto x : q) norm += x*x;
        norm = std::sqrt(norm);
        require(std::abs(norm-1) <= 1e-5, "invalid quaternion");
        for (auto& x : q) x /= norm;
    }

    Vec local(Vec world) const {
        Vec v = rotate({-q[0],-q[1],-q[2],q[3]}, sub(world, position));
        for (int i = 0; i < 3; ++i) v[i] /= scale[i];
        return v;
    }
    Vec front() const { return rotate(q, {0,0,-1}); }
};

struct Box {
    std::string owner;
    Vec center, size;
};

struct Scene {
    std::map<std::string, Pose> placements, markers;
    std::map<std::string, std::string> assets, types;
    std::map<std::string, Box> boxes;

    explicit Scene(const Json& root) {
        require(root.at("format") == "bh.scene/1", "unsupported scene format");
        std::set<std::string> ids{root.at("id").get<std::string>()}, known;
        auto id = [&](const Json& row) {
            auto s = row.at("id").get<std::string>();
            require(!s.empty() && ids.insert(s).second, "empty or duplicate ID " + s);
            return s;
        };
        for (const auto* k : {"assets", "placements", "markers", "collisions"})
            require(root.at(k).is_array(), std::string("expected array ") + k);
        for (const auto& row : root.at("assets")) known.insert(id(row));
        for (const auto& row : root.at("placements")) {
            auto key = id(row);
            assets[key] = row.at("asset").get<std::string>();
            require(known.count(assets.at(key)), "unknown asset " + key);
            placements.emplace(key, Pose(row));
        }
        for (const auto& row : root.at("markers")) {
            auto key = id(row);
            types[key] = row.at("type").get<std::string>();
            require(types[key] == "spawn" || types[key] == "dock", "unknown marker " + key);
            markers.emplace(key, Pose(row, true));
        }
        for (const auto& row : root.at("collisions")) {
            auto key = id(row);
            auto owner = row.at("owner").get<std::string>();
            require(row.at("type") == "box" && placements.count(owner), "invalid box " + key);
            boxes.emplace(key, Box{owner, numeric(row.at("center")), positive(row.at("size"))});
        }
    }

    // Transform both endpoints into each owner's local frame. The segment
    // parameter survives rotation and nonuniform scale. Return the nearest hit.
    Json trace(Vec start, Vec finish) const {
        double best = 2;
        Json result = nullptr;
        for (const auto& [id, box] : boxes) {
            const auto& owner = placements.at(box.owner);
            Vec a = sub(owner.local(start), box.center);
            Vec delta = sub(sub(owner.local(finish), box.center), a);
            double lo = 0, hi = 1;
            for (int i = 0; i < 3; ++i) {
                const double half = box.size[i] / 2;
                if (std::abs(delta[i]) < 1e-12) {
                    if (std::abs(a[i]) > half) hi = -1;
                } else {
                    auto t0 = (-half - a[i]) / delta[i], t1 = (half - a[i]) / delta[i];
                    lo = std::max(lo, std::min(t0,t1));
                    hi = std::min(hi, std::max(t0,t1));
                }
                if (hi < lo) break;
            }
            if (hi >= lo && lo < best) {
                best = lo;
                result = {{"id", id}, {"owner", box.owner},
                          {"point", add(start, mul(sub(finish,start), lo))}};
            }
        }
        return result;
    }

    Json observe() const {
        Json p = Json::object(), m = Json::object(), b = Json::object();
        for (const auto& [k,v] : placements)
            p[k] = {{"asset",assets.at(k)}, {"position",v.position}, {"front",v.front()},
                    {"rotation",v.q}, {"scale",v.scale}};
        for (const auto& [k,v] : markers)
            m[k] = {{"type",types.at(k)}, {"position",v.position}, {"rotation",v.q}};
        for (const auto& [k,v] : boxes)
            b[k] = {{"owner",v.owner}, {"center",v.center}, {"size",v.size}};
        return {{"placements",p}, {"markers",m}, {"collisions",b},
                {"hit",trace({-3,0,1},{-3,0,-4})}, {"miss",trace({0,0,1},{0,0,-4})}};
    }
};

void close(Vec actual, Vec expected, const std::string& key, double epsilon=0.001) {
    Vec d = sub(actual, expected);
    require(std::hypot(d[0],d[1],d[2]) <= epsilon, "unexpected " + key);
}

void pilot(const Scene& s, const Json& result, bool edited) {
    require(s.placements.size()==5 && s.boxes.size()==4 && s.markers.size()==2, "pilot counts");
    const std::map<std::string, Vec> expected{
        {"module_a",{-3,0,-2}}, {"module_b",{3,0,-2}},
        {"module_c",{-3,0,-8}}, {"module_d",{3,0,-8}}, {"beacon_a",{7,0,-5}}};
    for (const auto& [key, center] : expected) {
        const auto& p = s.placements.at(key);
        close(p.position, center, key);
        close(p.scale, {1,1,1}, key+" scale", 1e-6);
        close(p.front(), key=="module_d" ? Vec{-1,0,0} : Vec{0,0,-1}, key+" front", 1e-5);
        close(rotate(p.q, {0,1,0}), {0,1,0}, key+" up", 1e-5);
        if (key=="beacon_a") {
            require(s.assets.at(key)=="beacon", "beacon asset");
            continue;
        }
        require(s.assets.at(key)=="module", "wrong repeated asset " + key);
        const auto& b = s.boxes.at(std::string("box_")+key.back());
        require(b.owner == key, "box ownership");
        close(b.center, {0,0,0}, key+" local box center");
        close(b.size, {2,2,2}, key+" local box size");
    }
    require(s.types.at("spawn_a")=="spawn" && s.types.at("dock_a")=="dock", "marker types");
    close(s.markers.at("spawn_a").position, {edited ? 2.0 : 1.0,2,3}, "spawn_a");
    close(s.markers.at("dock_a").position, {0,1,-6}, "dock_a");
    for (const auto& [key, m] : s.markers) {
        close(m.front(), {0,0,-1}, key+" front", 1e-5);
        close(rotate(m.q, {0,1,0}), {0,1,0}, key+" up", 1e-5);
    }
    require(result.at("miss").is_null() && result.at("hit").at("id")=="box_a", "collision probes");
    close(numeric(result.at("hit").at("point")), {-3,0,-1}, "hit point");
}
} // namespace bh

int main(int argc, char** argv) {
    try {
        bh::require(argc == 2 || (argc == 3 && (std::string(argv[2])=="base" ||
                    std::string(argv[2])=="edited")), "usage: bh-reader SCENE.json|- [base|edited]");
        std::ifstream file;
        std::istream* input = &std::cin;
        if (std::string(argv[1]) != "-") {
            file.open(argv[1], std::ios::binary);
            bh::require(file.good(), "cannot open scene");
            input = &file;
        }
        bh::Scene scene(bh::Json::parse(*input));
        auto observed = scene.observe();
        if (argc == 3) bh::pilot(scene, observed, std::string(argv[2]) == "edited");
        std::cout << observed.dump() << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
