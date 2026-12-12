#include "startup_art.hpp"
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
          float opacity = 1) {
  const auto &clip = l->_clip_area;
  if (std::max(p.y, q.y) + width + 2 < clip.y1 ||
      std::min(p.y, q.y) - width - 2 > clip.y2 || opacity < .01f)
    return;
  lv_draw_line_dsc_t d;
  lv_draw_line_dsc_init(&d);
  d.p1 = pixel(p);
  d.p2 = pixel(q);
  d.width = width;
  d.round_start = d.round_end = true;
  d.opa = lv_opa_t(255 * opacity);
  d.color = lv_color_hex(color);
  lv_draw_line(l, &d);
}

// The artwork is built from small convex faces. Clip to the current panel
// tile before submitting draw tasks, without allocating another frame.
template <class Map>
void face(lv_layer_t *l, Path path, Map map, uint32_t color) {
  auto a = map(path.begin()[0]), b = map(path.begin()[1]);
  for (auto it = path.begin() + 2; it != path.end(); ++it) {
    auto c = map(*it);
    // Include rounded coordinates, stroke caps and antialiased edge pixels.
    if (std::max({a.y, b.y, c.y}) >= l->_clip_area.y1 - 4 &&
        std::min({a.y, b.y, c.y}) <= l->_clip_area.y2 + 4) {
      lv_draw_triangle_dsc_t d;
      lv_draw_triangle_dsc_init(&d);
      d.p[0] = pixel(a);
      d.p[1] = pixel(b);
      d.p[2] = pixel(c);
      d.color = lv_color_hex(color);
      lv_draw_triangle(l, &d);
      // Cover antialiasing seams between adjacent triangles of one face.
      if (it != path.begin() + 2)
        line(l, a, b, color, 2);
    }
    b = c;
  }
}

// Original three-quarter drawing in the coordinates of the build photo.
Point project(Point p) {
  return {640 + .91f * (p.x - 813), 304 + .842f * (p.y - 574)};
}
constexpr Point cage[] = {{438, 464}, {470, 339}, {474, 332}, {482, 329},
                          {499, 328}, {652, 315}, {742, 325}, {754, 328},
                          {763, 335}, {770, 345}, {841, 439}};
