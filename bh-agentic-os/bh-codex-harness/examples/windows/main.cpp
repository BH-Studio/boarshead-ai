// Standalone test fixture. No application service, global input or game asset.
#define NOMINMAX
#define SDL_MAIN_HANDLED
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#include "controls.hpp"
#include <array>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using lab::Mode;
using lab::State;
constexpr Uint32 width = 640, height = 360;
constexpr auto format = SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM;

template<class T> T check(T value, const char* detail) {
    if (!value) throw std::runtime_error(std::string(detail) + " / " + SDL_GetError());
    return value;
}

struct Vec4 { float x, y, z, w; };
struct alignas(16) Uniform { Vec4 corners[4]; Vec4 tint; };
static_assert(sizeof(Uniform) == 80);
Vec4 rgb(unsigned r, unsigned g, unsigned b) {
    return {r / 255.f, g / 255.f, b / 255.f, 1.f};
}

struct Painter {
    SDL_GPUCommandBuffer* command;
    SDL_GPURenderPass* pass;
    float eye;

    // Right-handed camera, forward along -Z. Focal length is 200 pixels.
    Vec4 point(float x, float y, float z) const {
        return {(x - eye) * (200.f / 320), y * (200.f / 180), -z - .1f, -z};
    }
    static Vec4 pixel(float x, float y) {
        return {x / 320 - 1, 1 - y / 180, .01f, 1};
    }
    void draw(Vec4 color, Vec4 a, Vec4 b, Vec4 c, Vec4 d = {}) const {
        const Uniform data{{a, b, c, d}, color};
        SDL_PushGPUVertexUniformData(command, 0, &data, sizeof(data));
        SDL_DrawGPUPrimitives(pass, d.w == 0 ? 3 : 6, 1, 0, 0);
    }
    void panel(Vec4 color, float l, float t, float r, float b, float z) const {
        draw(color, point(l,t,z), point(r,t,z), point(r,b,z), point(l,b,z));
    }
    void bar(Vec4 color, float l, float t, float r, float b) const {
        draw(color, pixel(l,t), pixel(r,t), pixel(r,b), pixel(l,b));
    }
    void scene(const State& s) const {
        // Opaque non-intersecting layers, emitted back-to-front.
        for (int i = 0; i < 56; ++i) {
            const float x = float((71 * i + 13) % 199) - 100;
            const float y = float((37 * i + 7) % 101) - 50;
            panel(rgb(155,177,207), x, y, x+.35f, y-.35f, -60);
        }
        const auto metal = rgb(56, 83, 135);
        panel(metal, -4.2f, 3.2f, -3.8f, -3.2f, -10);
        panel(metal,  3.8f, 3.2f,  4.2f, -3.2f, -10);
        panel(metal, -4.2f, 3.2f,  4.2f,  2.8f, -10);
        panel(metal, -4.2f,-2.8f,  4.2f, -3.2f, -10);
        panel(rgb(255,215,0), 3.65f, 3.35f, 4.35f, 2.65f, -10);

        // Camera follows the ship. Wing tips sit closer than the nose.
        const auto nose = point(eye,-.26f,-5);
        const auto keel = point(eye,-1.08f,-4);
        draw(rgb(66,114,181), nose, point(eye-1.1f,-1,-3.7f), keel);
        draw(rgb(120,167,214), nose, keel, point(eye+1.1f,-1,-3.7f));
        draw(rgb(0,210,255), nose, point(eye-.25f,-1,-4), point(eye+.25f,-1,-4));
        bar(rgb(246,165,101), 315,233,325,237);
        bar(rgb(188,202,224), 315,179,325,181);
        bar(rgb(188,202,224), 319,175,321,185);
        bar(rgb(28,54,94), 38,318,142,330);
        if (s.speed != 0) bar(rgb(0,255,128), 40,320,40 + std::abs(s.speed)*100,328);
        if (s.mode != Mode::Fly) bar(rgb(255,130,87), 36,30,136,38);
    }
};

