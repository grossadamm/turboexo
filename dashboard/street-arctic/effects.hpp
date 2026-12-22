#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>

namespace arctic {

constexpr int W = 1280, H = 800;
constexpr float pi = 3.14159265f;
constexpr int streetCenters[] = {175, 485, 795, 1105};
constexpr int trackCenters[] = {190, 490, 790, 1090};

struct RGB {
  float r, g, b;
  RGB(float red, float green, float blue) : r(red), g(green), b(blue) {}
  RGB(unsigned int col = 0)
      : RGB(float((col >> 16) & 255), float((col >> 8) & 255),
            float(col & 255)) {}
  RGB operator+(RGB c) const { return {r + c.r, g + c.g, b + c.b}; }
  RGB operator*(float a) const { return {r * a, g * a, b * a}; }
  unsigned int pack() const {
    auto ch = [](float k) { return unsigned(std::clamp(k + .5f, 0.f, 255.f)); };
    return ch(r) << 16 | ch(g) << 8 | ch(b);
  }
};

inline float sat(float x) { return std::clamp(x, 0.f, 1.f); }
inline float ease(float x) {
  x = sat(x);
  return x * x * (3 - 2 * x);
}
inline float bell(float x) { return std::exp(-x * x); }
inline RGB mix(RGB a, RGB b, float f) { return a * (1 - f) + b * f; }
inline RGB ramp(float rpm) {
  struct Stop {
    float r;
    RGB c;
  };
  static const Stop colors[] = {
      {0, 0x0faba5},    {1550, 0x32e8c5}, {2850, 0x86f8de}, {4230, 0x42e0ff},
      {5360, 0x79caff}, {5910, 0xc5eeff}, {6430, 0xffbc56}, {6900, 0xff7342},
      {7320, 0xff4344}, {8000, 0xff3249}};
  for (int i = 1; i < 10; ++i)
    if (rpm <= colors[i].r)
      return mix(
          colors[i - 1].c, colors[i].c,
          sat((rpm - colors[i - 1].r) / (colors[i].r - colors[i - 1].r)));
  return colors[9].c;
}
inline const RGB white(0xf7fdff);
using Frame = std::array<std::uint32_t, W * H>;

class Effects {
  struct Pixel {
    int pos;
    float rpm, d, px, glow, ring, spec, face, notch;
    RGB hue, off;
  };
  std::vector<Pixel> arc_;

  // Smoothly bring the halo to exactly zero at its outer boundary.
  static float halo_edge(float distance, float reach) {
    return ease(1.f - distance / reach);
  }

