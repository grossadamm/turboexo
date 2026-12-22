#include "../ui/startup.hpp"
#include "cluster/dashboard.hpp"
#include "cluster/replay.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <lvgl.h>
#include <string>
#include <vector>

using namespace cluster;
namespace {
constexpr int width = 1280, height = 800, rows = 100;
constexpr size_t pixels = width * height;
constexpr size_t board_heap = (64U + 512U) * 1024U;
std::array<uint16_t, pixels> frame{};
std::array<uint16_t, width * rows> partial_buffer{};
std::array<uint16_t, pixels> full_buffer{};
size_t flushes = 0;
int max_rows = 0;
void flush(lv_display_t *display, const lv_area_t *area, uint8_t *data) {
  const auto *src = reinterpret_cast<const uint16_t *>(data);
  const int w = area->x2 - area->x1 + 1;
  const int h = area->y2 - area->y1 + 1;
  if (area->x1 < 0 || area->y1 < 0 || area->x2 >= width || area->y2 >= height) {
    std::fprintf(stderr, "flush outside display\n");
    std::exit(1);
  }
  const size_t stride =
      lv_draw_buf_width_to_stride(w, LV_COLOR_FORMAT_RGB565) / sizeof(*src);
  for (int y = 0; y < h; ++y)
    std::copy_n(src + y * stride, w,
                frame.data() + (area->y1 + y) * width + area->x1);
  ++flushes;
  max_rows = std::max(max_rows, h);
  lv_display_flush_ready(display);
}
void save(const std::filesystem::path &path) {
  FILE *f = std::fopen(path.string().c_str(), "wb");
  if (!f) {
    std::perror(path.string().c_str());
    std::exit(1);
  }
  std::fprintf(f, "P6\n%d %d\n255\n", width, height);
  for (auto p : frame) {
    unsigned char rgb[] = {
        static_cast<unsigned char>(((p >> 11) & 31) * 255 / 31),
        static_cast<unsigned char>(((p >> 5) & 63) * 255 / 63),
        static_cast<unsigned char>((p & 31) * 255 / 31)};
    if (std::fwrite(rgb, 1, 3, f) != 3) {
      std::perror("write PPM");
      std::exit(1);
    }
  }
  if (std::fclose(f)) {
    std::perror("close PPM");
    std::exit(1);
  }
}
enum class Scenario { Peak, Dense, Stale, Paused, Protection, Gaps };
struct Fixture {
  const char *name;
  Mode mode;
  Scenario scenario;
};
const Fixture fixtures[] = {
    {"street_peak", Mode::Street, Scenario::Peak},
    {"track_peak", Mode::Track, Scenario::Peak},
    {"tuning_peak", Mode::Tuning, Scenario::Peak},
    {"tuning_dense", Mode::Tuning, Scenario::Dense},
    {"street_stale", Mode::Street, Scenario::Stale},
    {"track_stale", Mode::Track, Scenario::Stale},
    {"tuning_stale", Mode::Tuning, Scenario::Stale},
    {"tuning_paused", Mode::Tuning, Scenario::Paused},
    {"street_protection", Mode::Street, Scenario::Protection},
    {"track_protection", Mode::Track, Scenario::Protection},
    {"tuning_protection", Mode::Tuning, Scenario::Protection},
    {"tuning_gaps", Mode::Tuning, Scenario::Gaps}};
void fixture(const Fixture &f, ViewState &v, History &h) {
  constexpr uint64_t now = 100000;
  v = ViewState{};
  v.mode = f.mode;
  v.telemetry = replay_sample(31705, now);
  h.clear();
  replay_history(31705, now, h);
  if (f.scenario == Scenario::Dense) {
    h.clear();
    for (size_t i = 0; i < kHistoryCapacity; ++i) {
      HistoryPoint p{now - 8000 + i * 8000 / (kHistoryCapacity - 1),
                     float(800 + (i * 97) % 6000), float(30 + (i * 13) % 160),
                     float((i * 11) % 101),
                     static_cast<uint8_t>(i % 37 == 0 ? 0 : 7)};
      h.append_recorded(p, now);
    }
    if (h.size() != kHistoryCapacity) {
      std::fprintf(stderr, "dense history truncated\n");
      std::exit(1);
    }
  } else if (f.scenario == Scenario::Stale) {
    v.telemetry = Snapshot{};
    v.telemetry.link = LinkState::Stale;
    h.clear();
  } else if (f.scenario == Scenario::Paused)
    v.replay_paused = true;
  else if (f.scenario == Scenario::Protection) {
    v.telemetry.link = LinkState::Live;
    v.telemetry.protection_flags = f.mode == Mode::Tuning ? 16 : 4;
    for (auto &r : v.telemetry.values)
      if (r.quality == Quality::Simulated)
        r.quality = Quality::Missing;
  } else if (f.scenario == Scenario::Gaps) {
    h.clear();
    // A vertical step at -6 s, then an RPM-only gap across the center.
    for (const auto &point : {HistoryPoint{now - 8000, 0, 90, 50, 7},
                              HistoryPoint{now - 6000, 0, 90, 50, 7},
                              HistoryPoint{now - 6000, 8000, 90, 50, 7},
                              HistoryPoint{now - 4000, 0, 90, 50, 6},
                              HistoryPoint{now - 2000, 8000, 90, 50, 7},
                              HistoryPoint{now, 8000, 90, 50, 7}})
      h.append_recorded(point, now);
  }
}
std::vector<std::vector<uint16_t>> render(bool partial, const char *out) {
  auto *display = lv_display_create(width, height);
  lv_display_set_color_format(display, LV_COLOR_FORMAT_RGB565);
  lv_display_set_buffers(
      display, partial ? partial_buffer.data() : full_buffer.data(), nullptr,
      partial ? sizeof(partial_buffer) : sizeof(full_buffer),
      partial ? LV_DISPLAY_RENDER_MODE_PARTIAL : LV_DISPLAY_RENDER_MODE_FULL);
  lv_display_set_flush_cb(display, flush);
  Dashboard dashboard;
  dashboard.create(lv_screen_active());
  std::vector<std::vector<uint16_t>> results;
  for (const auto &f : fixtures) {
    ViewState v;
    History h;
    fixture(f, v, h);
    ViewState reset;
    dashboard.update(reset, h, 100000);
    dashboard.update(v, h, 100000);
    std::fill(frame.begin(), frame.end(), 0xdead);
    flushes = 0;
    max_rows = 0;
    lv_obj_invalidate(lv_screen_active());
    lv_refr_now(display);
    if (!flushes || (partial && (flushes < 8 || max_rows > rows))) {
      std::fprintf(stderr, "%s: unexpected flush count %zu / height %d\n",
                   f.name, flushes, max_rows);
      std::exit(1);
    }
    if (frame[0] != 0 || frame[pixels - 1] != 0 ||
        std::count(frame.begin(), frame.end(), uint16_t{0}) < pixels * 3 / 4 ||
        std::count_if(frame.begin(), frame.end(), [](uint16_t p) {
          return (p & 0xe71c) == 0xe71c;
        }) < 100) {
      std::fprintf(stderr,
                   "%s: expected deep-black background and visible content\n",
                   f.name);
      std::exit(1);
    }
    if (f.scenario == Scenario::Gaps &&
        (!frame[330 * width + 492] || frame[295 * width + 735] ||
         !frame[440 * width + 735] ||
         (frame[440 * width + 340] & 0x07e0) >=
             (frame[440 * width + 1140] & 0x07e0))) {
      std::fprintf(stderr, "Trace lost a vertical step, gap or age gradient\n");
      std::exit(1);
    }
    if (f.scenario == Scenario::Protection) {
      // Only the protected number should turn red, excluding header and tach.
      const bool tuning = f.mode == Mode::Tuning;
      int red = 0, unrelated = 0;
      for (int y = tuning ? 710 : 620; y < (tuning ? 755 : 685); ++y)
        for (int x = 0; x < width; ++x) {
          auto pixel = frame[y * width + x];
          if ((pixel >> 11) > 26 && ((pixel >> 5) & 63) < 32) {
            const bool affected = tuning ? x >= 730 && x < 810 : x < 320;
            if (affected)
              ++red;
            else
              ++unrelated;
          }
        }
      if (!red || unrelated) {
        std::fprintf(stderr, "%s: protection color on wrong channel\n", f.name);
        std::exit(1);
      }
    }
    if (partial && out)
      save(std::filesystem::path(out) / (std::string(f.name) + ".ppm"));
    results.emplace_back(frame.begin(), frame.end());
  }
  // An update that would paint the same pixels is not rendered again. Any
  // change that reaches the screen is.
  {
    ViewState v, reset;
    History h;
    fixture(fixtures[0], v, h);
    const auto redrawn = [&](uint64_t now) {
      flushes = 0;
      dashboard.update(v, h, now);
      lv_refr_now(display);
      return flushes != 0;
    };
    dashboard.update(reset, h, 100000);
    bool correct = redrawn(100000) && !redrawn(100000) && !redrawn(100010);
    v.telemetry.get(Metric::CoolantF).value += 1;
    correct = correct && redrawn(100010) && !redrawn(100010);
    v.logging_fault = true;
    correct = correct && redrawn(100010) && !redrawn(100010);
    // Every reading ages out together.
    correct = correct && redrawn(100000 + kTelemetryStaleMs) &&
              !redrawn(100001 + kTelemetryStaleMs);
    // Traces scroll with the clock even when no reading changes.
    fixture(fixtures[2], v, h);
    dashboard.update(reset, h, 100000);
    correct = correct && redrawn(100000) && !redrawn(100000) && redrawn(100001);
    if (!correct) {
      std::fprintf(stderr, "unchanged frame redrawn, or a change not drawn\n");
      std::exit(1);
    }
  }
  // Exercise the actual invalidation path across the animated intro, not just
  // isolated full-screen redraws. The full-render run is the reference for
  // each successive partial frame, including the transition to normal UI.
  constexpr uint64_t start_wall = 1000000;
  constexpr uint32_t times[] = {0,
                                600,
                                1130,
                                1389,
                                1390,
                                1500,
                                1690,
                                1860,
                                1920,
                                2050,
                                2120,
                                2290,
                                2320,
                                2440,
                                Startup::kDurationMs - 1,
                                Startup::kDurationMs};
  for (auto mode : {Mode::Street, Mode::Track, Mode::Tuning}) {
    ViewState v;
    v.mode = mode;
    v.telemetry.set(Metric::SpeedMph, 123, Quality::Valid, 100000);
    History h;
    dashboard.begin_startup(start_wall, mode);
    std::fill(frame.begin(), frame.end(), 0xdead);
    lv_obj_invalidate(lv_screen_active());
    for (uint32_t elapsed : times) {
      flushes = 0;
      max_rows = 0;
      dashboard.update(v, h, 100000, false, start_wall + elapsed);
      lv_refr_now(display);
      if (!flushes || (partial && max_rows > rows)) {
        std::fprintf(
            stderr, "startup mode %d at %u: unexpected flush %zu / height %d\n",
            static_cast<int>(mode), elapsed, flushes, max_rows);
        std::exit(1);
      }
      results.emplace_back(frame.begin(), frame.end());
    }
    // A warning interrupts the intro and clearing it must not restart it.
    dashboard.begin_startup(start_wall, mode);
    dashboard.update(v, h, 100000, false, start_wall + 1500);
    lv_refr_now(display);
    v.logging_fault = true;
    dashboard.update(v, h, 100000, false, start_wall + 1501);
    lv_refr_now(display);
    results.emplace_back(frame.begin(), frame.end());
    v.logging_fault = false;
    dashboard.update(v, h, 100000, false, start_wall + 1502);
    lv_refr_now(display);
    results.emplace_back(frame.begin(), frame.end());
    const auto after_cancel = results.back();
    dashboard.begin_startup(start_wall, mode);
    dashboard.update(v, h, 100000, false, start_wall + Startup::kDurationMs);
    lv_refr_now(display);
    if (!std::equal(frame.begin(), frame.end(), after_cancel.begin())) {
      std::fprintf(stderr, "startup mode %d resumed after cancellation\n",
                   static_cast<int>(mode));
      std::exit(1);
    }
  }
  lv_display_delete(display);
  return results;
}
} // namespace
int main(int argc, char **argv) {
  if (argc > 2) {
    std::fprintf(stderr, "Usage: partial_render_tests [output-directory]\n");
    return 2;
  }
  if (argc == 2)
    std::filesystem::create_directories(argv[1]);
  lv_init();
  // The host pool is intentionally larger so allocation failures are
  // diagnosable; check the partial-render high-water mark before exercising
  // full rendering.
  auto partial = render(true, argc == 2 ? argv[1] : nullptr);
  lv_mem_monitor_t monitor{};
  lv_mem_monitor(&monitor);
  std::printf("Partial RGB565 LVGL heap peak: %zu bytes (board budget %zu "
              "bytes; excludes draw buffers)\n",
              monitor.max_used, board_heap);
  if (monitor.max_used > board_heap) {
    std::fprintf(stderr, "LVGL heap peak exceeds board budget\n");
    return 1;
  }
  auto full = render(false, nullptr);
  for (size_t i = 0; i < partial.size(); ++i) {
    size_t different = 0;
    for (size_t p = 0; p < pixels; ++p)
      different += partial[i][p] != full[i][p];
    if (different) {
      if (i < std::size(fixtures))
        std::fprintf(stderr, "%s: %zu partial/full pixels differ\n",
                     fixtures[i].name, different);
      else
        std::fprintf(stderr,
                     "startup frame %zu: %zu partial/full pixels differ\n",
                     i - std::size(fixtures), different);
      return 1;
    }
  }
  std::printf("%zu RGB565 fixtures match full rendering\n", partial.size());
  lv_deinit();
  return 0;
}
