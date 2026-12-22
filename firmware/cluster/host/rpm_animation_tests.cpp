#include "../ui/instrument_motion.hpp"
#include <cstdio>
#include <cstdlib>
#define CHECK(x)                                                               \
  do {                                                                         \
    if (!(x)) {                                                                \
      std::fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #x);                \
      std::exit(1);                                                            \
    }                                                                          \
  } while (0)
#include <cmath>
using namespace cluster;
static bool near(float a, float b) { return std::fabs(a - b) < 0.01f; }
static void instrument_motion() {
  ViewState v;
  auto &s = v.telemetry;
  s.link = LinkState::Replay;
  InstrumentMotion motion;
  auto sample = [&](uint64_t now, float rpm, float oil, float boost) {
    s.set(Metric::Rpm, rpm, Quality::Valid, now);
    s.set(Metric::OilPsi, oil, Quality::Valid, now);
    s.set(Metric::BoostPsi, boost, Quality::Valid, now);
  };
  sample(1000, 6000, 60, -5);
  motion.update(v, 1000);
  CHECK(motion.available && near(motion.rpm, 6000));
  sample(1010, 2000, 20, 3);
  motion.update(v, 1010);
  CHECK(near(motion.value(Metric::BoostPsi), 3));
  motion.update(v, 1050);
  CHECK(near(motion.rpm, 4000));
  CHECK(motion.trail > motion.rpm && motion.trail <= motion.rpm + 350);
  const float oil = motion.value(Metric::OilPsi), trail = motion.trail;
  CHECK(oil > 20 && oil < 60 && s.get(Metric::OilPsi).value == 20);
  v.replay_paused = true;
  motion.update(v, 1050);
  motion.update(v, 1100);
  CHECK(near(motion.trail, trail) && near(motion.rpm, 4000));
  CHECK(near(motion.value(Metric::OilPsi), oil));
  v.replay_paused = false;
  motion.update(v, 1140, true);
  CHECK(near(motion.rpm, 2000) && near(motion.trail, 2000));
  CHECK(near(motion.value(Metric::OilPsi), 20));
  s.link = LinkState::Live;
  sample(1150, 3500, 40, 8);
  motion.update(v, 1150);
  CHECK(near(motion.rpm, 3500) && near(motion.value(Metric::OilPsi), 40));
  s.protection_flags = 4;
  sample(1160, 3100, 5, 9);
  motion.update(v, 1160);
  CHECK(near(motion.value(Metric::OilPsi), 5));
  CHECK(motion.value(Metric::BoostPsi) > 8 &&
        motion.value(Metric::BoostPsi) < 9);
  s.protection_flags = 0;
  motion.update(v, 1160 + kTelemetryStaleMs - 1);
  CHECK(motion.available);
  motion.update(v, 1160 + kTelemetryStaleMs);
  CHECK(!motion.available && motion.trail == 0 && motion.rpm == 0);
  CHECK(motion.value(Metric::OilPsi) == 0);
  sample(2200, 1000, 35, -10);
  motion.update(v, 2200);
  CHECK(motion.available && near(motion.rpm, 1000));
  s.set(Metric::Rpm, 1000, Quality::Missing, 2210);
  motion.update(v, 2210);
  CHECK(!motion.available && motion.trail == 0 && motion.rpm == 0);
}
int main() {
  instrument_motion();
  RpmAnimation a;
  CHECK(near(a.step(true, 1000, 100, false, LinkState::Live), 1000));
  CHECK(near(a.step(true, 5000, 200, false, LinkState::Live), 1000));
  CHECK(near(a.step(true, 5000, 240, false, LinkState::Live), 3000));
  CHECK(near(a.step(true, 5000, 400, false, LinkState::Live), 5000));
  CHECK(near(a.step(true, 1000, 401, false, LinkState::Live), 5000));
  CHECK(near(a.step(true, 1000, 441, false, LinkState::Live), 3000));
  CHECK(near(a.step(true, 1000, 441, true, LinkState::Replay),
             1000)); // source reset
  CHECK(near(a.step(true, 5000, 450, false, LinkState::Replay), 1000));
  CHECK(near(a.step(true, 5000, 470, true, LinkState::Replay), 1000));
  CHECK(near(a.step(true, 5000, 5000, true, LinkState::Replay), 1000));
  CHECK(near(a.step(true, 5000, 6000, false, LinkState::Replay), 1000));
  CHECK(near(a.step(true, 5000, 6040, false, LinkState::Replay), 3000));
  CHECK(near(a.step(false, 5000, 6050, false, LinkState::Stale), 0));
  CHECK(near(a.step(true, 2000, 6060, false, LinkState::Live), 2000));
  CHECK(
      near(a.step(true, 4000, 1, false, LinkState::Live), 4000)); // clock reset
  RpmAnimation retarget;
  CHECK(near(retarget.step(true, 1000, 0, false, LinkState::Live), 1000));
  CHECK(near(retarget.step(true, 5000, 1, false, LinkState::Live), 1000));
  CHECK(near(retarget.step(true, 2000, 41, false, LinkState::Live), 3000));
  CHECK(near(retarget.step(true, 2000, 81, false, LinkState::Live), 2500));
  CHECK(near(retarget.step(true, 2000, 200, false, LinkState::Live), 2000));
  return 0;
}
