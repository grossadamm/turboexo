cmake_minimum_required(VERSION 3.16)
project(street_arctic LANGUAGES C CXX)

set(cluster "${CMAKE_CURRENT_SOURCE_DIR}/../../firmware/cluster")
# Use the simulator's LVGL version check, configuration and dependencies.
add_subdirectory("${cluster}/host" host EXCLUDE_FROM_ALL)
add_executable(street_arctic
    preview.cpp
    ${cluster}/ui/dashboard.cpp
    ${cluster}/ui/startup_art.cpp
    ${cluster}/core/history.cpp
    ${cluster}/core/replay.cpp
    ${cluster}/assets/cluster_icons.c
    ${cluster}/assets/cluster_num_64.c
    ${cluster}/assets/cluster_num_96.c
    ${cluster}/assets/cluster_num_144.c
    ${cluster}/assets/cluster_num_220.c
    ${cluster}/assets/cluster_text_26.c
    ${cluster}/assets/cluster_text_34.c)
# The offline comparison overlays its own effects on the pre-Arctic design.
target_compile_definitions(street_arctic PRIVATE CLUSTER_DESIGN_REFERENCE=1)
target_compile_features(street_arctic PRIVATE cxx_std_17)
target_include_directories(street_arctic PRIVATE "${cluster}/include")
target_link_libraries(street_arctic PRIVATE lvgl)

enable_testing()
add_executable(street_effects_test effects_test.cpp ${cluster}/core/history.cpp)
target_include_directories(street_effects_test PRIVATE "${cluster}/include")
target_compile_features(street_effects_test PRIVATE cxx_std_17)
add_test(NAME street_glow COMMAND street_effects_test)
