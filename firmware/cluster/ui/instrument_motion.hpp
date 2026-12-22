#pragma once
#include "rpm_animation.hpp"

namespace cluster {
inline bool fresh(const Reading &r, uint64_t now) {
  return r.present() && std::isfinite(r.value) && now >= r.observed_ms &&
         now - r.observed_ms < kTelemetryStaleMs;
}

// Speeduino engineProtectStatus bits, projectCfg/mainController.ini.
inline bool protected_channel(Metric m, uint8_t flags) {
  switch (m) {
  case Metric::Rpm:
    return flags & 1;
  case Metric::MapKpa:
  case Metric::BoostPsi:
    return flags & 2;
  case Metric::OilPsi:
    return flags & 4;
  case Metric::AfrRaw:
    return flags & 8;
  case Metric::CoolantF:
    return flags & 16;
  default:
    return false;
  }
}

// The gauge-strip channels. Only these have an eased bar.
constexpr Metric kBarMetrics[] = {Metric::OilPsi, Metric::CoolantF,
                                  Metric::FuelPercent, Metric::OilTempF,
                                  Metric::BoostPsi};

// Only geometry is animated. Labels and protection always use the new snapshot.
// One presentation-time update supplies every partial tile of a frame.
class InstrumentMotion {
public:
  void update(const ViewState &v, uint64_t now, bool wrapped = false) {
    const Snapshot &s = v.telemetry;
    const bool pause = s.link == LinkState::Replay && v.replay_paused;
    const bool reset = wrapped || now < last_ || source_ != s.link ||
                       now - last_ >= kTelemetryStaleMs;
    const float dt = pause || paused_ || reset ? 0.f : float(now - last_);
    if (reset)
      rpm_animation_ = {};
    const auto &reading = s.get(Metric::Rpm);
    available = fresh(reading, now) &&
                (s.link == LinkState::Live || s.link == LinkState::Replay);
    rpm = rpm_animation_.step(available, reading.value, now, pause, s.link);
    if (!available || reset || !had_rpm_)
      trail = rpm;
    else
      trail =
          std::max(rpm, std::min(rpm + 350.f,
                                 rpm + (trail - rpm) * std::exp(-dt / 160.f) -
                                     .24f * dt));
    had_rpm_ = available;

    const float smooth = 1.f - std::exp(-dt / 53.f);
    for (auto m : kBarMetrics) {
      const auto &r = s.get(m);
      auto &bar = bars_[metric_index(m)];
      if (!fresh(r, now)) {
        bar = {};
        continue;
      }
      const bool boost = m == Metric::BoostPsi;
      if (!bar.ready || reset || protected_channel(m, s.protection_flags) ||
          (boost && bar.value * r.value <= 0.f))
        bar.value = r.value;
      else
        bar.value += (r.value - bar.value) *
                     (boost ? 1.f - std::exp(-dt / 25.f) : smooth);
      bar.ready = true;
    }
    last_ = now;
    paused_ = pause;
    source_ = s.link;
  }
  float value(Metric metric) const { return bars_[metric_index(metric)].value; }
  bool available = false;
  float rpm = 0, trail = 0;

private:
  struct Bar {
    float value = 0;
    bool ready = false;
  };
  std::array<Bar, kMetricCount> bars_{};
  RpmAnimation rpm_animation_;
  uint64_t last_ = 0;
  LinkState source_ = LinkState::AwaitEcuReset;
  bool paused_ = false, had_rpm_ = false;
};
} // namespace cluster