struct Car {
  lv_layer_t *l;
  float light;
  float level;
  float gloss(Point p) const {
    return std::max(0.f, 1 - std::abs(p.x + .32f * p.y - light) / 99);
  }
  uint32_t paint(Point p, uint32_t color) const {
    float exposure =
        std::clamp((light - p.x - .32f * p.y + 155) / 155, .12f, 1.f);
    return tint(color, level * exposure, .54f * gloss(p));
  }
  void path(Path points, uint32_t color = 0x749e80, int width = 2) const {
    auto prev = project(*points.begin());
    for (auto i = points.begin() + 1; i != points.end(); ++i) {
      Point next = project(*i);
      int count = std::max(1, int(std::abs(next.x - prev.x) / 34));
      for (int j = 0; j < count; ++j) {
        auto a = blend(prev, next, float(j) / count),
             b = blend(prev, next, float(j + 1) / count);
        line(l, a, b, paint(blend(a, b, .5f), color), width);
      }
      prev = next;
    }
  }
  void tube(Path p) const {
    path(p, 0x1b4824, 10);
    path(p, 0x62be3c, 7);
    path(p, 0xa5ec64, 2);
    // Metallic flecks stay fixed on the tubes as the highlight travels.
    if (light < 1150) {
      for (auto i = p.begin() + 1; i != p.end(); ++i) {
        for (float f : {.18f, .37f, .46f, .8f}) {
          Point spot = project(blend(*(i - 1), *i, f));
          line(l, spot, {spot.x + 1, spot.y - 1}, 0xffce62, 2,
               gloss(spot) * level);
        }
      }
    }
  }
  void panel(Path p, uint32_t c) const {
    face(l, p, project,
         tint(c, level * std::clamp((light - project(*p.begin()).x) / 300, .12f,
                                    1.f)));
  }
  void wheel(float x, float y, float size) const {
    if (project({x, y - 135 * size}).y > l->_clip_area.y2 ||
        project({x, y + 130 * size}).y < l->_clip_area.y1)
      return;
    auto point = [&](float angle, float radius, float side = 0) {
      float dx = .65f * radius * std::cos(angle) + side,
            dy = radius * std::sin(angle);
      return Point{x + size * (.95f * dx + .31f * dy),
                   y + size * (.95f * dy - .31f * dx)};
    };
    constexpr float step = .19634954f;
    for (int i = 0; i < 32; ++i) {
      float a = step * i, b = step * (i + 1);
      if (i < 8 || i >= 24) {
        path({point(a, 110, 48), point(b, 110, 48)}, 0x516d5b, 2);
        path({point(a, 110), point(a, 107, 19), point(a, 112, 31),
              point(a, 110, 48)},
             0x2c4033);
      }
      path({point(a, 110), point(b, 110)}, 0x55825c);
      path({point(a, 79), point(b, 79)}, 0x9cad9e, 2);
      path({point(a, 17), point(b, 17)}, 0x607d63);
    }
    for (int i = 0; i < 10; ++i) {
      float a = .6283185f * i;
      path({point(a, 17), point(a - .09f, 75)}, 0x475c4c, 5);
    }
    path({{x - 2, y - 2}, {x + 2, y + 2}}, 0xd9ab50, 6);
  }
  void lamp(float x, float y, float scale, float flash) const {
    auto at = [&](int n) {
      float a = n * .392699f;
      return Point{x + 21 * scale * std::cos(a), y + 26 * scale * std::sin(a)};
    };
    for (int i = 0; i < 16; ++i)
      path({at(i), at(i + 1)}, 0xa5c4af, 3);
    Point p = project({x, y});
    for (int w : {71, 47, 30, 19})
      line(l, p, {p.x + 1, p.y + 1}, 0xe7ffcf, int(w * scale),
           flash * level *
               (w == 19   ? 1
                : w == 30 ? .46f
                          : .10f));
    line(l, {p.x - 105 * scale, p.y + 19}, {p.x + 105 * scale, p.y - 19},
         0xffffdd, 2, flash * level * .8f);
  }
  void draw(float flash) const {
    constexpr uint32_t gold = 0xe4b458;
    wheel(1044, 550, .86f);
    panel({{421, 487},
           {548, 436},
           {824, 448},
           {772, 649},
           {651, 675},
           {507, 610}},
          0x07130d);
    path({{420, 473}, {516, 565}, {651, 675}, {750, 646}}, 0x375c41);
    wheel(378, 548, .78f);
    // Rear wing and frame, including the cross-bracing behind the seat.
    path({{366, 303},
          {595, 287},
          {616, 301},
          {382, 322},
          {366, 303},
          {373, 328},
          {392, 336},
          {615, 315},
          {616, 301}},
         0x9dc69d);
    path({{389, 322}, {618, 303}}, 0x80d54c, 3);
    path({{412, 322}, {421, 360}, {438, 464}, {459, 403}, {421, 355}}, 0x70b755,
         4);
    path({{580, 308}, {594, 353}, {622, 388}}, 0x597560, 4);
    tube({{474, 346}, {660, 437}});
    tube({{632, 321}, {466, 416}});
    tube({{459, 416}, {631, 404}});
    tube({{467, 354}, {473, 473}});
    tube({{438, 464},
          {470, 339},
          {482, 329},
          {499, 328},
          {652, 315},
          {742, 325},
          {760, 333},
          {770, 345},
          {841, 439}});
    tube({{469, 334}, {524, 346}, {536, 349}, {545, 366}, {610, 501}});
    tube({{527, 346}, {751, 329}});
    tube({{450, 466},
          {454, 489},
          {503, 532},
          {564, 568},
          {668, 610},
          {789, 636}});
    tube({{465, 472},
          {479, 523},
          {522, 485},
          {558, 560},
          {610, 501},
          {667, 610},
          {702, 530},
          {757, 627}});
    tube({{440, 465}, {468, 473}, {524, 485}, {611, 502}, {788, 553}});
    panel({{601, 477}, {632, 353}, {681, 350}, {712, 457}}, 0x030706);
    path({{600, 479},
          {607, 418},
          {625, 414},
          {631, 358},
          {642, 348},
          {677, 348},
          {686, 397},
          {715, 407},
          {728, 461}},
         0x64826a, 3);
    path({{646, 401}, {661, 469}}, 0x4f9d3e, 7);
    path({{677, 401}, {685, 460}}, 0x4f9d3e, 7);
    path({{554, 503}, {533, 487}, {575, 475}, {605, 483}, {554, 503}});
    path({{720, 439},
          {728, 405},
          {753, 391},
          {779, 399},
          {790, 421},
          {781, 449},
          {749, 439},
          {722, 429}},
         0x597965, 5);
    path({{752, 627}, {820, 605}, {928, 676}, {811, 660}}, 0x387b32, 6);
    for (int i = 0; i < 7; ++i)
      path({{736.f + 3 * i, 580.f + 7 * i}, {758.f + 3 * i, 575.f + 7 * i}},
           0xceb075, 3);
    // Hood, grille and round lamps.
    panel({{619, 495},
           {876, 435},
           {947, 446},
           {999, 469},
           {1104, 536},
           {1150, 601},
           {1006, 669}},
          0x102319);
    panel({{689, 482}, {813, 508}, {946, 579}, {1007, 669}}, 0x20392b);
    path({{619, 495},
          {752, 464},
          {876, 435},
          {932, 442},
          {999, 469},
          {1060, 508},
          {1104, 536},
          {1150, 601},
          {1121, 627},
          {1006, 669},
          {830, 570},
          {793, 553},
          {619, 495}},
         0x7fa88a, 3);
    path({{675, 483}, {814, 508}, {948, 581}, {1007, 669}});
    path({{810, 452}, {981, 506}, {1080, 580}, {1124, 627}});
    path({{936, 586}, {1078, 580}});
    path({{680, 482}, {816, 508}, {861, 534}}, gold, 3);
    path({{849, 578},
          {913, 706},
          {1003, 744},
          {1095, 709},
          {1135, 680},
          {1122, 627}},
         0x507957, 3);
    path({{921, 694}, {1000, 720}, {1120, 676}}, 0x74a082, 3);
    path({{1002, 672}, {1117, 631}, {1117, 663}, {1004, 709}, {1002, 672}});
    for (int i = 0; i < 7; ++i)
      path({{1005, 674.f + 5 * i}, {1115, 634.f + 4.6f * i}}, 0x789487);
    wheel(708, 706, 1);
    // Planned low wing on the two visible spars.
    path({{937, 721}, {908, 743}, {978, 762}, {953, 729}, {937, 721}}, 0x91d758,
         6);
    path({{1132, 672}, {1149, 673}, {1181, 690}, {1153, 696}, {1123, 686}},
         0x91d758, 6);
    panel({{861, 800}, {1281, 641}, {1348, 676}, {950, 859}}, 0x102119);
    path({{861, 800}, {1281, 641}, {1348, 676}, {950, 859}, {861, 800}},
         0x82a98c, 3);
    path({{891, 820}, {1300, 657}});
    path({{934, 842}, {1332, 671}});
    path({{948, 856}, {1344, 676}}, 0x75d754, 5);
    path({{1281, 641},
          {1268, 600},
          {1294, 608},
          {1349, 652},
          {1352, 685},
          {1331, 677},
          {1281, 641}},
         0x89bc84, 3);
    path({{863, 805},
          {850, 746},
          {863, 744},
          {933, 794},
          {947, 814},
          {962, 873},
          {934, 865},
          {863, 805}},
         0x89bc84, 3);
    path({{865, 786}, {944, 847}}, 0x75d14c, 4);
    path({{890, 815}, {932, 848}}, gold, 3);
    lamp(794, 555, 1, flash);
    lamp(1040, 489, .78f, flash);
  }
};

