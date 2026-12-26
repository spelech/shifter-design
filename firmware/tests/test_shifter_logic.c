#include <assert.h>
#include <stdio.h>
#include "../shifter_logic.h"

static void test_glitch_rejected_and_asymmetric_release(void) {
    shifter_state_t st;
    shifter_state_init(&st);

    /* 2 ms noise glitch must not latch Shift Up */
    shifter_output_t out = shifter_state_step_1ms(&st, true, false, false, true);
    assert(out.button_mask == 0U);
    out = shifter_state_step_1ms(&st, true, false, false, true);
    assert(out.button_mask == 0U);
    out = shifter_state_step_1ms(&st, false, false, false, true);
    assert(out.button_mask == 0U);

    /* 3 ms sustained press asserts Shift Up + 80 ms LED flash */
    for (int i = 0; i < 3; i++) {
        out = shifter_state_step_1ms(&st, true, false, false, true);
    }
    assert(out.button_mask == 0x01U);
    assert(out.led_level == 255U);

    /* Releasing for 10 ms (< 25 ms release threshold) holds state immune to snap-back chatter */
    for (int i = 0; i < 10; i++) {
        out = shifter_state_step_1ms(&st, false, false, false, true);
        assert(out.button_mask == 0x01U);
    }
    /* Remaining 15 ms completes release */
    for (int i = 0; i < 15; i++) {
        out = shifter_state_step_1ms(&st, false, false, false, true);
    }
    assert(out.button_mask == 0x00U);
}

static void test_top_button_tap_vs_reverse_chord(void) {
    shifter_state_t st;
    shifter_state_init(&st);

    /* 1. Tap & release Top Button alone -> fires 60 ms Button 3 pulse on release */
    shifter_output_t out = {0};
    for (int i = 0; i < 20; i++) {
        out = shifter_state_step_1ms(&st, false, false, true, true);
        assert(out.button_mask == 0x00U); /* Held alone does not fire yet */
    }
    for (int i = 0; i < (int)SHIFTER_RELEASE_BUTTON_MS; i++) {
        out = shifter_state_step_1ms(&st, false, false, false, true);
    }
    assert(out.button_mask == 0x04U); /* Button 3 pulse active on release */
    for (int i = 0; i < (int)SHIFTER_TOP_TAP_PULSE_MS; i++) {
        out = shifter_state_step_1ms(&st, false, false, false, true);
    }
    assert(out.button_mask == 0x00U);

    /* 2. Hold Top Button + Push Downshift -> fires Button 4 (Reverse) and suppresses Button 2 & Button 3 */
    for (int i = 0; i < 10; i++) {
        out = shifter_state_step_1ms(&st, false, false, true, true);
    }
    for (int i = 0; i < 10; i++) {
        out = shifter_state_step_1ms(&st, false, true, true, true);
    }
    assert(out.button_mask == 0x08U); /* Button 4 (Reverse) ONLY — Downshift suppressed */
    for (int i = 0; i < (int)SHIFTER_RELEASE_PADDLE_MS + 5; i++) {
        out = shifter_state_step_1ms(&st, false, false, false, true);
        assert((out.button_mask & 0x06U) == 0U); /* Releasing after chord must NEVER fire Button 2 or Button 3 */
    }
    assert(out.button_mask == 0x00U);
}

static void test_bootsel_chord_requires_up_and_top_for_5s(void) {
    shifter_state_t st;
    shifter_state_init(&st);

    shifter_output_t out = {0};
    for (uint32_t ms = 0U; ms < 3500U; ms++) {
        out = shifter_state_step_1ms(&st, true, false, true, true);
        assert(!out.enter_bootsel);
        assert((out.button_mask & 0x01U) == 0x01U || ms < 2U);
    }
    /* Releasing top button long enough to clear release debounce resets hold counter */
    for (int i = 0; i < (int)SHIFTER_RELEASE_BUTTON_MS; i++) {
        out = shifter_state_step_1ms(&st, true, false, false, true);
        assert(!out.enter_bootsel);
        assert((out.button_mask & 0x04U) == 0U);
    }
    assert(st.bootsel_hold_ms == 0U);

    /* Holding Shift Up + Top Button for full 5000 ms (+ debounce settle) triggers BOOTSEL */
    for (uint32_t ms = 0U; ms < SHIFTER_BOOTSEL_HOLD_MS + 25U; ms++) {
        out = shifter_state_step_1ms(&st, true, false, true, true);
    }
    assert(out.enter_bootsel);
}

int main(void) {
    test_glitch_rejected_and_asymmetric_release();
    test_top_button_tap_vs_reverse_chord();
    test_bootsel_chord_requires_up_and_top_for_5s();
    printf("All shifter_logic C tests passed.\n");
    return 0;
}
