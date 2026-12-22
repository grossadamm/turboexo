#include "startup_art.hpp"
#include "startup_model.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <initializer_list>
#include <iterator>

namespace cluster::intro {
float ease(uint32_t ms, int start, int end) {
  float t = std::clamp((float(ms) - start) / (end - start), 0.f, 1.f);
  return t * t * (3 - 2 * t);
}

// Fade only the requested region. No off-screen opacity layer or frame cache.
void reveal(lv_layer_t *l, lv_area_t area, float progress) {
  if (progress >= 1)
    return;
  lv_draw_rect_dsc_t d;
  lv_draw_rect_dsc_init(&d);
  d.bg_color = lv_color_black();
  d.bg_opa = static_cast<lv_opa_t>(255 * (1 - progress));
  lv_draw_rect(l, &d, &area);
}

namespace {
struct Point {
  float x, y;
};
Point blend(Point p, Point q, float t) {
  return {p.x + (q.x - p.x) * t, p.y + (q.y - p.y) * t};
}
uint32_t tint(uint32_t color, float level, float highlight = 0) {
  auto channel = [&](int shift) {
    float c = (color >> shift) & 255;
    return uint32_t((c + (255 - c) * highlight) * level) << shift;
  };
  return channel(16) | channel(8) | channel(0);
}

using Path = std::initializer_list<Point>;
lv_point_precise_t pixel(Point p) {
  return {lv_value_precise_t(p.x), lv_value_precise_t(p.y)};
}
void line(lv_layer_t *l, Point p, Point q, uint32_t color, int width,
          float opacity = 1, bool round_start = true, bool round_end = true) {
  const auto &clip = l->_clip_area;
  if (std::max(p.y, q.y) + width + 2 < clip.y1 ||
      std::min(p.y, q.y) - width - 2 > clip.y2 || opacity < .01f)
    return;
  lv_draw_line_dsc_t d;
  lv_draw_line_dsc_init(&d);
  d.p1 = pixel(p);
  d.p2 = pixel(q);
  d.width = width;
  d.round_start = round_start;
  d.round_end = round_end;
  d.opa = lv_opa_t(255 * opacity);
  d.color = lv_color_hex(color);
  lv_draw_line(l, &d);
}

// Fill a convex outline as a fan. Clip to the current panel tile before
// submitting draw tasks, without allocating another frame.
void fill(lv_layer_t *l, const Point *p, int count, uint32_t color,
          float opacity = 1) {
  for (int i = 2; i < count; ++i) {
    Point a = p[0], b = p[i - 1], c = p[i];
    // Include rounded coordinates, stroke caps and antialiased edge pixels.
    if (std::max({a.y, b.y, c.y}) < l->_clip_area.y1 - 4 ||
        std::min({a.y, b.y, c.y}) > l->_clip_area.y2 + 4)
      continue;
    lv_draw_triangle_dsc_t d;
    lv_draw_triangle_dsc_init(&d);
    d.p[0] = pixel(a);
    d.p[1] = pixel(b);
    d.p[2] = pixel(c);
    d.color = lv_color_hex(color);
    d.opa = lv_opa_t(255 * opacity);
    lv_draw_triangle(l, &d);
    // Cover antialiasing seams between adjacent triangles of one face.
    if (i != 2 && opacity >= 1)
      line(l, a, b, color, 2);
  }
}
// The car is a millimetre model: x forward from the front axle, y to its
// left, z up from the ground. See tools/generate_startup_model.py for which
// parts come from the scans.
struct Vec3 {
  float x, y, z;
};
Vec3 operator+(Vec3 a, Vec3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
Vec3 operator-(Vec3 a, Vec3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
Vec3 operator*(Vec3 a, float k) { return {a.x * k, a.y * k, a.z * k}; }
float dot(Vec3 a, Vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
Vec3 cross(Vec3 a, Vec3 b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
Vec3 mm(const model::Vec &v) { return {float(v.x), float(v.y), float(v.z)}; }
constexpr float kTau = 6.2831853f;
constexpr float kFocal = 1750;
constexpr float kRange = 9000;

// Screen position and distance along the view axis.
struct Spot {
  float x, y, depth;
};
Spot blend(Spot p, Spot q, float t) {
  return {p.x + (q.x - p.x) * t, p.y + (q.y - p.y) * t,
          p.depth + (q.depth - p.depth) * t};
}
Point flat(Spot s) { return {s.x, s.y}; }

// Circles from the front quarter toward the right side while the car is
// revealed, then holds still for the handoff to the instrument.
struct Camera {
  Vec3 eye, right, up, forward;
  explicit Camera(uint32_t ms) {
    float t = std::min(1.f, ms / 1400.f);
    float settle = 1 - (1 - t) * (1 - t);
    float turn = (38 + 25 * settle) * kTau / 360;
    float rise = (17 - 6 * settle) * kTau / 360;
    forward = {-std::cos(rise) * std::cos(turn), std::cos(rise) * std::sin(turn),
               -std::sin(rise)};
    right = {std::sin(turn), std::cos(turn), 0};
    up = cross(right, forward);
    eye = Vec3{-1000, 0, 560} - forward * kRange;
  }
  Spot view(Vec3 p) const {
    Vec3 d = p - eye;
    float depth = dot(d, forward);
    return {640 + kFocal * dot(d, right) / depth,
            305 - kFocal * dot(d, up) / depth, depth};
  }
};

struct Car {
  lv_layer_t *l;
  Camera camera;
  float plane; // The scan plane's x. It travels from the nose to the tail.
  float level;
  float flash;

  float shown(float x) const { return std::clamp((x - plane) / 140, 0.f, 1.f); }
  float glow(float x) const {
    return std::max(0.f, 1 - std::abs(x - plane - 90) / 330);
  }
  uint32_t paint(uint32_t color, float x, float shade = 1) const {
    return tint(color, std::min(1.f, level * shown(x) * shade), .62f * glow(x));
  }
  // Pixels per millimetre, and a little less light on the far side.
  static float size(float depth) { return kFocal / depth; }
  static float haze(float depth) {
    return std::clamp(.88f + (kRange - depth) * .00014f, .6f, 1.f);
  }
  void stroke(Spot p, Spot q, float x, uint32_t color, float width,
              bool round = true) const {
    if (shown(x) > 0)
      line(l, flat(p), flat(q),
           paint(color, x, haze(.5f * (p.depth + q.depth))),
           std::max(1, int(width + .5f)), 1, round, round);
  }
  // Round strokes overlap at the centre of each joint. Paint each coat
  // across neighbouring pieces before adding the next, so a tube's dark
  // contour can't cut across the green face of a tube welded to it.
  enum Coat { Outline, Enamel };
  void tube(Spot p, Spot q, float x, float shade, Coat coat,
            bool first, bool last) const {
    if (shown(x) <= 0)
      return;
    float depth = .5f * (p.depth + q.depth), width = 46 * size(depth);
    Point a = flat(p), b = flat(q);
    float light = haze(depth) * shade;
    if (coat == Outline) {
      line(l, a, b, paint(0x214823, x, light), int(width + 1.5f));
      return;
    }
    line(l, a, b, paint(0x64bf39, x, light), int(.78f * width + .5f));
    // Continue the reflection across internal caps, stopping at welds.
    float overlap = .38f * width / std::max(1.f, std::hypot(b.x - a.x, b.y - a.y));
    Point u = blend(a, b, first ? 0 : -overlap);
    Point v = blend(b, a, last ? 0 : -overlap);
    float lift = .19f * width;
    line(l, {u.x, u.y - lift}, {v.x, v.y - lift},
         paint(0x94e657, x, light), std::max(1, int(.28f * width + .5f)));
    Point fleck = blend(a, b, .37f);
    line(l, fleck, {fleck.x + 1, fleck.y - 1}, 0xffce62, 2, glow(x) * level);
  }
  void piece(const model::Stroke &s, int part, Coat coat = Enamel) const {
    float from = float(part) / s.parts, to = float(part + 1) / s.parts;
    Spot p = blend(spot(s.a), spot(s.b), from),
         q = blend(spot(s.a), spot(s.b), to);
    float x = model::points[s.a].x +
              (model::points[s.b].x - model::points[s.a].x) * .5f * (from + to);
    float k = size(.5f * (p.depth + q.depth)) / .194f;
    switch (s.style) {
    case model::Tube: {
      // Keep the opposite truss in shadow through the open cockpit.
      float y = model::points[s.a].y +
                (model::points[s.b].y - model::points[s.a].y) * .5f * (from + to);
      float shade = std::clamp(.73f - y * .00058f, .40f, 1.f);
      tube(p, q, x, shade, coat, part == 0, part + 1 == s.parts);
      break;
    }
    case model::Wing:
      stroke(p, q, x, 0x80d54c, 4 * k);
      break;
    case model::Gold:
      stroke(p, q, x, 0xe4b458, 3 * k);
      break;
    case model::Fin:
      stroke(p, q, x, 0x789487, 2);
      break;
    case model::Dim:
      stroke(p, q, x, 0x597560, 4 * k);
      break;
    case model::Spring:
      stroke(p, q, x, 0x3d1712, 9 * k);
      stroke(p, q, x, 0xc8523c, 5 * k);
      break;
    default:
      stroke(p, q, x, 0x7fa88a, 2);
    }
  }
  // Fill the part of a convex outline that the scan has passed, and trace
  // the scanner's line where it is still crossing.
  void slice(const Vec3 *ring, int count, uint32_t color, float opacity) const {
    Point outline[kRim + 2], cut[2];
    int corners = 0, cuts = 0;
    for (int i = 0; i < count; ++i) {
      Vec3 a = ring[i], b = ring[(i + 1) % count];
      if (a.x >= plane)
        outline[corners++] = flat(camera.view(a));
      if ((a.x >= plane) != (b.x >= plane)) {
        outline[corners] =
            flat(camera.view(a + (b - a) * ((plane - a.x) / (b.x - a.x))));
        cut[cuts++ & 1] = outline[corners++];
      }
    }
    if (corners < 3)
      return;
    fill(l, outline, corners, tint(color, level, cuts ? .1f : 0), opacity);
    if (cuts == 2)
      line(l, cut[0], cut[1], 0xb9fff0, 2, .85f * level);
  }
  // Panels are lit by their own slope. Their outlines follow at once, so
  // that a nearer neighbour cannot paint over them.
  void facet(const model::Facet &f) const {
    Vec3 ring[8];
    for (int i = 0; i < f.count; ++i)
      ring[i] = mm(model::points[model::corners[f.first + i]]);
    Vec3 a = ring[0], n = cross(ring[1] - a, ring[2] - a);
    float lit = .3f + .8f * std::abs(dot(n, {.35f, -.45f, .82f})) /
                          std::sqrt(dot(n, n));
    uint32_t base = 0x1c3226, edge = 0x7fa88a;
    float opacity = 1;
    switch (f.kind) {
    case model::Void:
      base = 0x020403;
      break;
    case model::Glass:
      base = 0x35504a, edge = 0x6f9486, opacity = .3f;
      break;
    case model::Panel:
      base = 0x0d1b15;
      break;
    case model::Aero:
      base = 0x18301f, edge = 0x89bc84;
      break;
    case model::Seat:
      base = 0x1a211e, edge = 0x64826a;
      break;
    default:
      break;
    }
    slice(ring, f.count, tint(base, std::min(1.f, lit)), opacity);
    for (int i = 0; i < f.count; ++i) {
      if (!(f.edges >> i & 1))
        continue;
      uint8_t from = model::corners[f.first + i],
              to = model::corners[f.first + (i + 1) % f.count];
      Spot p = spot(from), q = spot(to);
      int count = std::clamp(int(std::hypot(q.x - p.x, q.y - p.y) / 40) + 1, 1, 8);
      for (int j = 0; j < count; ++j) {
        float t = (j + .5f) / count;
        stroke(blend(p, q, float(j) / count), blend(p, q, float(j + 1) / count),
               model::points[from].x +
                   (model::points[to].x - model::points[from].x) * t,
               edge, 2);
      }
    }
  }
  static constexpr int kRim = 20;
  void wheel(const int16_t *at) const {
    const float cx = at[0], cy = at[1], side = cy > 0 ? 112 : -112;
    // The tyre face toward the camera is filled; the other shows its edge.
    const bool outside = (camera.eye.y - cy) * side > 0;
    const float near = outside ? cy + side : cy - side, far = 2 * cy - near;
    auto on = [&](float y, float radius, float angle) {
      return camera.view({cx + radius * std::cos(angle), y,
                          295 + radius * std::sin(angle)});
    };
    auto ring = [&](float radius, uint32_t color, float width) {
      for (int i = 0; i < kRim; ++i)
        stroke(on(near, radius, kTau * i / kRim),
               on(near, radius, kTau * (i + 1) / kRim),
               cx + radius * std::cos(kTau * (i + .5f) / kRim), color, width);
    };
    Vec3 disc[kRim];
    for (int i = 0; i < kRim; ++i) {
      float a = kTau * i / kRim, b = kTau * (i + 1) / kRim;
      Vec3 tread{cx + 295 * std::cos(a), cy, 295 + 295 * std::sin(a)};
      float x = cx + 295 * std::cos(.5f * (a + b));
      disc[i] = {tread.x, near, tread.z};
      // Draw the tread only where it turns toward the camera.
      if (dot(camera.eye - tread, {std::cos(a), 0, std::sin(a)}) > 0) {
        Vec3 band[] = {{tread.x, near, tread.z}, {tread.x, far, tread.z},
                       {cx + 295 * std::cos(b), far, 295 + 295 * std::sin(b)},
                       {cx + 295 * std::cos(b), near, 295 + 295 * std::sin(b)}};
        slice(band, 4, 0x101912, 1);
        stroke(on(far, 295, a), on(far, 295, b), x, 0x516d5b, 2);
        stroke(on(near, 295, a), on(far, 295, a), tread.x, 0x2c4033, 2);
        stroke(on(near, 295, .5f * (a + b)), on(far, 295, .5f * (a + b)), x,
               0x223228, 2);
      }
    }
    slice(disc, kRim, 0x0b110f, 1);
    float k = size(camera.view({cx, near, 295}).depth) / .194f;
    ring(295, 0x55825c, 2);
    ring(203, 0x9cad9e, 2 * k);
    ring(184, 0x3f5546, 2);
    for (int i = 0; i < 6; ++i) {
      float a = kTau * i / 6 + .3f;
      stroke(on(near, 44, a), on(near, 182, a - .1f),
             cx + 110 * std::cos(a), 0x475c4c, 6 * k);
    }
    ring(44, 0x607d63, 2 * k);
    Spot hub = camera.view({cx, near, 295});
    stroke(hub, {hub.x + 1, hub.y + 1, hub.depth}, cx, 0xd9ab50, 6 * k);
  }
  void lamp(const model::Vec &at) const {
    Vec3 c = mm(at);
    Spot s = camera.view(c);
    float k = size(s.depth) / .194f;
    for (float radius : {92.f, 60.f})
      for (int i = 0; i < 14; ++i) {
        float a = kTau * i / 14, b = kTau * (i + 1) / 14;
        stroke(camera.view(c + Vec3{0, radius * std::cos(a), radius * std::sin(a)}),
               camera.view(c + Vec3{0, radius * std::cos(b), radius * std::sin(b)}),
               c.x, radius > 80 ? 0xa5c4af : 0x55705f, radius > 80 ? 3 * k : 2);
      }
    float lit = flash * level * shown(c.x);
    for (int w : {71, 47, 30, 19})
      line(l, flat(s), {s.x + 1, s.y + 1}, 0xe7ffcf, int(.8f * w * k),
           lit * (w == 19   ? 1
                  : w == 30 ? .46f
                            : .10f));
    line(l, {s.x - 84 * k, s.y + 15 * k}, {s.x + 84 * k, s.y - 15 * k},
         0xffffdd, 2, lit * .8f);
  }
  // The scanner's line across the ground under the car.
  void sweep() const {
    float fade = std::clamp((1150 - plane) / 500, 0.f, 1.f) *
                 std::clamp((plane + 3350) / 700, 0.f, 1.f) * level;
    Point a = flat(camera.view({plane, -780, 0})),
          b = flat(camera.view({plane, 780, 0}));
    line(l, a, b, 0x67e8d0, 9, .09f * fade);
    line(l, a, b, 0xb9fff0, 2, .55f * fade);
  }

  enum : uint8_t { kSweep, kFacet, kStroke, kWheel, kLamp };
  struct Item {
    float depth;
    uint8_t type, id, part;
  };
  static Spot &spot(int i) {
    static Spot spots[std::size(model::points)];
    return spots[i];
  }
  // Paint from the back. A panel waits for its farthest corner, which keeps
  // the tubes and creases that lie on it in front.
  void draw() const {
    static Item items[std::size(model::facets) + model::pieces +
                      std::size(model::wheels) + std::size(model::lamps) + 1];
    for (size_t i = 0; i < std::size(model::points); ++i)
      spot(i) = camera.view(mm(model::points[i]));
    const float top = l->_clip_area.y1 - 16, bottom = l->_clip_area.y2 + 16;
    int count = 0;
    items[count++] = {1e9f, kSweep, 0, 0};
    for (size_t i = 0; i < std::size(model::facets); ++i) {
      const auto &f = model::facets[i];
      float low = 1e9f, high = -1e9f, depth = 0;
      for (int j = 0; j < f.count; ++j) {
        const Spot &s = spot(model::corners[f.first + j]);
        low = std::min(low, s.y), high = std::max(high, s.y);
        depth = std::max(depth, s.depth);
      }
      if (high >= top && low <= bottom)
        items[count++] = {depth, kFacet, uint8_t(i), 0};
    }
    for (size_t i = 0; i < std::size(model::strokes); ++i) {
      const auto &s = model::strokes[i];
      for (int j = 0; j < s.parts; ++j) {
        Spot p = blend(spot(s.a), spot(s.b), float(j) / s.parts),
             q = blend(spot(s.a), spot(s.b), float(j + 1) / s.parts);
        if (std::max(p.y, q.y) >= top && std::min(p.y, q.y) <= bottom)
          items[count++] = {.5f * (p.depth + q.depth) - 25, kStroke, uint8_t(i),
                            uint8_t(j)};
      }
    }
    for (size_t i = 0; i < std::size(model::wheels); ++i) {
      Spot s = camera.view({float(model::wheels[i][0]),
                            float(model::wheels[i][1]), 295});
      float reach = 330 * size(s.depth);
      if (s.y + reach >= top && s.y - reach <= bottom)
        items[count++] = {s.depth, kWheel, uint8_t(i), 0};
    }
    for (size_t i = 0; i < std::size(model::lamps); ++i) {
      Spot s = camera.view(mm(model::lamps[i]));
      if (s.y + 60 >= top && s.y - 60 <= bottom)
        items[count++] = {s.depth - 60, kLamp, uint8_t(i), 0};
    }
    std::sort(items, items + count, [](const Item &a, const Item &b) {
      if (a.depth != b.depth)
        return a.depth > b.depth;
      if (a.type != b.type)
        return a.type < b.type;
      return a.id != b.id ? a.id < b.id : a.part < b.part;
    });
    // Draw contours one piece (170 mm) behind their enamel. This
    // puts the contours of touching ends behind both tubes without
    // moving the lit surfaces in front of the wheels or bodywork.
    int outline = 0;
    for (int i = 0; i < count; ++i) {
      const Item &item = items[i];
      while (outline < count && items[outline].depth >= item.depth - 175) {
        const Item &back = items[outline++];
        if (back.type == kStroke && model::strokes[back.id].style == model::Tube)
          piece(model::strokes[back.id], back.part, Outline);
      }
      switch (item.type) {
      case kSweep:
        sweep();
        break;
      case kFacet:
        facet(model::facets[item.id]);
        break;
      case kStroke:
        piece(model::strokes[item.id], item.part);
        break;
      case kWheel:
        wheel(model::wheels[item.id]);
        break;
      default:
        lamp(model::lamps[item.id]);
      }
    }
  }
};

// Match positions along the cage by distance, so that the short bends at
// each corner expand into a smooth, evenly sampled instrument contour.
void morph(lv_layer_t *l, Mode mode, uint32_t ms) {
  const Camera camera(ms);
  std::array<Point, std::size(model::rail)> cage;
  std::array<float, std::size(model::rail)> distances{};
  for (size_t i = 0; i < cage.size(); ++i) {
    cage[i] = flat(camera.view(mm(model::points[model::rail[i]])));
    if (i)
      distances[i] = distances[i - 1] + std::hypot(cage[i].x - cage[i - 1].x,
                                                   cage[i].y - cage[i - 1].y);
  }
  auto rail = [&](float t) {
    float pos = t * distances.back();
    size_t i = 1;
    while (i + 1 < distances.size() && distances[i] < pos)
      ++i;
    return blend(cage[i - 1], cage[i],
                 (pos - distances[i - 1]) / (distances[i] - distances[i - 1]));
  };
  float t = ease(ms, 1130, kHandoffMs);
  float dim = ease(ms, 1420, kHandoffMs);
  float energy = ease(ms, 920, 1120);
  float spark = 1 - ease(ms, 1070, kHandoffMs);
  Point prev{};
  for (int i = 0; i <= 96; ++i) {
    float f = i / 96.f;
    Point target{60 + 1160 * f, 288};
    if (mode == Mode::Street) {
      float a = 3.14159265f * f;
      target = {640 - 540 * std::cos(a), 390 - 300 * std::sin(a)};
    } else if (mode == Mode::Track) {
      target.y = 167 - 116 * f + 47.096f * f * f;
    }
    Point p = blend(rail(f), target, t);
    if (i) {
      float shine = std::max(0.f, 1 - std::abs(spark - f) * 13);
      auto color = tint(shine > .89f ? 0xffda80 : 0x9aef61, 1 - .77f * dim,
                        .65f * shine);
      line(l, prev, p, 0x76e446, 18, energy * (1 - dim) * .10f);
      line(l, prev, p, color, 7 + int(7 * t), energy);
    }
    prev = p;
  }
}

// The lettering is drawn in its own slanted 863 x 76 coordinate system.
// A single moving reflection picks out the letters and the gold cut in X.
// The slash in the X grows to digit height, then sweeps right to left.
// Use the same edge to clip the convex letter shapes and mask the speed.
struct Slash {
  Point top, bottom;
  float xAt(float y) const {
    return top.x + (bottom.x - top.x) * (y - top.y) / (bottom.y - top.y);
  }
};

void wordmark(lv_layer_t *l, uint32_t ms, bool live, bool street) {
  float up = ease(ms, 1280, 1770);
  // Leave room for the front wing and the local sender row on live builds.
  float scale = (live ? .54f : .968f) * (1 - up) + .708f * up;
  float cx = live ? 406.f + 238.f * up : 644.f;
  float cy = (live ? 535.f : 639.f) * (1 - up) + 363 * up;
  bool wipe = street && ms >= 1800;
  float level = ease(ms, 365, 674) *
                (1 - (street ? ease(ms, 2100, 2240) : ease(ms, 1850, 2070)));
  if (wipe ? (l->_clip_area.y1 > 415 || l->_clip_area.y2 < 204)
           : (l->_clip_area.y1 > cy + 70 || l->_clip_area.y2 < cy - 45))
    return;
  float grow = wipe ? ease(ms, 1800, kSpeedRevealMs) : 0;
  cy -= 48 * grow;
  float travel = ease(ms, kSpeedRevealMs, kSpeedRevealEndMs);
  Slash slash{blend(Point{862, 333}, {924 - 498 * travel, 208}, grow),
              blend(Point{752, 411}, {828 - 498 * travel, 396}, grow)};
  if (wipe && ms >= kSpeedRevealMs) {
    Point mask[] = {{320, 215}, {slash.xAt(215), 215},
                    {slash.xAt(399), 399}, {320, 399}};
    fill(l, mask, 4, 0);
  }
  float sweep = -110 + 1200 * ease(ms, 575, 1075);
  auto draw = [&](int x, Path shape, uint32_t color = 0) {
    if (level <= 0)
      return;
    auto map = [&](Point p) {
      return Point{cx + scale * (x + p.x - 431 - .268f * (p.y - 38)),
                   cy + scale * (p.y - 38)};
    };
    float shine = std::max(0.f, 1 - std::abs(sweep - x - 50) / 128);
    // Retract the last letters into the expanding slash before it
    // starts to travel. Each convex path gains at most one vertex.
    Point polygon[8];
    int count = 0;
    Point a = map(*(shape.end() - 1));
    float margin = 200 * (1 - grow);
    for (Point vertex : shape) {
      Point b = map(vertex);
      if (!wipe) {
        polygon[count++] = b;
        continue;
      }
      float da = a.x - slash.xAt(a.y) - margin;
      float db = b.x - slash.xAt(b.y) - margin;
      if ((da <= 0) != (db <= 0))
        polygon[count++] = blend(a, b, da / (da - db));
      if (db <= 0)
        polygon[count++] = b;
      a = b;
    }
    uint32_t base = color ? color : x < 545 ? 0xe2ece5 : 0x82dc46;
    fill(l, polygon, count, tint(base, level, shine));
  };
  auto loop = [&](int x) {
    draw(x, {{0, 15}, {16, 0}, {86, 0}, {101, 14}, {74, 19}, {27, 19}});
    draw(x, {{0, 15}, {27, 14}, {27, 61}, {0, 61}});
    draw(x, {{74, 14}, {101, 14}, {101, 61}, {74, 61}});
    draw(x, {{0, 60}, {26, 56}, {75, 56}, {101, 60}, {86, 76}, {16, 76}});
  };
  draw(0, {{0, 0}, {100, 0}, {93, 18}, {0, 18}});
  draw(0, {{37, 17}, {64, 17}, {64, 76}, {37, 76}});
  draw(106, {{0, 0}, {27, 0}, {27, 61}, {0, 61}});
  draw(106, {{72, 0}, {99, 0}, {99, 61}, {72, 61}});
  draw(106, {{0, 60}, {27, 56}, {72, 56}, {99, 60}, {84, 76}, {15, 76}});
  draw(214, {{0, 0}, {27, 0}, {27, 76}, {0, 76}});
  draw(214, {{26, 0}, {88, 0}, {100, 12}, {73, 18}, {26, 18}});
  draw(214, {{73, 12}, {100, 12}, {100, 39}, {73, 39}});
  draw(214, {{42, 37}, {73, 37}, {100, 37}, {87, 51}, {45, 51}});
  draw(214, {{42, 47}, {72, 47}, {102, 76}, {68, 76}});
  draw(324, {{0, 0}, {27, 0}, {27, 76}, {0, 76}});
  for (float y : {0.f, 30.f, 59.f})
    draw(324, {{26, y}, {85, y}, {85, y + 17}, {26, y + 17}});
  for (float y : {0.f, 37.f})
    draw(324, {{71, y},
               {86, y},
               {99, y + 11},
               {99, y + 29},
               {86, y + 39},
               {71, y + 39}});
  loop(432);
  draw(545, {{0, 0}, {27, 0}, {27, 76}, {0, 76}});
  for (float y : {0.f, 58.f})
    draw(545, {{26, y}, {88, y}, {80, y + 18}, {26, y + 18}});
  draw(545, {{26, 29}, {77, 29}, {71, 46}, {26, 46}});
  draw(638, {{0, 0}, {34, 0}, {116, 76}, {81, 76}});
  draw(638, {{-3, 76}, {82, 0}, {117, 0}, {32, 76}});
  loop(762);
  if (wipe) {
    float fade = 1 - ease(ms, 2180, kSpeedRevealEndMs);
    float w = (5.7f - 3 * grow) * fade;
    Point edge[] = {{slash.top.x - w, slash.top.y}, {slash.top.x + w, slash.top.y},
                    {slash.bottom.x + w, slash.bottom.y},
                    {slash.bottom.x - w, slash.bottom.y}};
    fill(l, edge, 4, tint(0xf7c96b, fade));
    return;
  }
  draw(638, {{-44, 106}, {81, -5}, {97, -5}, {-28, 106}}, 0xf7c96b);
}
} // namespace

void signature(lv_layer_t *l, Mode mode, uint32_t ms, bool live) {
  if (ms < 1390 && l->_clip_area.y1 <= 565 && l->_clip_area.y2 >= 45)
    Car{l, Camera(ms), 1150 - 4500 * std::min(1.f, ms / 760.f),
        1 - ease(ms, 1030, 1390),
        ease(ms, 525, 603) * (1 - .74f * ease(ms, 610, 840))}
        .draw();
  if (ms >= 920 && ms < kHandoffMs && l->_clip_area.y1 < 410)
    morph(l, mode, ms);
  if (ms >= 365 && ms < (mode == Mode::Street ? kSpeedRevealEndMs : 2070))
    wordmark(l, ms, live, mode == Mode::Street);
}
} // namespace cluster::intro
