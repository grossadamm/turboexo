#include "effects.hpp"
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
}
