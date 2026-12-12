#include "cluster/dashboard.hpp"
#include "cluster/replay.hpp"
#include "effects.hpp"
#include "track.hpp"
#include "tuning.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <vector>

LV_FONT_DECLARE(cluster_text_26);

namespace {
using namespace arctic;
using namespace cluster;
constexpr int fps = 60;
Frame original, reference, result;
std::vector<int> lettering;

// Keep the simulator's tick marks, indicators, icons and typography. Replace
// the original tachometer and lower fills in the two driving modes.
void collect_lettering(Mode mode) {
  lettering.clear();
  for (int i = 0; i < W * H; ++i) {
    if (!(original[i] & 0xffffff))
      continue;
    int x = i % W, y = i / W;
    if (mode != Mode::Tuning && y >= 700 && y < 718)
      continue;
    if (mode == Mode::Track && y < 190 && x >= 60 && x <= 1220) {
      float d = x - 60;
      if (y >= 165 - .10f * d + .000035f * d * d)
        continue;
    }
    if (mode == Mode::Street && y <= 390) {
      float dx = (x - 640) / 540.f, dy = (y - 390) / 300.f;
      if (std::abs(std::hypot(dx, dy) - 1) < .03f)
        continue;
    }
    lettering.push_back(i);
  }
}

// Tie the three readout labels to their traces. Keep AFR and its quality
// message independent of the colored channels.
RGB tuning_label(int x, int y, RGB col) {
  if (y >= 78 && y < 108) {
    if (x < 300)
      return trace_colors[0] * (col.g / 192);
    if (x >= 355 && x < 610)
      return trace_colors[1] * (col.g / 192);
    if (x >= 1040)
      return trace_colors[2] * (col.g / 192);
  }
  if (x < 245 && y >= 310 && y < 580) {
    if (y < 390)
      return trace_colors[0] * (col.b / 236);
    if (y < 500)
      return trace_colors[1] * (col.g / 235);
    return trace_colors[2] * (col.r / 255);
  }
  return col;
}

void draw_lettering(Mode mode, float rpm, float reveal, float warning,
                    bool sweep) {
  bool track = mode == Mode::Track;
  for (int i : lettering) {
    int x = i % W, y = i / W;
    RGB col(original[i]);
    // Match the original Arctic text tint on the simulator's muted labels.
    if (std::abs(col.r - col.g * (169.f / 181)) < 1.5f &&
        std::abs(col.b - col.g * (175.f / 181)) < 1.5f)
      col = RGB(0xacc0ca) * (col.g / 181);
    if (mode == Mode::Tuning) {
      result[i] = tuning_label(x, y, col).pack();
      continue;
    }
    float light = 1;
    if (x < 200 && y < 36)
      col = RGB(0x78e6eb) * (col.g / 192);
    else if (track && (y > 62 || x > 1000) && y > 47 && y < 175) {
      float tick = std::round((x - 60) / 145.f) * 1000;
      col = mix(col, white * (col.g / 192), bell((tick - rpm) / 350));
    } else if (track && y >= 470 && y < 510 && x < 220) {
      col = RGB(0x78e6eb) * (col.r / 255);
    } else if (!track && y > 80 && y < 404) {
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
      const int streetIcons[] = {68, 414, 759, 1013};
      const int trackIcons[] = {83, 422, 719, 998};
      const auto &icons = track ? trackIcons : streetIcons;
      const RGB hues[] = {0x77f7c7, 0x87ceff, 0x55dfdf, 0x86d8fb};
      for (int j = 0; j < 4; j++)
        if (std::abs(x - icons[j]) < 18)
          col = hues[track && (j == 1 || j == 2) ? 3 - j : j] *
                (RGB(original[i]).g / 181);
    }
    if (y > 573 && y < 690 && x < 312 && warning > 0)
      col = mix(col, RGB(0xff655c) * (col.g / 208), warning);
    if (sweep && (((track || (x > 330 && x < 950)) && y > 211 && y < 519) ||
                  (y >= 627 && y <= 682)))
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

int main(int argc, char **argv) {
  if (argc > 2)
    return 1;
  ViewState view;
  const char *name = argc > 1 ? argv[1] : "street";
  if (std::strcmp(name, "track") == 0)
    view.mode = Mode::Track;
  else if (std::strcmp(name, "tuning") == 0)
    view.mode = Mode::Tuning;
  else if (std::strcmp(name, "street") != 0)
    return 1;
  const bool track = view.mode == Mode::Track,
             tuning = view.mode == Mode::Tuning;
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
  lv_obj_set_size(caption, tuning ? 680 : 840, 30);
  lv_obj_set_pos(caption, tuning ? 300 : 220, 8);

  Effects effects;
  RpmAnimation motion;
  History history;
  const History empty;
  float trail = 0, fill[4]{};
  for (int n = 0; n < fps * 28; ++n) {
    double sec = double(n) / fps;
    uint64_t now = 100000 + std::lround(sec * 1000);
    bool compare = sec < 4, sweep = !compare && sec < 6.25;
    bool alert = sec >= 24.75 && sec < 27;
    float warning = alert ? .72f + .28f * bell((sec - 24.94) / .16) : 0;
    auto &s = view.telemetry;
    const uint32_t offset =
        compare ? 31705 : 18750 + std::lround(std::max(0., sec - 6.25) * 1000);
    if (tuning)
      replay_history(offset, now, history);
    if (sweep) {
      s = Snapshot{};
      s.link = LinkState::Replay;
    } else {
      s = replay_sample(offset, now);
    }
    if (sweep || alert || (track && n > 0)) {
      lv_obj_remove_flag(caption, LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(caption, sweep   ? "DISPLAY TEST"
                                 : alert ? "DEMO / ECU PROTECTION: OIL"
                                         : "REPLAY / SIM MPH + OIL TEMP");
      lv_obj_set_style_text_color(caption,
                                  lv_color_hex(alert ? 0xff7068 : 0xacc0ca), 0);
    } else {
      lv_obj_add_flag(caption, LV_OBJ_FLAG_HIDDEN);
    }
    // Only the stock reference needs LVGL traces. Arctic draws from the same
    // timestamped window, leaving the text and status in the original layer.
    dash.update(view, n == 0 ? history : empty, now);
    lv_refr_now(display);
    if (n == 0)
      reference = original;
    collect_lettering(view.mode);

    float rpm = 0, reveal = 1;
    if (tuning) {
      result.fill(0);
      if (sweep)
        reveal = ease((sec - 4.15) / 1.95);
      draw_traces(result, history, now, reveal);
    } else {
      rpm = motion.step(!sweep, s.get(Metric::Rpm).value, now, false, s.link);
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
        if (track) {
          target[1] = (s.get(Metric::OilTempF).value - 140) / 160;
          target[2] = (s.get(Metric::CoolantF).value - 120) / 120;
        }
        for (int i = 0; i < 4; i++) {
          if (i == 3 && target[i] * fill[i] < 0)
            fill[i] = 0;
          fill[i] += (target[i] - fill[i]) * (compare  ? 1.f
                                              : i == 3 ? .48f
                                                       : .27f);
        }
      }
      trail = std::max(rpm, trail - (trail - rpm) * .098f - 4.f);
      if (track) {
        result.fill(0);
        draw_ribbon(result, rpm, trail);
        Effects::bars(result, fill, warning, true);
      } else {
        effects.draw(result, rpm, trail, fill, warning);
      }
    }
    draw_lettering(view.mode, rpm, reveal, warning, sweep);
    float fade = compare ? 1 - ease((sec - 3.63) / .37) : ease((sec - 4) / .35);
    transition(fade, 1 - ease((sec - 1.18) / .85));
    if (std::fwrite(result.data(), sizeof(uint32_t), result.size(), stdout) !=
        result.size())
      return 1;
  }
  return std::fflush(stdout) != 0;
}
