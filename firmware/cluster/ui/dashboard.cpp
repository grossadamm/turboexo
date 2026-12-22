#include "cluster/dashboard.hpp"
#include "arctic_bars.hpp"
#include "arctic_tach.hpp"
#include "arctic_traces.hpp"
#include "startup_art.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>

LV_FONT_DECLARE(cluster_num_64);
LV_FONT_DECLARE(cluster_num_96);
LV_FONT_DECLARE(cluster_num_144);
LV_FONT_DECLARE(cluster_num_220);
LV_FONT_DECLARE(cluster_text_26);
LV_FONT_DECLARE(cluster_text_34);
extern "C" {
LV_IMAGE_DECLARE(cluster_icon_oil_can);
LV_IMAGE_DECLARE(cluster_icon_thermometer);
LV_IMAGE_DECLARE(cluster_icon_fuel);
LV_IMAGE_DECLARE(cluster_icon_gauge);
}
namespace cluster {
namespace {
// The offline design study composites its own effects over the original layout.
#ifdef CLUSTER_DESIGN_REFERENCE
constexpr bool reference = true;
#else
constexpr bool reference = false;
#endif
constexpr uint32_t ink = 0xf2f5f2, muted = reference ? 0xa9b5af : 0xacc0ca,
                   title = reference ? muted : 0x78e6eb, mint = 0xb1ebd4,
                   amber = 0xffc16b, cyan = 0x80d5ec, base = 0x293c31;
float clamp(float v, float a, float b) { return std::max(a, std::min(b, v)); }
void line(lv_layer_t *l, float x1, float y1, float x2, float y2, uint32_t c,
          int w = 2) {
  lv_draw_line_dsc_t d;
  lv_draw_line_dsc_init(&d);
  d.color = lv_color_hex(c);
  d.width = w;
  d.p1 = {(lv_value_precise_t)x1, (lv_value_precise_t)y1};
  d.p2 = {(lv_value_precise_t)x2, (lv_value_precise_t)y2};
  lv_draw_line(l, &d);
}
void rect(lv_layer_t *l, int x, int y, int w, int h, uint32_t c) {
  if (w <= 0 || h <= 0)
    return;
  lv_draw_rect_dsc_t d;
  lv_draw_rect_dsc_init(&d);
  d.bg_color = lv_color_hex(c);
  d.bg_opa = LV_OPA_COVER;
  lv_area_t a = {x, y, x + w - 1, y + h - 1};
  lv_draw_rect(l, &d, &a);
}
void text(lv_layer_t *l, int x, int y, int w, const char *s, const lv_font_t *f,
          uint32_t c = ink, lv_text_align_t align = LV_TEXT_ALIGN_LEFT) {
  lv_draw_label_dsc_t d;
  lv_draw_label_dsc_init(&d);
  d.text = s;
  d.text_local = 1;
  d.font = f;
  d.color = lv_color_hex(c);
  d.align = align;
  lv_area_t a = {x, y, x + w - 1, y + (int)f->line_height + 5};
  lv_draw_label(l, &d, &a);
}
const Reading &get(const Snapshot &s, Metric m) { return s.get(m); }
void val(char *out, size_t n, const Reading &r, uint64_t now, int decimals = 0,
         bool sign = false) {
  if (!fresh(r, now)) {
    std::snprintf(out, n, "--");
    return;
  }
  if (decimals == 2)
    std::snprintf(out, n, sign ? "%+.2f" : "%.2f", r.value);
  else if (decimals == 1)
    std::snprintf(out, n, sign ? "%+.1f" : "%.1f", r.value);
  else
    std::snprintf(out, n, sign ? "%+.0f" : "%.0f", r.value);
}
void header(lv_layer_t *l, const ViewState &v) {
  const auto &s = v.telemetry;
  const char *status = "";
  uint32_t c = amber;
  switch (s.link) {
  case LinkState::Replay:
    status = v.replay_paused ? "REPLAY PAUSED / SIM AUX"
             : !reference && v.mode == Mode::Track
                 ? "REPLAY / SIM MPH + OIL TEMP"
                 : "REPLAY / SIM AUX";
    c = muted;
    break;
  case LinkState::AwaitEcuReset:
    status = "RESET ECU, THEN HOLD MODE";
    break;
  case LinkState::Connecting:
    status = "CONNECTING";
    break;
  case LinkState::Live:
    status = "LIVE";
    c = muted;
    break;
  case LinkState::Stale:
    status = "ECU OFFLINE / STALE";
    break;
  case LinkState::Unsupported:
    status = "ECU UNSUPPORTED";
    break;
  case LinkState::TransportFault:
    status = "TX FAULT / RESET ECU, HOLD MODE";
    break;
  }
  if (s.protection_flags) {
    char b[80];
    std::snprintf(b, sizeof b, "ECU PROTECTION:%s%s%s%s%s%s",
                  s.protection_flags & 1 ? " RPM" : "",
                  s.protection_flags & 2 ? " MAP" : "",
                  s.protection_flags & 4 ? " OIL" : "",
                  s.protection_flags & 8 ? " AFR" : "",
                  s.protection_flags & 16 ? " COOLANT" : "",
                  s.protection_flags & 0xe0 ? " INPUT/OTHER" : "");
    text(l, 220, 8, 840, b, &cluster_text_26, 0xff7068, LV_TEXT_ALIGN_CENTER);
  } else
    text(l, 320, 8, 640, status, &cluster_text_26, c, LV_TEXT_ALIGN_CENTER);
  const char *log_status = v.logging_fault    ? "LOG ERROR"
                           : v.log_dropped    ? "LOG DROPS"
                           : v.logging_active ? "LOG"
                                              : "";
  if (*log_status)
    text(l, 45, 38, 175, log_status, &cluster_text_26,
         v.logging_fault || v.log_dropped ? amber : mint);
  if (v.peripheral_faults) {
    char f[80];
    std::snprintf(f, sizeof f, "CHECK:%s%s%s%s",
                  v.peripheral_faults & ButtonsFault ? " BUTTONS" : "",
                  v.peripheral_faults & AdcFault ? " SENSORS" : "",
                  v.peripheral_faults & PreferencesFault ? " PREFS" : "",
                  v.peripheral_faults & UartFault ? " UART" : "");
    text(l, 230, 38, 820, f, &cluster_text_26, amber, LV_TEXT_ALIGN_CENTER);
  } else if (s.get(Metric::OilPsi).quality == Quality::Unverified) {
    text(l, 320, 38, 640, "OIL PRESSURE UNVERIFIED", &cluster_text_26, muted,
         LV_TEXT_ALIGN_CENTER);
  }
}

void icon(lv_layer_t *l, int x, int y, int kind, uint32_t tint) {
  const lv_image_dsc_t *assets[] = {&cluster_icon_oil_can,
                                    &cluster_icon_thermometer,
                                    &cluster_icon_fuel, &cluster_icon_gauge};
  lv_draw_image_dsc_t d;
  lv_draw_image_dsc_init(&d);
  d.src = assets[kind];
  if (!reference) {
    d.recolor = lv_color_hex(tint);
    d.recolor_opa = LV_OPA_COVER;
  }
  lv_area_t a = {x, y, x + 31, y + 31};
  lv_draw_image(l, &d, &a);
}
struct Gauge {
  Metric m;
  const char *name;
  const char *unit;
  float lo, hi;
  const char *a;
  const char *b;
  const char *c;
  bool signed_value;
};
void gauges(lv_layer_t *l, const Snapshot &s, uint64_t now, const Gauge *g,
            const int *xs, uint32_t color, const InstrumentMotion &motion,
            uint32_t ms) {
  if (l->_clip_area.y2 < 566)
    return;
  for (int i = 0; i < 4; i++) {
    int x = xs[i];
    const auto &r = get(s, g[i].m);
    // Local ADC readings remain visible before the ECU connects.
    const bool local =
        s.link != LinkState::Replay &&
        (g[i].m == Metric::FuelPercent || g[i].m == Metric::OilTempF) &&
        r.quality == Quality::Valid && fresh(r, now);
    const float light = (ms >= Startup::kDurationMs || local)
                            ? 1.f
                            : intro::ease(ms, 1790 + i * 88, 2210 + i * 88);
    if (light <= 0)
      continue;
    const bool alert =
        !reference && protected_channel(g[i].m, s.protection_flags);
    const uint32_t label = alert ? arctic::warning : muted;
    const uint32_t value_color = alert ? arctic::warning : ink;
    char b[48];
    val(b, sizeof b, r, now, g[i].signed_value ? 1 : 0, g[i].signed_value);
    // Align the label, reading, and scale to the accepted baselines.  The
    // unit shares the reading baseline and the complete group stays centered.
    constexpr int label_baseline = 610, value_baseline = 675;
    constexpr int bar_y = 700, bar_height = 18, scale_baseline = 756;
    const int label_y = label_baseline - (cluster_text_26.line_height -
                                          cluster_text_26.base_line);
    const int value_y = value_baseline -
                        (cluster_num_64.line_height - cluster_num_64.base_line);
    const int unit_y = value_baseline - (cluster_text_26.line_height -
                                         cluster_text_26.base_line);
    const int scale_y = scale_baseline - (cluster_text_26.line_height -
                                          cluster_text_26.base_line);
    lv_point_t label_size{};
    lv_text_get_size(&label_size, g[i].name, &cluster_text_26, 0, 0, 1000,
                     LV_TEXT_FLAG_NONE);
    constexpr int icon_width = 32, icon_gap = 10;
    const int label_left = x - (icon_width + icon_gap + label_size.x) / 2;
    icon(l, label_left, label_y - 4,
         i == 0 ? 0
                : (g[i].m == Metric::FuelPercent ? 2
                                                 : (g[i].signed_value ? 3 : 1)),
         alert ? arctic::warning : arctic::accent(g[i].m));
    text(l, label_left + icon_width + icon_gap, label_y, label_size.x + 4,
         g[i].name, &cluster_text_26, label);
    lv_point_t value_size{}, unit_size{};
    lv_text_get_size(&value_size, b, &cluster_num_64, 0, 0, 1000,
                     LV_TEXT_FLAG_NONE);
    lv_text_get_size(&unit_size, g[i].unit, &cluster_text_26, 0, 0, 1000,
                     LV_TEXT_FLAG_NONE);
    constexpr int unit_gap = 10;
    int group_left = x - (value_size.x + unit_gap + unit_size.x) / 2;
    text(l, group_left, value_y, value_size.x + 4, b, &cluster_num_64,
         value_color);
    text(l, group_left + value_size.x + unit_gap, unit_y, unit_size.x + 4,
         g[i].unit, &cluster_text_26, muted);
    int left = x - 117;
    if constexpr (reference) {
      rect(l, left, bar_y, 234, bar_height, base);
      if (fresh(r, now)) {
        float f = clamp((r.value - g[i].lo) / (g[i].hi - g[i].lo), 0, 1),
              z = g[i].signed_value ? 0.5f : 0;
        int start = left + (int)(234 * std::min(f, z)),
            width = (int)(234 * std::abs(f - z));
        rect(l, start, bar_y, width, bar_height, color);
      }
    } else {
      const int zero = g[i].signed_value ? x : left;
      const float value = motion.value(g[i].m);
      const float portion =
          clamp((value - g[i].lo) / (g[i].hi - g[i].lo), 0, 1);
      const int end = fresh(r, now) ? left + int(234 * portion + .5f) : zero;
      arctic::draw_bar(l, left, zero, end,
                       alert ? arctic::warning
                             : arctic::accent(g[i].m, end > zero));
    }
    for (int j = 0; j <= 4; j++) {
      int p = left + 234 * j / 4;
      line(l, p, bar_y + bar_height + 4, p,
           bar_y + bar_height + 4 + (j % 2 ? 4 : 8), muted, 2);
    }
    if (g[i].signed_value)
      line(l, x, bar_y - 3, x, bar_y + bar_height + 3, ink, 2);
    text(l, left - 40, scale_y, 80, g[i].a, &cluster_text_26, muted,
         LV_TEXT_ALIGN_CENTER);
    text(l, x - 30, scale_y, 60, g[i].b, &cluster_text_26, muted,
         LV_TEXT_ALIGN_CENTER);
    text(l, left + 194, scale_y, 80, g[i].c, &cluster_text_26, muted,
         LV_TEXT_ALIGN_CENTER);
    if (light < 1) {
      const int half = (xs[1] - xs[0]) / 2;
      intro::reveal(l, {x - half, 570, x + half - 1, 799}, light);
    }
  }
}
uint32_t scale_mark(const InstrumentMotion &motion, float mark, float spread) {
  if (reference || !motion.available)
    return muted;
  const float distance = (motion.rpm - mark) / spread;
  if (std::abs(distance) >= 2.5f)
    return muted;
  const auto white = lv_color_hex(0xf7fdff);
  const auto strength =
      static_cast<uint8_t>(255.f * std::exp(-distance * distance));
  return lv_color_to_u32(lv_color_mix(white, lv_color_hex(muted), strength));
}
void street(lv_layer_t *l, const ViewState &v, uint64_t now,
            const InstrumentMotion &motion, uint32_t ms) {
  auto &s = v.telemetry;
  text(l, 45, 8, 200, "STREET", &cluster_text_26, title);
  text(l, 1040, 8, 195, "RPM x 1000", &cluster_text_26, muted,
       LV_TEXT_ALIGN_RIGHT);
  header(l, v);
  if constexpr (reference) {
    float rpm = clamp(motion.rpm / 8000, 0, 1);
    for (int i = 0; i < 96; i++) {
      float a = 3.14159265f + i * 3.14159265f / 96,
            b = 3.14159265f + (i + 1) * 3.14159265f / 96;
      line(l, 640 + 540 * cos(a), 390 + 300 * sin(a), 640 + 540 * cos(b),
           390 + 300 * sin(b), i < rpm * 96 ? mint : base, 12);
    }
  } else {
    arctic::draw_tach(l, false, motion.rpm, motion.trail, motion.available);
  }
  for (int i = 0; i <= 16; i++) {
    float a = 3.14159265f + i * 3.14159265f / 16;
    float cs = cos(a), sn = sin(a);
    line(l, 640 + 520 * cs, 390 + 280 * sn, 640 + (i % 2 ? 510 : 502) * cs,
         390 + (i % 2 ? 270 : 262) * sn, scale_mark(motion, i * 500.f, 250.f),
         i % 2 ? 2 : 3);
    if (i % 2 == 0) {
      char b[8];
      std::snprintf(b, sizeof b, "%d", i / 2);
      text(l, 640 + 472 * cs - 25, 390 + 232 * sn - 18, 50, b, &cluster_text_34,
           scale_mark(motion, i * 500.f, 365.f), LV_TEXT_ALIGN_CENTER);
    }
  }
  if (ms >= intro::kSpeedRevealMs) {
    // The moving X covers the unrevealed portion of the normal readout.
    char b[48];
    val(b, sizeof b, get(s, Metric::SpeedMph), now);
    text(l, 330, 220, 620, b, &cluster_num_220, ink, LV_TEXT_ALIGN_CENTER);
  }
  if (ms >= 2050) {
    char b[48];
    text(l, 540, 404, 200, "MPH", &cluster_text_34, muted, LV_TEXT_ALIGN_CENTER);
    val(b, sizeof b, get(s, Metric::Rpm), now);
    lv_point_t size{};
    lv_text_get_size(&size, b, &cluster_num_64, 0, 0, 400, LV_TEXT_FLAG_NONE);
    lv_point_t unit_size{};
    lv_text_get_size(&unit_size, "RPM", &cluster_text_26, 0, 0, 200,
                     LV_TEXT_FLAG_NONE);
    int left = 640 - (size.x + 12 + unit_size.x) / 2;
    text(l, left, 449, size.x + 4, b, &cluster_num_64,
         !reference && protected_channel(Metric::Rpm, s.protection_flags)
             ? arctic::warning
             : ink);
    text(l, left + size.x + 12, 480, unit_size.x + 4, "RPM", &cluster_text_26,
         muted);
    if (ms < Startup::kDurationMs)
      intro::reveal(l, {320, 400, 960, 540}, intro::ease(ms, 2050, 2350));
  }
}

void street_gauges(lv_layer_t *l, const Snapshot &s, uint64_t now,
                   const InstrumentMotion &motion, uint32_t ms) {
  const Gauge g[] = {
      {Metric::OilPsi, "OIL PRESSURE", "psi", 0, 100, "0", "50", "100", false},
      {Metric::CoolantF, "COOLANT", "°F", 120, 280, "120", "200", "280", false},
      {Metric::FuelPercent, "FUEL", "%", 0, 100, "E", "1/2", "F", false},
      {Metric::BoostPsi, "BOOST / VAC", "psi", -15, 15, "-15", "0", "+15",
       true}};
  const int xs[] = {175, 485, 795, 1105};
  gauges(l, s, now, g, xs, mint, motion, ms);
}
void track(lv_layer_t *l, const ViewState &v, uint64_t now,
           const InstrumentMotion &motion, uint32_t ms) {
  auto &s = v.telemetry;
  text(l, 55, 8, 200, "TRACK", &cluster_text_26, title);
  text(l, 1040, 8, 185, "RPM x 1000", &cluster_text_26, muted,
       LV_TEXT_ALIGN_RIGHT);
  header(l, v);
  if constexpr (reference) {
    float rpm = clamp(motion.rpm / 8000, 0, 1);
    for (int i = 0; i < 116; i++) {
      float x = 60 + i * 10,
            y = 167 - .10f * (x - 60) + .000035f * (x - 60) * (x - 60),
            h = 18 + (x - 60) / 1160 * 50;
      rect(l, (int)x, (int)y, 11, (int)h, i < rpm * 116 ? amber : 0x383126);
    }
  } else {
    arctic::draw_tach(l, true, motion.rpm, motion.trail, motion.available);
  }
  for (int i = 0; i <= 8; i++) {
    int x = 60 + i * 145;
    float y = 167 - .10f * (x - 60) + .000035f * (x - 60) * (x - 60);
    char b[8];
    std::snprintf(b, sizeof b, "%d", i);
    text(l, x - 15, (int)y - 43, 30, b, &cluster_text_26,
         scale_mark(motion, i * 1000.f, 350.f), LV_TEXT_ALIGN_CENTER);
  }
  if (ms >= 2050) {
    char b[48];
    val(b, sizeof b, get(s, Metric::Rpm), now);
    text(l, 55, 245, 730, b, &cluster_num_220,
         !reference && protected_channel(Metric::Rpm, s.protection_flags)
             ? arctic::warning
             : ink);
    text(l, 65, 470, 200, "RPM", &cluster_text_34, reference ? amber : title);
    val(b, sizeof b, get(s, Metric::SpeedMph), now);
    text(l, 800, 299, 420, b, &cluster_num_144, ink, LV_TEXT_ALIGN_RIGHT);
    text(l, 1020, 470, 200, "MPH", &cluster_text_34, muted, LV_TEXT_ALIGN_RIGHT);
    if (ms < Startup::kDurationMs)
      intro::reveal(l, {0, 215, 1279, 540}, intro::ease(ms, 2050, 2350));
  }
}

void track_gauges(lv_layer_t *l, const Snapshot &s, uint64_t now,
                  const InstrumentMotion &motion, uint32_t ms) {
  const Gauge g[] = {
      {Metric::OilPsi, "OIL PRESSURE", "psi", 0, 100, "0", "50", "100", false},
      {Metric::OilTempF, "OIL TEMP", "°F", 140, 300, "140", "220", "300",
       false},
      {Metric::CoolantF, "COOLANT", "°F", 120, 240, "120", "180", "240", false},
      {Metric::BoostPsi, "BOOST / VAC", "psi", -15, 15, "-15", "0", "+15",
       true}};
  const int xs[] = {190, 490, 790, 1090};
  gauges(l, s, now, g, xs, amber, motion, ms);
}
void tuning(lv_layer_t *l, const ViewState &v, const History &h, uint64_t now) {
  const auto &s = v.telemetry;
  text(l, 55, 8, 300, "TUNING / TRACE", &cluster_text_26, cyan);
  header(l, v);
  const int xs[] = {55, 355, 630, 1040};
  const char *names[] = {"ENGINE", "LOAD", "RAW AFR / UNVERIFIED", "THROTTLE"};
  const Metric ms[] = {Metric::Rpm, Metric::MapKpa, Metric::AfrRaw,
                       Metric::TpsPercent};
  const char *units[] = {"RPM", "kPa ABS", "TARGET", "TPS %"};
  constexpr uint32_t fields[] = {arctic::trace_colors[0],
                                 arctic::trace_colors[1], muted,
                                 arctic::trace_colors[2]};
  for (int i = 0; i < 4; i++) {
    text(l, xs[i], 78, i == 2 ? 400 : 240, names[i], &cluster_text_26,
         reference ? muted : fields[i]);
    char b[48];
    val(b, sizeof b, get(s, ms[i]), now, i == 2 ? 1 : 0);
    const int value_width = i == 0 ? 285 : (i == 2 ? 380 : 240);
    lv_point_t measured{};
    lv_text_get_size(&measured, b, &cluster_num_96, 0, 0, 1000,
                     LV_TEXT_FLAG_NONE);
    const lv_font_t *value_font =
        measured.x > value_width ? &cluster_num_64 : &cluster_num_96;
    text(l, xs[i], 110, value_width, b, value_font,
         !reference && protected_channel(ms[i], s.protection_flags)
             ? arctic::warning
             : ink);
    if (i == 2) {
      char target[24], label[64];
      if (s.target_echo_possible)
        std::snprintf(target, sizeof target, "--");
      else
        val(target, sizeof target, get(s, Metric::AfrTarget), now, 1);
      const bool warming = s.link == LinkState::Live &&
                           s.target_echo_possible && (s.engine_flags & 1) &&
                           !(s.engine_flags & 2) && s.synchronized &&
                           fresh(get(s, Metric::Rpm), now);
      std::snprintf(label, sizeof label, "TARGET %s%s", target,
                    warming ? " / WARMUP" : "");
      text(l, xs[i], 215, 400, label, &cluster_text_26, muted);
    } else
      text(l, xs[i], 215, 240, units[i], &cluster_text_26, muted);
  }
  const char *labels[] = {"RPM", "MAP / kPa", "TPS / %"};
  const uint32_t colors[] = {cyan, mint, amber};
  if constexpr (!reference)
    arctic::draw_traces(l, h, now);
  for (int lane = 0; lane < 3; lane++) {
    int basey = 365 + lane * 110;
    text(l, 55, basey - 48, 190, labels[lane], &cluster_text_26,
         reference ? colors[lane] : arctic::trace_colors[lane]);
    if constexpr (!reference)
      continue;
    const float maxes[] = {8000, 180, 100};
    bool have = false;
    float px = 0, py = 0;
    for (size_t i = 0; i < h.size(); i++) {
      const auto &p = h.at(i);
      if (p.time_ms > now || now - p.time_ms > kHistoryWindowMs ||
          !(p.valid_mask & (1 << lane))) {
        have = false;
        continue;
      }
      float value = lane == 0 ? p.rpm : lane == 1 ? p.map_kpa : p.tps_percent;
      if (!std::isfinite(value)) {
        have = false;
        continue;
      }
      float x = 250 +
                970 * (1.0f - (float)(now - p.time_ms) / kHistoryWindowMs),
            y = basey - 70 * clamp(value / maxes[lane], 0, 1);
      if (have)
        line(l, px, py, x, y, colors[lane], 4);
      px = x;
      py = y;
      have = true;
    }
  }
  text(l, 250, 608, 100, "-8 s", &cluster_text_26, muted);
  text(l, 1120, 608, 100, "NOW", &cluster_text_26, muted, LV_TEXT_ALIGN_RIGHT);
  const char *names2[] = {"ADVANCE", "PW", "DUTY", "CLT / IAT", "BATTERY"};
  const Metric mm[] = {Metric::AdvanceDeg, Metric::PulseWidthMs,
                       Metric::InjectorDutyPercent, Metric::CoolantF,
                       Metric::BatteryV};
  const int xx[] = {55, 280, 505, 730, 1030};
  for (int i = 0; i < 5; i++) {
    text(l, xx[i], 665, 240, names2[i], &cluster_text_26, muted);
    char b[48], out[80];
    val(b, sizeof b, get(s, mm[i]), now,
        i == 1                       ? 2
        : i == 0 || i == 2 || i == 4 ? 1
                                     : 0);
    if (i == 3) {
      char second[24];
      val(second, sizeof second, get(s, Metric::IatF), now);
      if (!reference &&
          protected_channel(Metric::CoolantF, s.protection_flags)) {
        // The adjacent intake temperature has its own independent reading.
        lv_point_t size{};
        lv_text_get_size(&size, b, &cluster_text_34, 0, 0, 1000,
                         LV_TEXT_FLAG_NONE);
        text(l, xx[i], 710, size.x + 4, b, &cluster_text_34, arctic::warning);
        std::snprintf(out, sizeof out, " / %s °F", second);
        text(l, xx[i] + size.x, 710, 240 - size.x, out, &cluster_text_34);
        continue;
      }
      std::snprintf(out, sizeof out, "%s / %s °F", b, second);
    } else
      std::snprintf(out, sizeof out, "%s %s", b,
                    i == 0   ? "deg"
                    : i == 1 ? "ms"
                    : i == 2 ? "%"
                             : "V");
    text(l, xx[i], 710, 240, out, &cluster_text_34);
  }
}
// The screen is redrawn in parts. Each test below is true when draw_event
// would paint the same pixels in its part for both states, so anything the
// drawing code starts to read must be added to the test for the part it
// draws in. The host render test compares partial redraws with full ones.
constexpr lv_area_t kUpperArea{0, 0, 1279, 565};
constexpr lv_area_t kGaugeArea{0, 566, 1279, 799};
constexpr lv_area_t kTraceArea{242, 287, 1228, 593};

bool same_reading(const Reading &a, uint64_t a_now, const Reading &b,
                  uint64_t b_now) {
  const bool shown = fresh(a, a_now);
  return a.quality == b.quality && shown == fresh(b, b_now) &&
         (!shown || a.value == b.value);
}
// The header, the tach and every number: all of Tuning except its traces,
// and all of Street and Track above the gauge strip.
bool same_readouts(const ViewState &a, const InstrumentMotion &a_motion,
                   uint64_t a_now, const ViewState &b,
                   const InstrumentMotion &b_motion, uint64_t b_now) {
  const auto &s = a.telemetry, &t = b.telemetry;
  if (a.replay_paused != b.replay_paused ||
      a.peripheral_faults != b.peripheral_faults ||
      a.logging_active != b.logging_active ||
      a.logging_fault != b.logging_fault ||
      !a.log_dropped != !b.log_dropped || s.link != t.link ||
      s.engine_flags != t.engine_flags ||
      s.protection_flags != t.protection_flags ||
      s.synchronized != t.synchronized ||
      s.target_echo_possible != t.target_echo_possible)
    return false;
  // Tuning has no tach.
  if (a.mode != Mode::Tuning &&
      (a_motion.available != b_motion.available ||
       a_motion.rpm != b_motion.rpm || a_motion.trail != b_motion.trail))
    return false;
  for (size_t i = 0; i < kMetricCount; i++)
    if (!same_reading(s.values[i], a_now, t.values[i], b_now))
      return false;
  return true;
}
// The four gauges along the bottom of Street and Track.
bool same_gauges(const Snapshot &s, const InstrumentMotion &s_motion,
                 uint64_t s_now, const Snapshot &t,
                 const InstrumentMotion &t_motion, uint64_t t_now) {
  if (s.link != t.link || s.protection_flags != t.protection_flags)
    return false;
  for (auto m : kBarMetrics)
    if (!same_reading(s.get(m), s_now, t.get(m), t_now) ||
        s_motion.value(m) != t_motion.value(m))
      return false;
  return true;
}
// The Tuning traces, which scroll with the clock.
bool same_traces(const History &a, uint64_t a_now, const History &b,
                 uint64_t b_now) {
  if (a.size() != b.size() || (a.size() != 0 && a_now != b_now))
    return false;
  for (size_t i = 0; i < a.size(); i++) {
    const auto &p = a.at(i), &q = b.at(i);
    if (p.time_ms != q.time_ms || p.rpm != q.rpm || p.map_kpa != q.map_kpa ||
        p.tps_percent != q.tps_percent || p.valid_mask != q.valid_mask)
      return false;
  }
  return true;
}
} // namespace
void Dashboard::create(lv_obj_t *parent) {
  root_ = lv_obj_create(parent);
  lv_obj_remove_style_all(root_);
  lv_obj_set_size(root_, 1280, 800);
  lv_obj_set_pos(root_, 0, 0);
  lv_obj_set_style_bg_color(root_, lv_color_black(), 0);
  lv_obj_set_style_bg_opa(root_, LV_OPA_COVER, 0);
  lv_obj_clear_flag(root_, LV_OBJ_FLAG_SCROLLABLE);
  lv_obj_add_event_cb(root_, draw_event, LV_EVENT_DRAW_MAIN, this);
}
void Dashboard::update(const ViewState &v, const History &h, uint64_t now,
                       bool wrapped, uint64_t wall_ms) {
  const uint32_t startup_ms = startup_.step(v, wall_ms);
  const InstrumentMotion shown = motion_;
  motion_.update(v, now, wrapped);
  // Only the parts whose picture changed are rendered again. The intro and
  // a mode change repaint everything.
  const bool all = startup_ms != startup_ms_ || v.mode != view_.mode;
  const bool readouts =
      all || !same_readouts(view_, shown, now_, v, motion_, now);
  const bool tuning_mode = v.mode == Mode::Tuning;
  const bool lower =
      all || (tuning_mode ? !same_traces(history_, now_, h, now)
                          : !same_gauges(view_.telemetry, shown, now_,
                                         v.telemetry, motion_, now));
  startup_ms_ = startup_ms;
  view_ = v;
  history_ = h;
  now_ = now;
  if (!root_)
    return;
  if (all || (tuning_mode && readouts)) {
    lv_obj_invalidate(root_);
    return;
  }
  if (readouts)
    lv_obj_invalidate_area(root_, &kUpperArea);
  if (lower)
    lv_obj_invalidate_area(root_, tuning_mode ? &kTraceArea : &kGaugeArea);
}
void Dashboard::draw_event(lv_event_t *e) {
  auto *self = static_cast<Dashboard *>(lv_event_get_user_data(e));
  auto *l = lv_event_get_layer(e);
  const auto &v = self->view_;
  const uint32_t ms = self->startup_ms_;

  // Only geometry is swept; measured values and persistent motion stay real.
  InstrumentMotion display = self->motion_;
  if (ms >= intro::kHandoffMs && ms < 2440 && v.mode != Mode::Tuning) {
    const float up = intro::ease(ms, intro::kHandoffMs, 2035);
    const float down = intro::ease(ms, 2035, 2440);
    display.rpm = 8000.f * up * (1.f - down) + self->motion_.rpm * down;
    display.trail = display.rpm;
    display.available = true;
  }

  if (ms < intro::kHandoffMs) {
    // Only a valid local sender is shown before the staggered reveal.
    if (v.mode == Mode::Street)
      street_gauges(l, v.telemetry, self->now_, self->motion_, ms);
    else if (v.mode == Mode::Track)
      track_gauges(l, v.telemetry, self->now_, self->motion_, ms);
    intro::signature(l, v.mode, ms, v.telemetry.link != LinkState::Replay);
    if (v.telemetry.link != LinkState::Replay)
      header(l, v);
    return;
  }

  switch (v.mode) {
  case Mode::Street:
    street(l, v, self->now_, display, ms);
    street_gauges(l, v.telemetry, self->now_, self->motion_, ms);
    break;
  case Mode::Track:
    track(l, v, self->now_, display, ms);
    track_gauges(l, v.telemetry, self->now_, self->motion_, ms);
    break;
  case Mode::Tuning:
    if (ms < 2070) {
      header(l, v);
      rect(l, 60, 288, 1160, 2, cyan);
    } else {
      tuning(l, v, self->history_, self->now_);
      if (ms < 2500) {
        const float fade = intro::ease(ms, 2070, 2500);
        intro::reveal(l, {0, 70, 1279, 799}, fade);
        const auto c = lv_color_hex(cyan);
        const uint32_t line_color = (uint32_t(c.red * (1 - fade)) << 16) |
                                    (uint32_t(c.green * (1 - fade)) << 8) |
                                    uint32_t(c.blue * (1 - fade));
        rect(l, 60, 288, 1160, 2, line_color);
      }
    }
    break;
  }
  if (ms < Startup::kDurationMs)
    intro::signature(l, v.mode, ms, v.telemetry.link != LinkState::Replay);
}
} // namespace cluster
