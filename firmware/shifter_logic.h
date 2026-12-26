#ifndef SHIFTER_LOGIC_H
#define SHIFTER_LOGIC_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** GPIO assignments on Raspberry Pi Pico (v8.9: top-edge Pins 21-40, USB exiting -X -> Skadis side when mounted on upshift side). */
#define SHIFTER_PIN_UP 21U      /* Pin 27: GP21 - Pole 3 switch (Upshift when electronics mounted on upshift/seat side) */
#define SHIFTER_PIN_DOWN 28U    /* Pin 34: GP28 - Pole 5 switch (Downshift when electronics mounted on upshift/seat side) */
#define SHIFTER_PIN_TOP_BTN 18U /* Pin 24: GP18 - Top handle momentary button (Neutral / Utility) */
#define SHIFTER_PIN_LED_PWM 16U /* Pin 21: GP16 - Optional top button LED anode / MOSFET gate (Pin 40 VBUS 5V also on top!) */

/** Debounce & timing parameters (1 ms tick resolution). */
#define SHIFTER_PRESS_DEBOUNCE_MS 3U
#define SHIFTER_RELEASE_PADDLE_MS 25U
#define SHIFTER_RELEASE_BUTTON_MS 18U
#define SHIFTER_LED_FLASH_MS 80U
#define SHIFTER_TOP_TAP_PULSE_MS 60U
#define SHIFTER_BOOTSEL_WARN_MS 2500U
#define SHIFTER_BOOTSEL_HOLD_MS 5000U

typedef struct {
    bool stable_state;
    uint16_t counter_ms;
    uint16_t press_threshold_ms;
    uint16_t release_threshold_ms;
} shifter_debounce_t;

typedef struct {
    shifter_debounce_t up;
    shifter_debounce_t down;
    shifter_debounce_t top_btn;
    uint32_t bootsel_hold_ms;
    uint16_t led_flash_remaining_ms;
    uint16_t top_tap_pulse_ms;
    bool top_prev_active;
    bool top_used_as_modifier;
    bool down_used_in_reverse;
    bool trigger_bootsel;
} shifter_state_t;

typedef struct {
    uint8_t button_mask; /* Bit 0: Shift Up, Bit 1: Shift Down, Bit 2: Top Tap (Neutral), Bit 3: Reverse (Top+Down) */
    uint8_t led_level;   /* 0..255 PWM duty hint */
    bool enter_bootsel;  /* True once 5s chord completes */
} shifter_output_t;

/** Initialize debouncer thresholds and clear state. */
void shifter_state_init(shifter_state_t *state);

/**
 * Advance firmware logic by 1 ms.
 * Raw booleans are true when the physical switch pulls its GPIO LOW.
 */
shifter_output_t shifter_state_step_1ms(
    shifter_state_t *state,
    bool raw_up_pressed,
    bool raw_down_pressed,
    bool raw_top_pressed,
    bool usb_mounted
);

#ifdef __cplusplus
}
#endif

#endif /* SHIFTER_LOGIC_H */
