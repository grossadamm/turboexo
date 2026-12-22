#pragma once

#include "cluster/types.hpp"
#include <lvgl.h>

namespace cluster::intro {
constexpr uint32_t kHandoffMs = 1690;
constexpr uint32_t kSpeedRevealMs = 1920;
constexpr uint32_t kSpeedRevealEndMs = 2320;
float ease(uint32_t ms, int start, int end);
void signature(lv_layer_t *layer, Mode mode, uint32_t ms, bool live);
void reveal(lv_layer_t *layer, lv_area_t area, float progress);
} // namespace cluster::intro
