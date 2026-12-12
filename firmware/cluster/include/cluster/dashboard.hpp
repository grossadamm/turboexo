#pragma once
#include "../../ui/instrument_motion.hpp"
#include "cluster/types.hpp"
#include <lvgl.h>
namespace cluster {
class Dashboard {
public:
  void create(lv_obj_t *parent);
  void update(const ViewState &, const History &, uint64_t now_ms,
              bool wrapped = false);

private:
  static void draw_event(lv_event_t *event);
  lv_obj_t *root_ = nullptr;
  ViewState view_{};
  History history_{};
  uint64_t now_ = 0;
  InstrumentMotion motion_{};
};
} // namespace cluster