std::ofstream output(const std::string& name) {
    if (std::filesystem::exists(name)) throw std::runtime_error("Use an empty output folder");
    std::ofstream file;
    file.exceptions(std::ios::badbit | std::ios::failbit);
    file.open(name, std::ios::binary);
    return file;
}

struct Host {
    SDL_Window* window = nullptr;
    SDL_Gamepad* pad = nullptr;
    SDL_GPUDevice* gpu = nullptr;
    SDL_GPUShader *vs = nullptr, *ps = nullptr;
    SDL_GPUGraphicsPipeline* pipeline = nullptr;
    SDL_GPUTexture* texture = nullptr;
    SDL_GPUTransferBuffer* transfer = nullptr;
    bool claimed = false;
    Host() = default;
    Host(const Host&) = delete;
    Host& operator=(const Host&) = delete;

    ~Host() {
        if (window && SDL_GetWindowRelativeMouseMode(window)) SDL_SetWindowRelativeMouseMode(window, false);
        if (pad) SDL_CloseGamepad(pad);
        if (gpu) {
            if (pipeline) SDL_ReleaseGPUGraphicsPipeline(gpu, pipeline);
            if (vs) SDL_ReleaseGPUShader(gpu, vs);
            if (ps) SDL_ReleaseGPUShader(gpu, ps);
            if (texture) SDL_ReleaseGPUTexture(gpu, texture);
            if (transfer) SDL_ReleaseGPUTransferBuffer(gpu, transfer);
            if (claimed) SDL_ReleaseWindowFromGPUDevice(gpu, window);
            SDL_DestroyGPUDevice(gpu);
        }
        if (window) SDL_DestroyWindow(window);
        SDL_Quit();
    }

    SDL_GPUShader* shader(const char* file, const char* entry, SDL_GPUShaderStage stage) const {
        const std::string path = std::string(check(SDL_GetBasePath(), "Package root")) + file;
        size_t size = 0;
        std::unique_ptr<void, decltype(&SDL_free)> bytes(SDL_LoadFile(path.c_str(), &size), SDL_free);
        check(bytes.get(), file);
        SDL_GPUShaderCreateInfo info{};
        info.code = static_cast<const Uint8*>(bytes.get());
        info.code_size = size;
        info.entrypoint = entry;
        info.format = SDL_GPU_SHADERFORMAT_DXIL;
        info.stage = stage;
        info.num_uniform_buffers = stage == SDL_GPU_SHADERSTAGE_VERTEX ? 1 : 0;
        return check(SDL_CreateGPUShader(gpu, &info), file);
    }

