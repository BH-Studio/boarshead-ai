cmake_minimum_required(VERSION 3.20)
project(BHWindowsProbe LANGUAGES CXX)
if(NOT CMAKE_CXX_COMPILER_ID STREQUAL "MSVC" OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
    message(FATAL_ERROR "Use the x64 Visual Studio developer environment")
endif()
find_package(SDL3 3.2 CONFIG REQUIRED NO_DEFAULT_PATH)
find_package(SDL3_ttf 3.2 CONFIG REQUIRED NO_DEFAULT_PATH)
add_executable(bh_probe probe.cpp)
target_compile_features(bh_probe PRIVATE cxx_std_17)
target_link_libraries(bh_probe PRIVATE SDL3::SDL3-shared SDL3_ttf::SDL3_ttf d3d12)
add_custom_command(OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/probe.dxil"
    COMMAND "${DXC_EXECUTABLE}" -E main -T ps_6_0 -WX -Fo "${CMAKE_CURRENT_BINARY_DIR}/probe.dxil"
            "${CMAKE_CURRENT_SOURCE_DIR}/probe.hlsl"
    DEPENDS probe.hlsl VERBATIM)
add_custom_target(shader ALL DEPENDS "${CMAKE_CURRENT_BINARY_DIR}/probe.dxil")
