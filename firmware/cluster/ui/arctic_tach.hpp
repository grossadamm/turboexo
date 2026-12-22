#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <lvgl.h>

// Native LVGL approximation of the approved Arctic tach. Coordinates are in
// the 1280 x 800 dashboard canvas; no off-screen image or per-pixel work.
namespace cluster::arctic {
namespace tach_detail {
constexpr int segments = 160; // 50 RPM each
constexpr float pi = 3.14159265358979323846f;
struct Color {
  float r, g, b;
};
inline Color color(uint32_t c) {
  return {float((c >> 16) & 255), float((c >> 8) & 255), float(c & 255)};
}
inline Color mix(Color a, Color b, float t) {
  t = std::clamp(t, 0.f, 1.f);
  return {a.r + (b.r - a.r) * t, a.g + (b.g - a.g) * t, a.b + (b.b - a.b) * t};
}
inline Color scale(Color a, float s) { return {a.r * s, a.g * s, a.b * s}; }
inline uint32_t pack(Color c) {
  auto ch = [](float x) { return uint32_t(std::clamp(x + .5f, 0.f, 255.f)); };
  return ch(c.r) << 16 | ch(c.g) << 8 | ch(c.b);
}
inline Color ramp(float rpm) {
  struct Stop {
    float rpm;
    uint32_t rgb;
  };
  static constexpr Stop s[] = {
      {0, 0x0faba5},    {1550, 0x32e8c5}, {2850, 0x86f8de}, {4230, 0x42e0ff},
      {5360, 0x79caff}, {5910, 0xc5eeff}, {6430, 0xffbc56}, {6900, 0xff7342},
      {7320, 0xff4344}, {8000, 0xff3249}};
  for (int i = 1; i < 10; ++i)
    if (rpm <= s[i].rpm)
      return mix(color(s[i - 1].rgb), color(s[i].rgb),
                 (rpm - s[i - 1].rpm) / (s[i].rpm - s[i - 1].rpm));
  return color(s[9].rgb);
}
struct Point {
  float x, y;
};
struct Geometry {
  Point arc[segments + 1];
  Geometry() {
    for (int i = 0; i <= segments; ++i) {
      float a = pi * i / segments;
      arc[i] = {640.f - 540.f * std::cos(a), 390.f - 300.f * std::sin(a)};
    }
  }
};
inline const Geometry &geometry() {
  static const Geometry g;
  return g;
}
inline bool visible(lv_layer_t *l, float x1, float y1, float x2, float y2,
                    int pad) {
  const lv_area_t &c = l->_clip_area;
  return std::max(x1, x2) + pad >= c.x1 && std::min(x1, x2) - pad <= c.x2 &&
         std::max(y1, y2) + pad >= c.y1 && std::min(y1, y2) - pad <= c.y2;
}
inline void line(lv_layer_t *l, Point a, Point b, int width, Color c,
                 int opacity = 255) {
  if (!visible(l, a.x, a.y, b.x, b.y, (width + 1) / 2 + 2))
    return;
  lv_draw_line_dsc_t d;
  lv_draw_line_dsc_init(&d);
  d.p1 = {lv_value_precise_t(a.x), lv_value_precise_t(a.y)};
  d.p2 = {lv_value_precise_t(b.x), lv_value_precise_t(b.y)};
  d.width = width;
  d.color = lv_color_hex(pack(c));
  d.opa = lv_opa_t(opacity);
  lv_draw_line(l, &d);
}
inline float ribbon_y(float x) {
  float a = x - 60.f;
  return 167.f - .10f * a + .000035f * a * a;
}
inline float ribbon_height(float x) {
  return 18.f + (x - 60.f) * 50.f / 1160.f;
}
inline float intensity(float pos, float rpm, float trail, bool available) {
  if (!available)
    return 0;
  if (pos <= rpm)
    return 1;
  return trail > rpm
             ? .47f * std::clamp((trail - pos) / (trail - rpm), 0.f, 1.f)
             : 0.f;
}
inline Color off(float rpm) {
  float t = std::clamp((rpm - 6500.f) / 600.f, 0.f, 1.f);
  t = t * t * (3 - 2 * t);
  return mix(color(0x1e3948), color(0x542939), .85f * t);
}
inline Point arc_at(float pos) {
  float f = std::clamp(pos / 50.f, 0.f, float(segments));
  int i = std::min(int(f), segments - 1);
  float t = f - i;
  const auto &g = geometry();
  return {g.arc[i].x + (g.arc[i + 1].x - g.arc[i].x) * t,
          g.arc[i].y + (g.arc[i + 1].y - g.arc[i].y) * t};
}
inline void radial(Point p, Point &a, Point &b, float extent) {
  // Normal to the ellipse (rather than the radius from its center).
  float nx = (p.x - 640.f) / (540.f * 540.f),
        ny = (p.y - 390.f) / (300.f * 300.f);
  float inv = extent / std::sqrt(nx * nx + ny * ny);
  nx *= inv;
  ny *= inv;
  a = {p.x - nx, p.y - ny};
  b = {p.x + nx, p.y + ny};
}
inline void draw(lv_layer_t *l, bool track, float rpm, float trail,
                 bool available) {
  if (!l || l->_clip_area.y1 > (track ? 205 : 412) ||
      l->_clip_area.y2 < (track ? 78 : 66))
    return;
  available = available && std::isfinite(rpm);
  rpm = available ? std::clamp(rpm, 0.f, 8000.f) : 0.f;
  trail = available && std::isfinite(trail)
              ? std::clamp(trail, rpm, std::min(8000.f, rpm + 350.f))
              : rpm;
  // The outer strokes taper to black inside 12 pixels of the face.
  // XY overlap covers integer rounding at joins on the 16-bit panel.
  const auto &g = geometry();
  for (int pass = 0; pass < 4; ++pass) {
    const bool face = pass == 3;
    constexpr int pads[] = {11, 7, 4, 0};
    constexpr float levels[] = {.037f, .086f, .155f, .88f};
    const int pad = pads[pass];
    for (int i = 0; i < segments; ++i) {
      const float pos = (i + .5f) * 50.f;
      const float lit = intensity(pos, rpm, trail, available);
      if (!face && lit == 0)
        continue;
      if (!track && !visible(l, g.arc[i].x, g.arc[i].y, g.arc[i + 1].x,
                             g.arc[i + 1].y, 14 + pad))
        continue;
      const Color hue = ramp(pos);
      const Color c = face ? mix(off(pos), scale(hue, .88f), lit)
                           : scale(hue, levels[pass] * lit);
      if (track) {
        const float x = 60.f + (i + .5f) * 1160.f / segments;
        float y = ribbon_y(x), h = ribbon_height(x);
        if (!face) {
          line(l, {x, y - pad}, {x, y + h + pad}, 8 + 2 * pad, c);
        } else {
          // The ribbon face darkens slightly toward its top edge.
          const int left = 60 + i * 1160 / segments;
          const int right = 60 + (i + 1) * 1160 / segments;
          if (!visible(l, left, y, right, y + h, 2))
            continue;
          lv_draw_rect_dsc_t d;
          lv_draw_rect_dsc_init(&d);
          const lv_color_t stops[] = {lv_color_hex(pack(scale(c, .83f))),
                                      lv_color_hex(pack(scale(c, 1.12f)))};
          lv_grad_init_stops(&d.bg_grad, stops, nullptr, nullptr, 2);
          lv_grad_vertical_init(&d.bg_grad);
          lv_area_t area{left, int(y), right - 1, int(y + h) - 1};
          lv_draw_rect(l, &d, &area);
          if (lit > 0)
            line(l, {float(left), y}, {float(right), y}, 1,
                 mix(c, color(0xffffff), .27f * lit));
        }
      } else {
        Point a = g.arc[i], b = g.arc[i + 1];
        const float dx = (b.x - a.x) * .18f, dy = (b.y - a.y) * .18f;
        if (i > 0) {
          a.x -= dx;
          a.y -= dy;
        }
        if (i < segments - 1) {
          b.x += dx;
          b.y += dy;
        }
        line(l, a, b, 19 + 2 * pad, c);
      }
    }
  }
  if (!track && available) {
    for (int i = 0; i < segments && (i + .5f) * 50.f <= rpm; ++i) {
      const Point a = g.arc[i], b = g.arc[i + 1];
      if (!visible(l, a.x, a.y, b.x, b.y, 12))
        continue;
      Point inner, outerA, outerB;
      radial(a, inner, outerA, 7.7f);
      radial(b, inner, outerB, 7.7f);
      line(l, outerA, outerB, 2,
           mix(ramp((i + .5f) * 50.f), color(0xffffff), .45f));
    }
  }
  // Fine 100-RPM divisions lie inside the strip and darken with the face.
  for (int i = 0; i <= 80; ++i) {
    float pos = i * 100.f, lit = intensity(pos, rpm, trail, available);
    Color c = scale(mix(off(pos), scale(ramp(pos), .88f), lit),
                    i % 10 == 0 ? .52f : .76f);
    if (track) {
      float x = 60.f + pos * 1160.f / 8000.f, y = ribbon_y(x);
      line(l, {x, y}, {x, y + ribbon_height(x)}, i % 10 == 0 ? 2 : 1, c);
    } else {
      Point a, b;
      radial(arc_at(pos), a, b, 9.f);
      line(l, a, b, i % 10 == 0 ? 2 : 1, c);
    }
  }
  if (!available)
    return;
  // Soft leading highlight plus a narrow white core. No highlight on missing
  // data.
  Color tip = ramp(rpm), white = color(0xf7fdff);
  Point a, b;
  if (track) {
    float x = 60.f + rpm * 1160.f / 8000.f, y = ribbon_y(x);
    a = {x, y - 1};
    b = {x, y + ribbon_height(x) + 1};
  } else
    radial(arc_at(rpm), a, b, 13.f);
  line(l, a, b, 18, mix(tip, white, .25f), 45);
  line(l, a, b, 10, mix(tip, white, .5f), 110);
  line(l, a, b, 4, white);
}
} // namespace tach_detail
inline void draw_tach(lv_layer_t *l, bool track, float rpm, float trail,
                      bool available) {
  tach_detail::draw(l, track, rpm, trail, available);
}
} // namespace cluster::arctic
