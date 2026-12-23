#include <stdbool.h>
#include <stdint.h>
#include "bsp/board_api.h"
#include "hardware/gpio.h"
#include "hardware/pwm.h"
#include "pico/bootrom.h"
#include "pico/stdlib.h"
#include "tusb.h"

#include "shifter_logic.h"

static void init_input_pin(uint gpio) {
    gpio_init(gpio);
    gpio_set_dir(gpio, GPIO_IN);
    gpio_pull_up(gpio);
}

static void init_pwm_pin(uint gpio) {
    gpio_set_function(gpio, GPIO_FUNC_PWM);
    gpio_set_drive_strength(gpio, GPIO_DRIVE_STRENGTH_8MA);
    uint slice = pwm_gpio_to_slice_num(gpio);
    pwm_config cfg = pwm_get_default_config();
    pwm_config_set_wrap(&cfg, 255U);
    pwm_init(slice, &cfg, true);
}

static void set_led_brightness(uint gpio, uint8_t level) {
    pwm_set_gpio_level(gpio, level);
}

int main(void) {
    board_init();
    tusb_init();

    init_input_pin(SHIFTER_PIN_UP);
    init_input_pin(SHIFTER_PIN_DOWN);
    init_input_pin(SHIFTER_PIN_TOP_BTN);

    init_pwm_pin(SHIFTER_PIN_LED_PWM);
#ifdef PICO_DEFAULT_LED_PIN
    init_pwm_pin(PICO_DEFAULT_LED_PIN);
#endif

    shifter_state_t state;
    shifter_state_init(&state);

    uint32_t next_tick_ms = board_millis();
    uint8_t last_sent_mask = 0xFFU;
    uint16_t heartbeat_ms = 0U;

    while (1) {
        tud_task();

        uint32_t now_ms = board_millis();
        if ((int32_t)(now_ms - next_tick_ms) >= 0) {
            next_tick_ms += 1U;

            bool up_low = !gpio_get(SHIFTER_PIN_UP);
            bool down_low = !gpio_get(SHIFTER_PIN_DOWN);
            bool top_low = !gpio_get(SHIFTER_PIN_TOP_BTN);

            shifter_output_t out = shifter_state_step_1ms(
                &state, up_low, down_low, top_low, tud_mounted()
            );

            set_led_brightness(SHIFTER_PIN_LED_PWM, out.led_level);
#ifdef PICO_DEFAULT_LED_PIN
            set_led_brightness(PICO_DEFAULT_LED_PIN, out.led_level);
#endif

            if (out.enter_bootsel) {
                reset_usb_boot(0U, 0U);
            }

            heartbeat_ms++;
            bool force_keepalive = (heartbeat_ms >= 200U);
            if (tud_hid_ready() && (out.button_mask != last_sent_mask || force_keepalive)) {
                uint8_t report = out.button_mask;
                if (tud_hid_report(0U, &report, sizeof(report))) {
                    last_sent_mask = out.button_mask;
                    heartbeat_ms = 0U;
                }
            }
        }
    }
    return 0;
}

uint16_t tud_hid_get_report_cb(
    uint8_t instance, uint8_t report_id, hid_report_type_t report_type,
    uint8_t *buffer, uint16_t reqlen
) {
    (void)instance;
    (void)report_id;
    (void)report_type;
    (void)buffer;
    (void)reqlen;
    return 0U;
}

void tud_hid_set_report_cb(
    uint8_t instance, uint8_t report_id, hid_report_type_t report_type,
    uint8_t const *buffer, uint16_t bufsize
) {
    (void)instance;
    (void)report_id;
    (void)report_type;
    (void)buffer;
    (void)bufsize;
}
