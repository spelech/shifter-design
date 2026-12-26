#include "shifter_logic.h"

static bool debounce_step(shifter_debounce_t *db, bool raw_pressed, bool *edge_pressed) {
    *edge_pressed = false;

    if (raw_pressed == db->stable_state) {
        db->counter_ms = 0U;
        return db->stable_state;
    }

    uint16_t target = raw_pressed ? db->press_threshold_ms : db->release_threshold_ms;
    if (db->counter_ms < target) {
        db->counter_ms++;
    }
    if (db->counter_ms >= target) {
        db->stable_state = raw_pressed;
        db->counter_ms = 0U;
        if (raw_pressed) {
            *edge_pressed = true;
        }
    }
    return db->stable_state;
}

void shifter_state_init(shifter_state_t *state) {
    state->up = (shifter_debounce_t){false, 0U, SHIFTER_PRESS_DEBOUNCE_MS, SHIFTER_RELEASE_PADDLE_MS};
    state->down = (shifter_debounce_t){false, 0U, SHIFTER_PRESS_DEBOUNCE_MS, SHIFTER_RELEASE_PADDLE_MS};
    state->top_btn = (shifter_debounce_t){false, 0U, SHIFTER_PRESS_DEBOUNCE_MS, SHIFTER_RELEASE_BUTTON_MS};
    state->bootsel_hold_ms = 0U;
    state->led_flash_remaining_ms = 0U;
    state->top_tap_pulse_ms = 0U;
    state->top_prev_active = false;
    state->top_used_as_modifier = false;
    state->down_used_in_reverse = false;
    state->trigger_bootsel = false;
}

shifter_output_t shifter_state_step_1ms(
    shifter_state_t *state,
    bool raw_up_pressed,
    bool raw_down_pressed,
    bool raw_top_pressed,
    bool usb_mounted
) {
    bool up_edge = false;
    bool down_edge = false;
    bool top_edge = false;

    bool up_active = debounce_step(&state->up, raw_up_pressed, &up_edge);
    bool down_active = debounce_step(&state->down, raw_down_pressed, &down_edge);
    bool top_active = debounce_step(&state->top_btn, raw_top_pressed, &top_edge);

    if (up_edge || down_edge || top_edge) {
        state->led_flash_remaining_ms = SHIFTER_LED_FLASH_MS;
    } else if (state->led_flash_remaining_ms > 0U) {
        state->led_flash_remaining_ms--;
    }

    /* Track modifier chords while Top Button is held (Reverse = Top + Down, BOOTSEL = Top + Up 5s). */
    if (top_active) {
        if (down_active || up_active) {
            state->top_used_as_modifier = true;
        }
    } else {
        /* Tap-on-release: if Top Button was released without any shift chord, emit a 60 ms Button 3 pulse. */
        if (state->top_prev_active && !state->top_used_as_modifier) {
            state->top_tap_pulse_ms = SHIFTER_TOP_TAP_PULSE_MS;
        }
        state->top_used_as_modifier = false;
    }
    state->top_prev_active = top_active;

    /* Chord to enter RP2040 USB BOOTSEL without opening the housing:
     * hold Shift Up (pull back) + Top Utility Button continuously for 5.0 s.
     */
    if (up_active && top_active && !down_active) {
        if (state->bootsel_hold_ms < SHIFTER_BOOTSEL_HOLD_MS) {
            state->bootsel_hold_ms++;
        }
        if (state->bootsel_hold_ms >= SHIFTER_BOOTSEL_HOLD_MS) {
            state->trigger_bootsel = true;
        }
    } else {
        state->bootsel_hold_ms = 0U;
    }

    bool reverse_active = top_active && down_active;
    if (reverse_active) {
        state->down_used_in_reverse = true;
    } else if (!down_active) {
        state->down_used_in_reverse = false;
    }

    uint8_t mask = 0U;
    if (up_active) {
        mask |= (1U << 0U); /* Button 1: Shift Up */
    }
    if (down_active && !top_active && !state->down_used_in_reverse) {
        mask |= (1U << 1U); /* Button 2: Shift Down (suppressed during & after Top+Down Reverse chord) */
    }
    if (state->top_tap_pulse_ms > 0U) {
        mask |= (1U << 2U); /* Button 3: Top Button Tap (Neutral / Utility) */
        state->top_tap_pulse_ms--;
    }
    if (reverse_active) {
        mask |= (1U << 3U); /* Button 4: Reverse (Hold Top Button + Downshift) */
    }

    uint8_t led = usb_mounted ? 52U : 12U; /* ~20% idle glow when USB enumerated */
    if (state->bootsel_hold_ms >= SHIFTER_BOOTSEL_WARN_MS) {
        led = ((state->bootsel_hold_ms / 80U) % 2U == 0U) ? 255U : 0U;
    } else if (state->led_flash_remaining_ms > 0U) {
        led = 255U;
    }

    shifter_output_t out = {
        .button_mask = mask,
        .led_level = led,
        .enter_bootsel = state->trigger_bootsel,
    };
    return out;
}
