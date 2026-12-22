#include "platform.hpp"

#include <algorithm>

#include "cluster/dashboard.hpp"
#include "cluster/observations.hpp"
#include "esp_log.h"
#include "esp_lvgl_port.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#ifndef CONFIG_CLUSTER_LIVE
#include "cluster/replay.hpp"
#endif

namespace cluster::platform {
namespace {

constexpr char kTag[] = "cluster";
constexpr uint64_t kFramePeriodMs = 33;
constexpr uint64_t kLoopPeriodMs = 10;

void report_failure(const char* operation, esp_err_t err)
{
    if (err != ESP_OK) {
        ESP_LOGE(kTag, "%s failed: %s", operation, esp_err_to_name(err));
    }
}

bool check_peripheral(ViewState& view, PeripheralFault fault, const char* operation, esp_err_t err)
{
    if (err != ESP_OK) {
        view.peripheral_faults |= fault;
        report_failure(operation, err);
        return false;
    }
    return true;
}

#ifdef CONFIG_CLUSTER_LIVE
void age_reading(Reading& reading, uint64_t now)
{
    if (reading.present() && (now < reading.observed_ms || now - reading.observed_ms >= kTelemetryStaleMs)) {
        reading.quality = Quality::Missing;
    }
}
#endif

class App {
public:
    void run();

private:
    bool update_source(uint64_t now, bool frame_due);
    void update_controls(uint64_t now);
    void render(uint64_t now, bool frame_due);