    std::string open(bool scripted) {
        SDL_SetMainReady();
        check(SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMEPAD), "Initialize SDL");
        window = check(SDL_CreateWindow("BH Windows lab", 960, 540, SDL_WINDOW_RESIZABLE), "Open window");
        gpu = check(SDL_CreateGPUDevice(SDL_GPU_SHADERFORMAT_DXIL, false, "direct3d12"),
                    "D3D12 unavailable. Check adapter, driver and SDL GPU support");
        const std::string driver = check(SDL_GetGPUDeviceDriver(gpu), "Identify GPU backend");
        if (driver != "direct3d12") throw std::runtime_error("D3D12 required");
        claimed = check(SDL_ClaimWindowForGPUDevice(gpu, window), "Claim swapchain");
        vs = shader("scene.vs.dxil", "vsMain", SDL_GPU_SHADERSTAGE_VERTEX);
        ps = shader("scene.ps.dxil", "psMain", SDL_GPU_SHADERSTAGE_FRAGMENT);
        SDL_GPUColorTargetDescription color{};
        color.format = format;
        SDL_GPUGraphicsPipelineCreateInfo p{};
        p.vertex_shader = vs;
        p.fragment_shader = ps;
        p.primitive_type = SDL_GPU_PRIMITIVETYPE_TRIANGLELIST;
        p.target_info.num_color_targets = 1;
        p.target_info.color_target_descriptions = &color;
        pipeline = check(SDL_CreateGPUGraphicsPipeline(gpu, &p), "Create DXIL pipeline");
        SDL_GPUTextureCreateInfo t{};
        t.type = SDL_GPU_TEXTURETYPE_2D;
        t.format = format;
        t.usage = SDL_GPU_TEXTUREUSAGE_COLOR_TARGET | SDL_GPU_TEXTUREUSAGE_SAMPLER;
        t.width = width;
        t.height = height;
        t.layer_count_or_depth = t.num_levels = 1;
        texture = check(SDL_CreateGPUTexture(gpu, &t), "Create render texture");
        if (scripted) {
            SDL_GPUTransferBufferCreateInfo b{};
            b.usage = SDL_GPU_TRANSFERBUFFERUSAGE_DOWNLOAD;
            b.size = width * height * 4;
            transfer = check(SDL_CreateGPUTransferBuffer(gpu, &b), "Allocate GPU readback");
        }
        return driver;
    }

    void capture(SDL_GPUCommandBuffer* cmd, int index) const {
        SDL_GPUTextureRegion region{};
        region.texture = texture;
        region.w = width;
        region.h = height;
        region.d = 1;
        SDL_GPUTextureTransferInfo target{transfer, 0, width, height};
        auto* copy = check(SDL_BeginGPUCopyPass(cmd), "Begin GPU readback");
        SDL_DownloadFromGPUTexture(copy, &region, &target);
        SDL_EndGPUCopyPass(copy);
        auto* fence = check(SDL_SubmitGPUCommandBufferAndAcquireFence(cmd), "Submit capture");
        const bool done = SDL_WaitForGPUFences(gpu, true, &fence, 1);
        SDL_ReleaseGPUFence(gpu, fence);
        check(done, "Wait for capture");
        std::vector<char> rgbBytes(width * height * 3);
        const auto* pixels = static_cast<const Uint8*>(
            check(SDL_MapGPUTransferBuffer(gpu, transfer, false), "Map readback"));
        for (size_t i = 0; i < width * height; ++i) {
            std::copy_n(pixels + i*4, 3, rgbBytes.begin() + i*3);
        }
        SDL_UnmapGPUTransferBuffer(gpu, transfer);
        auto file = output("frame" + std::to_string(index) + ".ppm");
        file << "P6\n" << width << ' ' << height << "\n255\n";
        file.write(rgbBytes.data(), static_cast<std::streamsize>(rgbBytes.size()));
        file.close();
    }

    void render(const State& s, int index = -1) const {
        auto* cmd = check(SDL_AcquireGPUCommandBuffer(gpu), "Acquire command buffer");
        SDL_GPUTexture* surface = nullptr;
        Uint32 w = 0, h = 0;
        if (!SDL_WaitAndAcquireGPUSwapchainTexture(cmd, window, &surface, &w, &h)) {
            SDL_CancelGPUCommandBuffer(cmd);
            throw std::runtime_error(std::string("Acquire surface / ") + SDL_GetError());
        }
        if (!surface || !w || !h) {
            check(SDL_SubmitGPUCommandBuffer(cmd), "Submit minimized frame");
            if (index >= 0) throw std::runtime_error("No drawable window during capture");
            SDL_Delay(20);
            return;
        }
        SDL_GPUColorTargetInfo color{};
        color.texture = texture;
        color.clear_color = {.026f,.05f,.118f,1.f};
        color.load_op = SDL_GPU_LOADOP_CLEAR;
        color.store_op = SDL_GPU_STOREOP_STORE;
        color.cycle = true;
        auto* pass = check(SDL_BeginGPURenderPass(cmd, &color, 1, nullptr), "Begin scene");
        SDL_BindGPUGraphicsPipeline(pass, pipeline);
        Painter{cmd, pass, static_cast<float>(s.x)}.scene(s);
        SDL_EndGPURenderPass(pass);

        // The swapchain is write-only. Sample the same fixed canvas as the readback.
        const auto dw = std::min(w, std::max(1u, h * width / height));
        const auto dh = std::min(h, std::max(1u, w * height / width));
        SDL_GPUBlitInfo blit{};
        blit.source = {texture, 0, 0, 0, 0, width, height};
        blit.destination = {surface, 0, 0, (w-dw)/2, (h-dh)/2, dw, dh};
        blit.load_op = SDL_GPU_LOADOP_CLEAR;
        blit.clear_color = {0,0,0,1};
        blit.filter = SDL_GPU_FILTER_NEAREST;
        SDL_BlitGPUTexture(cmd, &blit);
        if (index >= 0) capture(cmd, index);
        else check(SDL_SubmitGPUCommandBuffer(cmd), "Submit frame");
    }
};

