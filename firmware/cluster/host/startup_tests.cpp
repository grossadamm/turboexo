#include "../ui/startup.hpp"

#include <cassert>
#include <cstdint>
#include <limits>

using namespace cluster;

int main() {
  Startup startup;
  ViewState view;
  assert(startup.step(view, 0) == Startup::kDurationMs);
  startup.begin(100, view.mode);
  assert(startup.step(view, 100) == 0);
  assert(startup.step(view, 100 + Startup::kDurationMs - 1) ==
         Startup::kDurationMs - 1);
  assert(startup.step(view, 100 + Startup::kDurationMs) ==
         Startup::kDurationMs);
  assert(startup.step(view, 101) == Startup::kDurationMs);

  for (auto link :
       {LinkState::Replay, LinkState::AwaitEcuReset, LinkState::Connecting}) {
    view = {};
    view.telemetry.link = link;
    startup.begin(100, view.mode);
    assert(startup.step(view, 101) == 1);
  }
  for (auto link : {LinkState::Live, LinkState::Stale, LinkState::Unsupported,
                    LinkState::TransportFault}) {
    view = {};
    startup.begin(100, view.mode);
    view.telemetry.link = link;
    assert(startup.step(view, 101) == Startup::kDurationMs);
    view.telemetry.link = LinkState::Connecting;
    assert(startup.step(view, 102) == Startup::kDurationMs);
  }
  // Every warning cancels permanently, even after the warning clears.
  for (int fault = 0; fault < 5; ++fault) {
    view = {};
    startup.begin(100, view.mode);
    switch (fault) {
    case 0:
      view.telemetry.protection_flags = 1;
      break;
    case 1:
      view.peripheral_faults = ButtonsFault;
      break;
    case 2:
      view.logging_fault = true;
      break;
    case 3:
      view.log_dropped = 1;
      break;
    case 4:
      view.mode = Mode::Track;
      break;
    }
    assert(startup.step(view, 101) == Startup::kDurationMs);
    view = {};
    assert(startup.step(view, 102) == Startup::kDurationMs);
  }
  view = {};
  view.telemetry.link = LinkState::Replay;
  startup.begin(100, view.mode);
  view.replay_paused = true;
  assert(startup.step(view, 101) == Startup::kDurationMs);
  view.replay_paused = false;
  assert(startup.step(view, 102) == Startup::kDurationMs);

  view = {};
  startup.begin(100, view.mode);
  assert(startup.step(view, 99) == Startup::kDurationMs);
  assert(startup.step(view, 100) == Startup::kDurationMs);
  startup.begin(std::numeric_limits<uint64_t>::max() - 1, view.mode);
  assert(startup.step(view, std::numeric_limits<uint64_t>::max()) == 1);
}
