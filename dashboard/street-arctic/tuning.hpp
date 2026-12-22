#pragma once

#include "cluster/types.hpp"
#include "effects.hpp"

namespace arctic {

inline const RGB trace_colors[] = {0x53dfff, 0x77f7c7, 0xffba59};

// Render each lane into a distance field first. Taking the minimum distance
// keeps overlapping segments and repeated samples from accumulating glow.
inline void draw_traces(Frame &result, const cluster::History &history,
                        uint64_t now, float reveal) {
  reveal = sat(reveal);
  if (reveal <= 0.f)
    return;
  constexpr int left = 250, right = 1220, width = right - left;
  constexpr int pad = 8, lane_height = 70 + 2 * pad + 1;
  const float clip_x =
      reveal >= 1.f ? right + float(pad) : left + width * reveal;
  const float maxes[] = {8000.f, 180.f, 100.f};
  std::vector<float> distance(W * lane_height);

  for (int lane = 0; lane < 3; ++lane) {
    std::fill(distance.begin(), distance.end(), 100.f);
    const int base = 365 + lane * 110;
    const int top = base - 70 - pad;
    bool have = false, has_latest = false;
    float px = 0, py = 0, latest_x = 0, latest_y = 0;

    for (size_t i = 0; i < history.size(); ++i) {
      const auto &p = history.at(i);
      float value = lane == 0 ? p.rpm : lane == 1 ? p.map_kpa : p.tps_percent;
      if (p.time_ms > now || now - p.time_ms > cluster::kHistoryWindowMs ||
          !(p.valid_mask & (1 << lane)) || !std::isfinite(value)) {
        have = false;
        continue;
      }
      float x = left + width * (1.f - float(now - p.time_ms) /
                                          float(cluster::kHistoryWindowMs));
      float y = base - 70.f * sat(value / maxes[lane]);
      latest_x = x;
      latest_y = y;
      has_latest = true;
      if (have) {
        const float dx = x - px, dy = y - py;
        const float length2 = dx * dx + dy * dy;
        int x0 = std::max(0, int(std::floor(std::min(px, x) - pad)));
        int x1 = std::min(W - 1, int(std::ceil(std::max(px, x) + pad)));
        int y0 = std::max(top, int(std::floor(std::min(py, y) - pad)));
        int y1 = std::min(top + lane_height - 1,
                          int(std::ceil(std::max(py, y) + pad)));
        x1 = std::min(x1, int(std::floor(clip_x - .5f)));
        for (int yy = y0; yy <= y1; ++yy)
          for (int xx = x0; xx <= x1; ++xx) {
            float t = length2 > 0.f
                          ? sat(((xx + .5f - px) * dx + (yy + .5f - py) * dy) /
                                length2)
                          : 0.f;
            float sx = xx + .5f - (px + t * dx);
            float sy = yy + .5f - (py + t * dy);
            float d2 = sx * sx + sy * sy;
            float &closest = distance[(yy - top) * W + xx];
            closest = std::min(closest, d2);
          }
      }
      px = x;
      py = y;
      have = true;
    }

    // The marker belongs to the newest recorded point, never the sweep edge.
    const bool show_dot = has_latest && latest_x <= clip_x;
    for (int yy = top; yy < top + lane_height; ++yy)
      for (int xx = left - pad; xx <= right + pad && xx + .5f <= clip_x; ++xx) {
        float d2 = distance[(yy - top) * W + xx];
        float dot2 = 100.f;
        if (show_dot) {
          float dx = xx + .5f - latest_x, dy = yy + .5f - latest_y;
          dot2 = dx * dx + dy * dy;
        }
        if (d2 >= 49.f && dot2 >= 49.f)
          continue;
        float d = std::sqrt(d2), dot = std::sqrt(dot2);
        float core = sat(2.25f - d);
        float halo = .18f * ease(1.f - std::max(0.f, d - 1.75f) / 5.25f);
        float dot_core = sat(2.8f - dot);
        float dot_halo = .22f * ease(1.f - std::max(0.f, dot - 2.f) / 5.f);
        float brightness = .68f + .32f * sat((xx + .5f - left) / width);
        RGB color = trace_colors[lane] * (brightness * std::max(core, halo));
        color = mix(color, trace_colors[lane] * brightness,
                    std::max(dot_core, dot_halo));
        color = mix(color, white, sat(1.65f - dot) * .9f);
        result[yy * W + xx] = color.pack();
      }
  }
}

} // namespace arctic
