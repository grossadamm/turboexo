#pragma once

#include "cluster/types.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <lvgl.h>

namespace cluster::arctic {
constexpr uint32_t trace_colors[] = {0x53dfff, 0x77f7c7, 0xffba59};
namespace trace_detail {

constexpr int left = 250, right = 1220, span = right - left;
constexpr int buckets = 8, batch_size = 48;
constexpr float maxima[] = {8000.f, 180.f, 100.f};

inline bool intersects(const lv_area_t &a, int x1, int y1, int x2, int y2) {
  return a.x1 <= x2 && a.x2 >= x1 && a.y1 <= y2 && a.y2 >= y1;
}
inline uint32_t shade(uint32_t color, int bucket) {
  // The reference fades from 68% at -8 s to full color at now.
  const float brightness = .68f + .32f * (bucket + .5f) / buckets;
  const auto channel = [brightness](uint32_t c) {
    return static_cast<uint32_t>(c * brightness + .5f);
  };
  return (channel((color >> 16) & 255) << 16) |
         (channel((color >> 8) & 255) << 8) | channel(color & 255);
}
inline void dot(lv_layer_t *layer, int x, int y, int radius, uint32_t color,
                lv_opa_t opacity) {
  lv_draw_rect_dsc_t d;
  lv_draw_rect_dsc_init(&d);
  d.bg_color = lv_color_hex(color);
  d.bg_opa = opacity;
  d.radius = LV_RADIUS_CIRCLE;
  const lv_area_t area{x - radius, y - radius, x + radius, y + radius};
  lv_draw_rect(layer, &d, &area);
}

} // namespace trace_detail

inline void draw_traces(lv_layer_t *layer, const History &history,
                        uint64_t now) {
  using namespace trace_detail;
  if (!layer || !intersects(layer->_clip_area, left - 8, 287, right + 8, 593))
    return;

  for (int lane = 0; lane < 3; ++lane) {
    const int base = 365 + 110 * lane;
    if (!intersects(layer->_clip_area, left - 8, base - 78, right + 8,
                    base + 8))
      continue;

    // History is chronological, so each brightness band needs at most one
    // traversal per pass. LVGL copies each bounded batch before we reuse it.
    for (int pass = 0; pass < 3; ++pass) {
      lv_point_precise_t points[batch_size];
      int count = 0, bucket = -1;
      lv_draw_line_dsc_t d;
      lv_draw_line_dsc_init(&d);
      d.points = points;
      d.width = pass == 0 ? 11 : pass == 1 ? 7 : 4;
      d.round_start = 1;
      d.round_end = 1;
      auto flush = [&] {
        if (count >= 2) {
          d.point_cnt = count;
          // Preblend against black so adjacent joins don't stack opacity.
          auto c = lv_color_hex(shade(trace_colors[lane], bucket));
          d.color = pass == 2 ? c : lv_color_darken(c, pass == 0 ? 241 : 219);
          lv_draw_line(layer, &d);
        }
        count = 0;
      };
      bool have = false;
      lv_point_precise_t previous{};
      uint32_t previous_age = 0;
      for (size_t i = 0; i < history.size(); ++i) {
        const auto &p = history.at(i);
        const float value = lane == 0   ? p.rpm
                            : lane == 1 ? p.map_kpa
                                        : p.tps_percent;
        if (p.time_ms > now || now - p.time_ms > kHistoryWindowMs ||
            !(p.valid_mask & (1u << lane)) || !std::isfinite(value)) {
          have = false;
          continue;
        }
        const uint32_t age = now - p.time_ms;
        const float x =
            left + span * (1.f - float(age) / float(kHistoryWindowMs));
        const float y =
            base - 70.f * std::clamp(value / maxima[lane], 0.f, 1.f);
        const lv_point_precise_t current{lv_value_precise_t(x),
                                         lv_value_precise_t(y)};
        if (have) {
          const int next = std::min(
              buckets - 1, int((2 * kHistoryWindowMs - age - previous_age) *
                               buckets / (2 * kHistoryWindowMs)));
          if (bucket != next || count == batch_size)
            flush();
          bucket = next;
          if (!count)
            points[count++] = previous;
          points[count++] = current;
        } else if (count) {
          // No line across a missing sample, even within the same band.
          flush();
        }
        previous = current;
        previous_age = age;
        have = true;
      }
      flush();
    }
    // Use the newest actual valid sample, including an isolated sample.
    for (size_t i = history.size(); i > 0; --i) {
      const auto &p = history.at(i - 1);
      const float value = lane == 0   ? p.rpm
                          : lane == 1 ? p.map_kpa
                                      : p.tps_percent;
      if (p.time_ms > now || now - p.time_ms > kHistoryWindowMs ||
          !(p.valid_mask & (1u << lane)) || !std::isfinite(value))
        continue;
      const uint64_t age = now - p.time_ms;
      const int x =
          int(left + span * (1.f - float(age) / float(kHistoryWindowMs)));
      const int y =
          int(base - 70.f * std::max(0.f, std::min(1.f, value / maxima[lane])));
      if (intersects(layer->_clip_area, x - 7, y - 7, x + 7, y + 7)) {
        const int bucket =
            std::min(buckets - 1, int((kHistoryWindowMs - age) * buckets /
                                      kHistoryWindowMs));
        const uint32_t color = shade(trace_colors[lane], bucket);
        dot(layer, x, y, 6, color, 30);
        dot(layer, x, y, 3, color, 255);
        dot(layer, x, y, 1, 0xffffff, 230);
      }
      break;
    }
  }
}
} // namespace cluster::arctic