// Match positions along the cage by distance, so that the short bends at
// each corner expand into a smooth, evenly sampled instrument contour.
Point rail(float t) {
  static const auto distances = [] {
    std::array<float, std::size(cage)> d{};
    for (size_t i = 1; i < d.size(); ++i)
      d[i] = d[i - 1] +
             std::hypot(cage[i].x - cage[i - 1].x, cage[i].y - cage[i - 1].y);
    return d;
  }();
  float pos = t * distances.back();
  size_t i = 1;
  while (i + 1 < distances.size() && distances[i] < pos)
    ++i;
  return project(
      blend(cage[i - 1], cage[i],
            (pos - distances[i - 1]) / (distances[i] - distances[i - 1])));
}
void morph(lv_layer_t *l, Mode mode, uint32_t ms) {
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
void wordmark(lv_layer_t *l, uint32_t ms, bool live) {
  float up = ease(ms, 1280, 1770);
  // Leave room for the front wing and the local sender row on live builds.
  float scale = (live ? .54f : .968f) * (1 - up) + .708f * up;
  float cx = live ? 406.f + 238.f * up : 644.f;
  float cy = (live ? 535.f : 639.f) * (1 - up) + 363 * up;
  float level = ease(ms, 365, 674) * (1 - ease(ms, 1850, 2070));
  if (l->_clip_area.y1 > cy + 70 || l->_clip_area.y2 < cy - 45 || level <= 0)
    return;
  float sweep = -110 + 1200 * ease(ms, 575, 1075);
  auto draw = [&](int x, Path shape, uint32_t color = 0) {
    auto map = [&](Point p) {
      return Point{cx + scale * (x + p.x - 431 - .268f * (p.y - 38)),
                   cy + scale * (p.y - 38)};
    };
    float shine = std::max(0.f, 1 - std::abs(sweep - x - 50) / 128);
    face(l, shape, map,
         tint(color     ? color
              : x < 545 ? 0xe2ece5
                        : 0x82dc46,
              level, shine));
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
  draw(638, {{-44, 106}, {81, -5}, {97, -5}, {-28, 106}}, 0xf7c96b);
}
} // namespace

void signature(lv_layer_t *l, Mode mode, uint32_t ms, bool live) {
  if (ms < 1390 && l->_clip_area.y1 <= 565 && l->_clip_area.y2 >= 45) {
    float intensity =
        (.43f + .57f * ease(ms, 0, 260)) * (1 - ease(ms, 1030, 1390));
    Car{l, -100 + 1680 * std::min(1.f, ms / 715.f), intensity}.draw(
        ease(ms, 525, 603) * (1 - .74f * ease(ms, 610, 840)));
  }
  if (ms >= 920 && ms < kHandoffMs && l->_clip_area.y1 < 410)
    morph(l, mode, ms);
  if (ms >= 365 && ms < 2070)
    wordmark(l, ms, live);
}
} // namespace cluster::intro