  void tach(Frame &result, float rpm, float trail) const {
    RGB tip = ramp(rpm);
    for (const auto &p : arc_) {
      float a = (rpm - p.rpm) * p.px;
      float on = sat(a + .5f);
      float tail =
          std::max(0.f, sat((trail - p.rpm) / std::max(1.f, trail - rpm))) *
          (1 - on);
      float spark = bell(a / 27);
      float center = std::abs(a) < 18 ? bell(a / 6) : 0;
      float outside = std::max(0.f, std::abs(p.d) - 9.5f);
      RGB back = p.hue * (p.glow * ease((390 - p.pos / W) / 27.f) *
                          (ease((a + 14) / 28) + .42f * tail) *
                          halo_edge(outside, 12.f));
      back = back + tip * (bell(a / 16) * .44f * bell(p.d / 28) *
                           halo_edge(outside, 16.f));
      RGB lit = mix(p.hue * p.face, white, p.spec + .24f * spark);
      RGB strip = mix(p.off * (.88f + .3f * p.spec), lit, on + .47f * tail) *
                  (1 - p.notch);
      RGB c = mix(back, strip, p.ring);
      c = mix(c, mix(tip, white, .5f), center * .90f * sat(14 - std::abs(p.d)));
      c = mix(c, white, sat(2.7f - std::abs(a)) * sat(15.2f - std::abs(p.d)));
      result[p.pos] = c.pack();
    }
  }

public:
  static void bars(Frame &result, const float *f, float flash, bool track) {
    const auto &centers = track ? trackCenters : streetCenters;
    for (int i = 0; i < 4; ++i) {
      bool boost = i == 3;
      float left = centers[i] - 117, start = boost ? centers[i] : left;
      float end = start + f[i] * (boost ? 117 : 234);
      RGB cap[] = {0x77f7c7, track ? 0x55dfdf : 0x87ceff,
                   track ? 0x87ceff : 0x55dfdf,
                   boost && f[i] > 0 ? 0xffba59u : 0x63d5ffu};
      RGB endColor = cap[i];
      if (!i)
        endColor = mix(endColor, 0xff4843, flash);
      for (int y = 692; y < 726; ++y)
        for (int x = int(left) - 8; x < int(left) + 242; ++x) {
          float dx = x + .5f - start, dy = y + .5f - 709;
          float outside = std::max(left - x - .5f, x + .5f - left - 234);
          float dist = std::max(std::min(start, end) - x - .5f,
                                x + .5f - std::max(start, end));
          float width = std::abs(end - start);
          float strength = sat(width / 4);
          float alpha = sat(.5f - dist) * strength;
          float t = sat(std::abs(dx) / std::max(1.f, width));
          float g = std::max(0.f, dist);
          float led = x + .5f - end;
          float haloDistance =
              std::hypot(g, std::max(0.f, std::abs(dy) - 9.5f));
          RGB c = RGB(result[y * W + x]) +
                  endColor * (strength * halo_edge(haloDistance, 8.f) *
                              (.17f * bell(dy / 17) * bell(g / 14) +
                               .15f * bell(led / 13) * bell(dy / 22)));
          float face = sat(9.5f - std::abs(dy)) * sat(.5f - outside);
          RGB glass = mix(0x213643, 0x0f1f2a, (dy + 9) / 18);
          RGB hue = mix(endColor * .56f, endColor, t);
          hue = mix(hue * (1 - .21f * sat((dy + 9) / 18)), white,
                    .42f * bell((dy + 8) / 1.15f) + .53f * bell(led / 2));
          c = mix(c, mix(glass, hue, alpha), face);
          if (boost && std::abs(dx) < 1 && std::abs(dy) < 12)
            c = white;
          result[y * W + x] = c.pack();
        }
    }
  }

  Effects() {
    for (int y = 0; y < 390; ++y)
      for (int x = 0; x < W; ++x) {
        float dx = (x + .5f - 640) / 540, dy = (390 - y - .5f) / 300;
        float u = std::atan2(dy, -dx) / pi, r = std::hypot(dx, dy);
        if (r < .90f || r > 1.10f)
          continue;
        float px = std::hypot(540 * dy / r, 300 * dx / r) * pi / 8000;
        float d = (r - 1) * 162000 / (px * 8000 / pi);
        float rpm = u * 8000;
        if (std::abs(d) > 25.5f)
          continue;
        float small = std::abs(std::remainder(rpm, 100.f)) * px;
        float major = std::abs(std::remainder(rpm, 1000.f)) * px;
        float notch = sat(1.10f - small) * .24f + sat(1.6f - major) * .46f;
        float depth = (d + 9) / 18;
        RGB off = mix(0x132837, 0x294653, sat(depth));
        off = mix(off, RGB(0x542939), ease((rpm - 6500) / 600) * .85f);
        arc_.push_back({y * W + x, rpm, d, px,
                        .18f * bell(d / 19) + .066f * bell(d / 39),
                        sat(9.5f - std::abs(d)), .5f * bell((d - 7.6f) / 1.15f),
                        .73f + .27f * sat(depth), notch, ramp(rpm), off});
      }
  }

  void draw(Frame &result, float rpm, float trail, const float *fill,
            float warning) const {
    result.fill(0);
    tach(result, rpm, trail);
    bars(result, fill, warning, false);
  }
};

} // namespace arctic
