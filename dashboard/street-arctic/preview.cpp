#include "cluster/dashboard.hpp"
#include "cluster/replay.hpp"
#include "effects.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

LV_FONT_DECLARE(cluster_text_26);

namespace {
using namespace arctic;
using namespace cluster;
constexpr int fps = 60;
Frame original, reference, result;
std::vector<int> lettering;

// Keep the simulator's tick marks, indicators, icons and typography. Replace
// just its 12 px elliptical stroke and the four horizontal fills.
void collect_lettering() {
  lettering.clear();
  for (int i = 0; i < W * H; ++i) {
    if (!(original[i] & 0xffffff))
      continue;
    int x = i % W, y = i / W;
    if (y >= 700 && y < 718)
      continue;
    if (y <= 390) {
      float dx = (x - 640) / 540.f, dy = (y - 390) / 300.f;
      if (std::abs(std::hypot(dx, dy) - 1) < .03f)
        continue;
    }
    lettering.push_back(i);
  }
}

void draw_lettering(float rpm, float reveal, float warning, bool sweep) {
  for (int i : lettering) {
    int x = i % W, y = i / W;
    RGB col(original[i]);
    // Match the original Arctic text tint on the simulator's muted labels.
    if (std::abs(col.r - col.g * (169.f / 181)) < 1.5f &&
        std::abs(col.b - col.g * (175.f / 181)) < 1.5f)
      col = RGB(0xacc0ca) * (col.g / 181);
    float light = 1;
    if (x < 200 && y < 36)
      col = RGB(0x78e6eb) * (col.g / 192);
    else if (y > 80 && y < 404) {
      if (y < 212 || std::abs(x - 640) > 313) {
        float u = std::atan2((390 - y) / 300.f, (640 - x) / 540.f) / pi;
        float near = std::round(8 * u) * 1000;
        float f = bell((near - rpm) / 365);
        if (y < 142 || std::abs(x - 640) > 492)
          f = bell((8000 * u - rpm) / 250);
        col = mix(col, white * (col.g / 192), f);
      } else {
        col = col * 1.031f;
      }
    }
    if (y >= 578 && y <= 619) {
      const int icons[] = {68, 414, 759, 1013};
      const RGB hues[] = {0x77f7c7, 0x87ceff, 0x55dfdf, 0x86d8fb};
      for (int j = 0; j < 4; j++)
        if (std::abs(x - icons[j]) < 18)
          col = hues[j] * (RGB(original[i]).g / 181);
    }
    if (y > 573 && y < 690 && x < 312 && warning > 0)
      col = mix(col, RGB(0xff655c) * (col.g / 208), warning);
    if (sweep &&
        ((x > 330 && x < 950 && y > 211 && y < 519) || (y >= 627 && y <= 682)))
      light = .46f;
    if (y > 570)
      light *= .45f + .55f * ease(1.8f * reveal - .72f * x / W);
    result[i] = (col * light + RGB(result[i]) * (1 - sat(col.g / 178))).pack();
  }
}

void transition(float bright, float blend) {
  if (blend == 1) {
    result = reference;
  } else if (blend > 0 || bright < 1) {
    for (int i = 0; i < W * H; i++)
      result[i] =
          (mix(RGB(result[i]), RGB(reference[i]), blend) * bright).pack();
  }
}
} // namespace

int main() {
  lv_init();
  auto *display = lv_display_create(W, H);
  lv_display_set_color_format(display, LV_COLOR_FORMAT_XRGB8888);
  lv_display_set_buffers(display, original.data(), nullptr, sizeof(original),
                         LV_DISPLAY_RENDER_MODE_FULL);
  lv_display_set_flush_cb(display,
                          [](lv_display_t *d, const lv_area_t *, uint8_t *) {
                            lv_display_flush_ready(d);
                          });
  Dashboard dash;
  dash.create(lv_screen_active());

  // Label staged effects separately from the recorded readings.
  auto *caption = lv_label_create(lv_screen_active());
  lv_obj_set_style_text_font(caption, &cluster_text_26, 0);
  lv_obj_set_style_text_align(caption, LV_TEXT_ALIGN_CENTER, 0);
  lv_obj_set_style_bg_color(caption, lv_color_black(), 0);
  lv_obj_set_style_bg_opa(caption, LV_OPA_COVER, 0);
  lv_obj_set_size(caption, 840, 30);
  lv_obj_set_pos(caption, 220, 8);

  Effects effects;
  RpmAnimation motion;
  History history;
  ViewState view;
  float trail = 0, fill[4]{};
  for (int n = 0; n < fps * 28; ++n) {
    double sec = double(n) / fps;
    uint64_t now = 100000 + std::lround(sec * 1000);
    bool compare = sec < 4, sweep = !compare && sec < 6.25;
    bool alert = sec >= 24.75 && sec < 27;
    float warning = alert ? .72f + .28f * bell((sec - 24.94) / .16) : 0;
    auto &s = view.telemetry;
    if (sweep) {
      s = Snapshot{};
      s.link = LinkState::Replay;
    } else {
      s = replay_sample(
          compare ? 31705 : 18750 + std::lround((sec - 6.25) * 1000), now);
    }
    if (sweep || alert) {
      lv_obj_remove_flag(caption, LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(caption,
                        sweep ? "DISPLAY TEST" : "DEMO / ECU PROTECTION: OIL");
      lv_obj_set_style_text_color(caption,
                                  lv_color_hex(sweep ? 0xacc0ca : 0xff7068), 0);
    } else {
      lv_obj_add_flag(caption, LV_OBJ_FLAG_HIDDEN);
    }
    dash.update(view, history, now);
    lv_refr_now(display);
    if (n == 0)
      reference = original;
    collect_lettering();

    float rpm =
        motion.step(!sweep, s.get(Metric::Rpm).value, now, false, s.link);
    float reveal = 1;
    if (sweep) {
      float t = sec - 4;
      reveal = ease((t - .18f) / 1.01f);
      rpm = 8000 * reveal - (8000 - 890) * ease((t - 1.31f) / .94f);
      for (int i = 0; i < 4; i++)
        fill[i] = ease((t - .19f - i * .076f) / .91f) *
                  (1 - ease((t - 1.37f) / .88f));
    } else {
      float target[] = {s.get(Metric::OilPsi).value / 100,
                        (s.get(Metric::CoolantF).value - 120) / 160,
                        s.get(Metric::FuelPercent).value / 100,
                        s.get(Metric::BoostPsi).value / 15};
      for (int i = 0; i < 4; i++) {
        if (i == 3 && target[i] * fill[i] < 0)
          fill[i] = 0;
        fill[i] += (target[i] - fill[i]) * (compare  ? 1.f
                                            : i == 3 ? .48f
                                                     : .27f);
      }
    }
    trail = std::max(rpm, trail - (trail - rpm) * .098f - 4.f);
    effects.draw(result, rpm, trail, fill, warning);
    draw_lettering(rpm, reveal, warning, sweep);
    float fade = compare ? 1 - ease((sec - 3.63) / .37) : ease((sec - 4) / .35);
    transition(fade, 1 - ease((sec - 1.18) / .85));
    if (std::fwrite(result.data(), sizeof(uint32_t), result.size(), stdout) !=
        result.size())
      return 1;
  }
  return std::fflush(stdout) != 0;
}