    ViewState view_{};
    History history_{};
    Controls controls_{};
    Preferences preferences_{};
    Dashboard dashboard_{};
    bool buttons_available_ = false;
    uint64_t next_frame_ms_ = 0;
    uint64_t first_frame_deadline_ms_ = 0;
    uint8_t applied_brightness_ = 0;

#ifdef CONFIG_CLUSTER_LIVE
    bool uart_available_ = false;
#else
    // Observation ages and trace positions share a clock that stops on pause.
    ReplayTimeline replay_clock_{};
    bool replay_wrapped_ = false;
    uint32_t replay_sample_offset_ms_ = 0;
#endif
#ifdef CONFIG_CLUSTER_ADS1115
    LocalSensors local_{};
#endif
};

bool App::update_source(uint64_t now, [[maybe_unused]] bool frame_due)
{
    const Snapshot previous = view_.telemetry;
#ifdef CONFIG_CLUSTER_LIVE
    take_uart_snapshot(view_.telemetry);
    // Queue producer timestamps can be newer than the loop's initial clock read.
    now = now_ms();
    if (view_.telemetry.link == LinkState::Live) {
        for (auto& reading : view_.telemetry.values) {
            age_reading(reading, now);
        }
        if (now - view_.telemetry.received_ms >= kTelemetryStaleMs) {
            const uint32_t rejected_frames = view_.telemetry.rejected_frames;
            view_.telemetry = {};
            view_.telemetry.link = LinkState::Stale;
            view_.telemetry.rejected_frames = rejected_frames;
        }
    }
#else
    const auto advance = replay_clock_.advance(now, view_.replay_paused);
    replay_wrapped_ |= advance.wrapped;
    // Sample on the pass that renders, so each frame presents its own offset.
    if (!view_.replay_paused && (advance.wrapped || advance.reached_end || frame_due)) {
        replay_sample_offset_ms_ = replay_clock_.offset_ms();
        view_.telemetry = replay_sample(replay_sample_offset_ms_, replay_clock_.now_ms());
        replay_history(replay_sample_offset_ms_, replay_clock_.now_ms(), history_);
    }

#endif

#ifdef CONFIG_CLUSTER_ADS1115
    if (take_adc_sample(local_)) {
        view_.peripheral_faults &= ~AdcFault;
        if (local_.fault) {
            view_.peripheral_faults |= AdcFault;
        }
    }
    now = now_ms();
    age_reading(local_.fuel, now);
    age_reading(local_.oil_temp, now);
    view_.telemetry.get(Metric::FuelPercent) = local_.fuel;
    view_.telemetry.get(Metric::OilTempF) = local_.oil_temp;
#endif

#ifdef CONFIG_CLUSTER_LIVE
    history_.append(view_.telemetry, now);
#endif
    return has_new_observation(previous, view_.telemetry);
}

void App::update_controls(uint64_t now)
{
    if (!buttons_available_) {
        return;
    }
    const auto result = controls_.update(read_buttons(), view_, now);
    if (result.preferences_changed) {
        preferences_.changed(now);
    }
#ifdef CONFIG_CLUSTER_LIVE
    if (uart_available_ && result.confirm_ecu_reset) {
        confirm_ecu_reset();
    }
#endif
}

void App::render(uint64_t now, bool frame_due)
{
    // A frame stays due while the LVGL task holds the lock mid-render, so the
    // next pass retries it instead of waiting another whole period.
    if (frame_due && lvgl_port_lock(5)) {
        // Keep the cadence unless an entire period has already been missed.
        next_frame_ms_ += kFramePeriodMs;
        if (next_frame_ms_ <= now) {
            next_frame_ms_ = now + kFramePeriodMs;
        }
#ifdef CONFIG_CLUSTER_LIVE
        dashboard_.update(view_, history_, now, false, now);
#else
        dashboard_.update(view_, history_, replay_clock_.now_ms(), replay_wrapped_, now);
        replay_wrapped_ = false;
        if (replay_sample_offset_ms_ == kReplayDurationMs &&
            replay_clock_.offset_ms() == kReplayDurationMs) {
            // This one frame per loop must actually refresh before the source
            // may wrap; ordinary frames stay on the LVGL task's async cadence.
            lv_refr_now(lv_display_get_default());
            replay_clock_.presented();
        }
#endif
        lvgl_port_unlock();
    }
    if (first_frame_deadline_ms_ && now >= first_frame_deadline_ms_) {
        if (!display_ready()) {
            ESP_LOGE(kTag, "LCD did not complete its first render");
        }
        first_frame_deadline_ms_ = 0;
    }
    if (display_ready() && applied_brightness_ != view_.brightness_percent) {
        const auto err = backlight(view_.brightness_percent);
        report_failure("Backlight adjustment", err);
        applied_brightness_ = view_.brightness_percent;
    }
}

void App::run()
{
    const esp_err_t display_err = start_display();
    if (display_err != ESP_OK) {
        report_failure("Display start", display_err);
        return;
    }

    buttons_available_ = check_peripheral(view_, ButtonsFault, "Buttons", configure_buttons());
    check_peripheral(view_, PreferencesFault, "Preferences load", preferences_.load(view_));
    const uint64_t started = now_ms();
    first_frame_deadline_ms_ = started + 1000;
#ifndef CONFIG_CLUSTER_LIVE
    replay_clock_.reset(started);
    update_source(started, true);
#endif

    if (!lvgl_port_lock(250)) {
        ESP_LOGE(kTag, "Cannot create dashboard. LVGL lock timed out");
        return;
    }
    dashboard_.create(lv_screen_active());
    dashboard_.begin_startup(started, view_.mode);
    dashboard_.update(view_, history_, started, false, started);
    await_first_frame();
    lvgl_port_unlock();

#ifdef CONFIG_CLUSTER_LIVE
    uart_available_ = check_peripheral(view_, UartFault, "Telemetry UART", start_uart());
    if (!uart_available_) {
        // Nothing can be sent, so the screen must not ask for an ECU reset.
        view_.telemetry.link = LinkState::Stale;
    }
#endif
#ifdef CONFIG_CLUSTER_ADS1115
    check_peripheral(view_, AdcFault, "ADS1115", start_adc());
#endif
#ifdef CONFIG_CLUSTER_SD_LOGGING
    bool logger_started = false;
#endif

    while (true) {
        const uint64_t pass_started = now_ms();
        const bool frame_due = pass_started >= next_frame_ms_;
        const bool new_sample = update_source(pass_started, frame_due);
        const uint64_t now = now_ms();
        update_controls(now);
        const auto save_result = preferences_.save_if_settled(view_, now);
        if (save_result.committed) {
            view_.peripheral_faults &= ~PreferencesFault;
        }
        check_peripheral(view_, PreferencesFault, "Preferences save", save_result.error);
#ifdef CONFIG_CLUSTER_SD_LOGGING
        const LogState state = log_state();
        view_.logging_active = state == LogState::Active;
        view_.logging_fault = state == LogState::Fault;
        if (new_sample && view_.logging_active && !enqueue_log(view_.telemetry) &&
            view_.log_dropped != UINT32_MAX) {
            ++view_.log_dropped;
        }
#else
        (void)new_sample;
#endif
        render(now, frame_due);
#ifdef CONFIG_CLUSTER_SD_LOGGING
        // Mount the card only after the first dashboard frame.
        if (!logger_started && display_ready()) {
            logger_started = true;
            report_failure("SD logging worker", start_logger());
        }
#endif
        // Wake for the next frame on time instead of rounding it up to the
        // control-polling period.
        const uint64_t finished = now_ms();
        const uint64_t wait_ms = next_frame_ms_ > finished ?
                                 std::min(next_frame_ms_ - finished, kLoopPeriodMs) : 1;
        vTaskDelay(std::max<TickType_t>(1, pdMS_TO_TICKS(wait_ms)));
    }
}

} // namespace
} // namespace cluster::platform

extern "C" void app_main()
{
    static cluster::platform::App app;
    app.run();
}
