#include "effects.hpp"
#include "track.hpp"
#include "tuning.hpp"
#include <cstdio>

using namespace arctic;

int main() {
  static Frame frame;
  Effects effects;
  const float fill[] = {.48f, .49f, .62f, .35f};
  auto pixel = [](int x, int y) { return frame[y * W + x]; };
  auto brightness = [&](int x, int y) {
    RGB c(pixel(x, y));
    return c.r + c.g + c.b;
  };

  // Sample normal to the strip at the crest, then move its tip to the crest.
  effects.draw(frame, 6890, 6890, fill, 0);
  if (!(brightness(640, 80) > brightness(640, 75) && brightness(640, 75) > 0 &&
        pixel(640, 68) == 0 && pixel(640, 111) == 0 && pixel(640, 300) == 0)) {
    std::fprintf(stderr, "Arc halo must fade into black around the dial\n");
    return 1;
  }
  for (int x : {100, 420, 720, 1120}) {
    if (!(brightness(x, 699) > brightness(x, 695) && brightness(x, 695) > 0 &&
          pixel(x, 691) == 0 && pixel(x, 726) == 0)) {
      std::fprintf(stderr, "Unexpected gauge glow at x=%d\n", x);
      return 1;
    }
  }
  effects.draw(frame, 4000, 5500, fill, 0);
  if (pixel(640, 90) != white.pack() || !pixel(640, 69) || pixel(640, 64) ||
      pixel(640, 115)) {
    std::fprintf(stderr, "White tip or its halo has changed\n");
    return 1;
  }
  effects.draw(frame, 900, 900, fill, 0);
  if (pixel(640, 80) || pixel(640, 100)) {
    std::fprintf(stderr, "Inactive tach retains a halo\n");
    return 1;
  }

  frame.fill(0);
  draw_ribbon(frame, 4000, 4200);
  Effects::bars(frame, fill, 0, true);
  if (pixel(640, 140) != white.pack() || !pixel(640, 115) || pixel(640, 104) ||
      pixel(640, 200) || pixel(140, 230) || !pixel(73, 708) || pixel(60, 708) ||
      pixel(1090, 708) != white.pack()) {
    std::fprintf(stderr, "Track ribbon, halo or gauge alignment changed\n");
    return 1;
  }

  // Horizontal spans, two RPM samples at one time, and a break in RPM only.
  cluster::History history;
  constexpr uint64_t now = 10000;
  history.append_recorded({2000, 0, 90, 100, 7}, now);
  history.append_recorded({4000, 0, 90, 100, 7}, now);
  history.append_recorded({4000, 8000, 90, 100, 7}, now);
  history.append_recorded({6000, 0, 90, 100, 6}, now);
  history.append_recorded({8000, 8000, 90, 100, 7}, now);
  history.append_recorded({now, 8000, 90, 100, 7}, now);
  frame.fill(0);
  draw_traces(frame, history, now, 1);
  if (!pixel(492, 330) || pixel(735, 295) || !pixel(735, 440) ||
      pixel(735, 448) || !pixel(735, 515) || !pixel(1220, 295) ||
      brightness(300, 515) >= brightness(1100, 515)) {
    std::fprintf(stderr, "Trace timing, scale, glow or gradient changed\n");
    return 1;
  }
  frame.fill(0);
  draw_traces(frame, history, now, .5f);
  if (!pixel(500, 440) || pixel(800, 440) || pixel(1220, 515)) {
    std::fprintf(stderr, "Display test must reveal only part of the window\n");
    return 1;
  }
}
