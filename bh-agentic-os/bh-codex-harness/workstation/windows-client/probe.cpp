// Link and load the selected SDKs. No GPU, window or input device is requested.
#define SDL_MAIN_HANDLED 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#include <SDL3_ttf/SDL_ttf.h>
#include <windows.h>
#include <d3d12.h>
#include <cstdio>

static_assert(SDL_VERSION_ATLEAST(3, 2, 0) && SDL_TTF_VERSION_ATLEAST(3, 2, 0));
static_assert(sizeof(void*) == 8);
int main() {
    SDL_SetMainReady();
    if (SDL_GetVersion() != SDL_VERSION || TTF_Version() != SDL_TTF_VERSION) return 2;
    if (!SDL_Init(0)) return 3;
    if (!TTF_Init()) {
        SDL_Quit();
        return 4;
    }
    TTF_Quit();
    SDL_Quit();
    std::puts("BH SDL and TTF runtime versions match");
    return 0;
}
