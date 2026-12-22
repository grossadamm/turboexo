#pragma once

#include "cluster/types.hpp"
#include <lvgl.h>
#include <utility>

namespace cluster::arctic {
constexpr uint32_t warning = 0xff655c;
inline uint32_t accent(Metric m, bool positive = false) {
  switch (m) {
  case Metric::OilPsi:
    return 0x77f7c7;
  case Metric::CoolantF:
    return 0x87ceff;
  case Metric::BoostPsi:
    return positive ? 0xffba59 : 0x63d5ff;
  default:
    return 0x55dfdf;
  }
}

// All fills use the same 234 px scale. Boost grows in either direction from
// the zero tick. Draw halos behind the opaque trough to keep the scale crisp.
inline void draw_bar(lv_layer_t *l, int left, int zero, int end, uint32_t rgb) {
  if (l->_clip_area.y2 < 692 || l->_clip_area.y1 > 725)
    return;
  int x = LV_MIN(zero, end), width = LV_ABS(end - zero);
  auto fill = [&](int x0, int y0, int w, int h, lv_color_t from, lv_color_t to,
                  bool vertical) {
    lv_draw_rect_dsc_t d;
    lv_draw_rect_dsc_init(&d);
    const lv_color_t stops[] = {from, to};
    lv_grad_init_stops(&d.bg_grad, stops, nullptr, nullptr, 2);
    if (vertical)
      lv_grad_vertical_init(&d.bg_grad);
    else
      lv_grad_horizontal_init(&d.bg_grad);
    d.bg_color = from;
    d.bg_opa = LV_OPA_COVER;
    lv_area_t area{x0, y0, x0 + w - 1, y0 + h - 1};
    lv_draw_rect(l, &d, &area);
  };
  lv_color_t color = lv_color_hex(rgb);
  if (width) {
    for (int pad : {8, 5, 2}) {
      lv_draw_rect_dsc_t d;
      lv_draw_rect_dsc_init(&d);
      d.bg_color = color;
      d.bg_opa = pad == 8 ? 9 : pad == 5 ? 16 : 23;
      d.radius = pad;
      const lv_area_t a{x - pad, 700 - pad, x + width + pad - 1, 717 + pad};
      lv_draw_rect(l, &d, &a);
    }
  }
  fill(left, 700, 234, 18, lv_color_hex(0x213643), lv_color_hex(0x0f1f2a),
       true);
  if (!width)
    return;
  auto start_color = lv_color_darken(color, 121);
  auto end_color = lv_color_darken(color, 25);
  if (end < zero)
    std::swap(start_color, end_color);
  fill(x, 700, width, 18, start_color, end_color, false);
  const auto edge = lv_color_lighten(color, 105);
  fill(x, 700, width, 1, lv_color_lighten(start_color, 96),
       lv_color_lighten(end_color, 96), false);
  fill(end < zero ? x : x + width - 1, 700, 1, 18, edge, edge, true);
}
} // namespace cluster::arctic
