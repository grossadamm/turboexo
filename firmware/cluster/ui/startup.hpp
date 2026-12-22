#pragma once

#include "cluster/types.hpp"

#include <cstdint>

namespace cluster {

// A one-shot presentation gate. Any higher-priority state ends this run.
class Startup {
public:
  static constexpr uint32_t kDurationMs = 2550;

  void begin(uint64_t wall_ms, Mode mode) {
    started_ms_ = wall_ms;
    mode_ = mode;
    active_ = true;
  }

  uint32_t step(const ViewState &v, uint64_t wall_ms) {
    if (!active_)
      return kDurationMs;
    const auto link = v.telemetry.link;
    const bool allowed_link = link == LinkState::Replay ||
                              link == LinkState::AwaitEcuReset ||
                              link == LinkState::Connecting;
    if (!allowed_link || v.telemetry.protection_flags || v.peripheral_faults ||
        v.logging_fault || v.log_dropped || v.mode != mode_ ||
        (link == LinkState::Replay && v.replay_paused) ||
        wall_ms < started_ms_) {
      active_ = false;
      return kDurationMs;
    }
    const uint64_t elapsed = wall_ms - started_ms_;
    if (elapsed >= kDurationMs) {
      active_ = false;
      return kDurationMs;
    }
    return static_cast<uint32_t>(elapsed);
  }

private:
  uint64_t started_ms_ = 0;
  Mode mode_ = Mode::Street;
  bool active_ = false;
};

} // namespace cluster