float axis(float a, float b) {
    if (a == -b) return 0;
    return std::abs(a) > std::abs(b) ? a : b;
}

void interactive(Host& host) {
    State state;
    float mouse = 0;
    Uint64 last = SDL_GetTicksNS(), accumulator = 0;
    bool wasFocused = false;
    const auto interrupt = [&] {
        state.suspend();
        mouse = 0;
        accumulator = 0;
        last = SDL_GetTicksNS();
        check(SDL_SetWindowRelativeMouseMode(host.window, false), "Release mouse");
    };
    interrupt();
    for (;;) {
        SDL_Event e;
        while (SDL_PollEvent(&e)) {
            if (e.type == SDL_EVENT_QUIT || e.type == SDL_EVENT_WINDOW_CLOSE_REQUESTED) return;
            if (e.type == SDL_EVENT_WINDOW_FOCUS_LOST || e.type == SDL_EVENT_WINDOW_MINIMIZED ||
                (e.type == SDL_EVENT_KEY_DOWN && !e.key.repeat && e.key.scancode == SDL_SCANCODE_ESCAPE))
                interrupt();
            if (e.type == SDL_EVENT_MOUSE_MOTION && state.mode == Mode::Fly) mouse += e.motion.xrel;
            if (e.type == SDL_EVENT_GAMEPAD_ADDED && !host.pad) {
                host.pad = check(SDL_OpenGamepad(e.gdevice.which), "Open mapped controller");
                interrupt();
            }
            if (e.type == SDL_EVENT_GAMEPAD_REMOVED && host.pad &&
                SDL_GetGamepadID(host.pad) == e.gdevice.which) {
                SDL_CloseGamepad(host.pad);
                host.pad = nullptr;
                interrupt();
            }
        }

        const auto flags = SDL_GetWindowFlags(host.window);
        const bool focused = (flags & SDL_WINDOW_INPUT_FOCUS) && !(flags & SDL_WINDOW_MINIMIZED);
        if (focused != wasFocused) interrupt();
        wasFocused = focused;
        const Uint64 now = SDL_GetTicksNS();
        accumulator += std::min<Uint64>(now - last, 100000000) * 60;
        last = now;
        if (!focused) accumulator = 0;
        while (accumulator >= 1000000000) {
            accumulator -= 1000000000;
            const auto* keys = SDL_GetKeyboardState(nullptr);
            const bool south = host.pad && SDL_GetGamepadButton(host.pad, SDL_GAMEPAD_BUTTON_SOUTH);
            const float pad = host.pad ? SDL_GetGamepadAxis(host.pad, SDL_GAMEPAD_AXIS_LEFTX) / 32768.f : 0;
            const float stick = std::copysign(std::max(0.f, std::abs(pad) - .15f) / .85f, pad);
            const float key = float(keys[SDL_SCANCODE_D]) - float(keys[SDL_SCANCODE_A]);
            const auto prior = state.mode;
            state.sample({axis(axis(key, stick), std::clamp(mouse/8, -1.f, 1.f)),
                          keys[SDL_SCANCODE_RETURN] || south, keys[SDL_SCANCODE_SPACE] || south});
            mouse = 0;
            if (prior != Mode::Fly && state.mode == Mode::Fly)
                check(SDL_SetWindowRelativeMouseMode(host.window, true), "Capture mouse");
        }
        const char* title = "BH lab | Release controls";
        if (state.mode == Mode::Ready) title = "BH lab | Enter or South to resume";
        if (state.mode == Mode::Fly) title = "BH lab | A/D, mouse or stick | Space or South brakes | Esc pauses";
        if (std::string(SDL_GetWindowTitle(host.window)) != title)
            check(SDL_SetWindowTitle(host.window, title), "Set control prompt");
        host.render(state);
    }
}

