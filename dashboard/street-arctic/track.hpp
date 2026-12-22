#pragma once

#include "effects.hpp"

namespace arctic {

inline void draw_ribbon(Frame &result, float rpm, float trail) {
  rpm = std::clamp(rpm, 0.f, 8000.f);
  trail = std::clamp(trail, rpm, std::min(8000.f, rpm + 350.f));
  constexpr float left = 60.f, right = 1220.f, px_per_rpm = 1160.f / 8000.f;
  const float tip_x = left + rpm * px_per_rpm;
  const RGB tip = ramp(rpm);

  // Bound work to the ribbon and its halo, including the rounded end falloff.
  for (int x = 44; x < 1236; ++x) {
    float cx = x + .5f;
    float along = std::clamp(cx, left, right) - left;
    float y0 = 167.f - .10f * along + .000035f * along * along;
    float height = 18.f + along / 1160.f * 50.f;
    float rx = along / px_per_rpm;
    float dx = std::max({left - cx, cx - right, 0.f});
    float a = tip_x - cx;
    float on = sat(a + .5f);
    float tail = trail > rpm ? sat((trail - rx) / (trail - rpm)) * (1 - on) : 0;
    float notch =
        .24f * sat(1.10f - std::abs(std::remainder(rx, 100.f)) * px_per_rpm) +
        .46f * sat(1.6f - std::abs(std::remainder(rx, 1000.f)) * px_per_rpm);
    RGB hue = ramp(rx);
    int first = std::max(0, int(std::floor(y0 - 16)));
    int last = std::min(H, int(std::ceil(y0 + height + 16)));
    for (int y = first; y < last; ++y) {
      float cy = y + .5f;
      float dy = std::max({y0 - cy, cy - (y0 + height), 0.f});
      float distance = std::hypot(dx, dy);
      if (distance >= 16.f)
        continue;
      float face = sat(.5f - std::max(dx, dy));
      // Signed interior distance gives antialiased edges on all four sides.
      if (dx == 0 && dy == 0)
        face = sat(
            .5f + std::min({cx - left, right - cx, cy - y0, y0 + height - cy}));
      float depth = sat((cy - y0) / height);
      RGB off = mix(0x132837, 0x294653, depth);
      off = mix(off, RGB(0x542939), ease((rx - 6500) / 600) * .85f);
      float spark = bell(a / 27.f);
      RGB lit = mix(hue * (.73f + .27f * depth), white,
                    .5f * bell((cy - y0 - 1.4f) / 1.15f) + .24f * spark);
      RGB strip = mix(off, lit, sat(on + .47f * tail)) * (1 - notch);
      float halo = ease(1 - distance / 12.f) *
                   (.18f * bell(dy / 19.f) + .066f * bell(dy / 39.f));
      RGB back = hue * (halo * (ease((a + 14) / 28) + .42f * tail));
      back = back + tip * (.44f * bell(a / 16.f) * ease(1 - distance / 16.f));
      RGB c = mix(back, strip, face);
      c = mix(c, mix(tip, white, .5f), bell(a / 6.f) * .90f * face);
      c = mix(c, white, sat(2.7f - std::abs(a)) * face);
      result[y * W + x] = c.pack();
    }
  }
}

} // namespace arctic
