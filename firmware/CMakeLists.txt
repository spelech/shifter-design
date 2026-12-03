cmake_minimum_required(VERSION 3.13)

include(pico_sdk_import.cmake)

project(shifter_pico C CXX ASM)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

pico_sdk_init()

add_executable(shifter_pico
    main.c
    shifter_logic.c
    usb_descriptors.c
)

target_include_directories(shifter_pico PRIVATE
    ${CMAKE_CURRENT_LIST_DIR}
)

target_link_libraries(shifter_pico
    pico_stdlib
    pico_unique_id
    hardware_pwm
    tinyusb_device
    tinyusb_board
)

pico_add_extra_outputs(shifter_pico)