struct Report {
    std::string driver;
    std::array<State, 3> frames{};
    lab::Recovery recovery;
    bool virtualPad = false;
    void save(const std::string& nonce) const {
        auto file = output("report.json");
        file << std::boolalpha << std::setprecision(12)
             << R"({"version":1,"nonce":")" << nonce
             << R"(","driver":")" << driver << R"(","frames":[)";
        for (size_t i = 0; i < frames.size(); ++i) {
            const auto& s = frames[i];
            if (i) file << ',';
            file << R"({"tick":)" << s.tick << R"(,"x":)" << s.x << R"(,"speed":)" << s.speed << '}';
        }
        file << R"(],"blocked8":)" << recovery.blocked8
             << R"(,"resume9":)" << recovery.resume9 << R"(,"fresh":)" << recovery.fresh
             << R"(,"virtualPad":)" << virtualPad
             << R"(,"cleaned":true})" << '\n';
        file.close();
    }
};

// Exercise the mapped SDL path separately from the reproducible simulation trace.
bool mapped_pad() {
    SDL_VirtualJoystickDesc desc;
    SDL_INIT_INTERFACE(&desc);
    desc.type = SDL_JOYSTICK_TYPE_GAMEPAD;
    desc.name = "BH probe";
    desc.naxes = 2;
    desc.nbuttons = 1;
    const auto id = check(SDL_AttachVirtualJoystick(&desc), "Attach virtual pad");
    std::unique_ptr<SDL_Gamepad, decltype(&SDL_CloseGamepad)> pad(
        check(SDL_OpenGamepad(id), "Open virtual pad"), SDL_CloseGamepad);
    auto* joystick = check(SDL_GetGamepadJoystick(pad.get()), "Get virtual joystick");
    check(SDL_IsJoystickVirtual(id), "Require virtual ID");
    const auto sample = [&](Sint16 x, bool pressed) {
        check(SDL_SetJoystickVirtualAxis(joystick, 0, x), "Set virtual X");
        check(SDL_SetJoystickVirtualButton(joystick, 0, pressed), "Set virtual South");
        SDL_UpdateJoysticks();
        return SDL_GetGamepadAxis(pad.get(), SDL_GAMEPAD_AXIS_LEFTX) == x &&
               SDL_GetGamepadButton(pad.get(), SDL_GAMEPAD_BUTTON_SOUTH) == pressed;
    };
    const bool sequence = sample(0, false) && sample(24000, true) &&
                          sample(-24000, false) && sample(0, false);
    pad.reset();
    check(SDL_DetachVirtualJoystick(id), "Remove virtual pad");
    return sequence;
}

void probe(Host& host, Report& report) {
    SDL_PumpEvents();
    report.virtualPad = mapped_pad();
    State s;
    for (int i = 0; i < 3; ++i) {
        SDL_Event event;
        while (SDL_PollEvent(&event))
            if (event.type == SDL_EVENT_QUIT || event.type == SDL_EVENT_WINDOW_CLOSE_REQUESTED)
                throw std::runtime_error("Probe interrupted");
        if (i == 2) report.recovery = lab::exercise_recovery(s);
        if (i) for (int tick = 0; tick < 60; ++tick) s.sample({1});
        host.render(s, i);
        report.frames[i] = s;
    }
}
} // namespace

int main(int argc, char** argv) {
    try {
        const bool test = argc == 3 && std::string(argv[1]) == "--probe";
        const std::string nonce = test ? argv[2] : "";
        if (argc != 1 && (!test || nonce.size() != 32 ||
                         nonce.find_first_not_of("0123456789abcdef") != std::string::npos))
            throw std::runtime_error("Usage WindowsLab.exe [--probe <32 lowercase hex digits>]");
        Report report;
        {
            Host host;
            report.driver = host.open(test);
            if (test) probe(host, report);
            else interactive(host);
            check(SDL_WaitForGPUIdle(host.gpu), "Drain GPU");
        }
        if (test) report.save(nonce);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "Windows lab failed / " << error.what() << '\n';
        return 3;
    }
}
