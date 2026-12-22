# MCU Gotchas (load when picking pins, power or antenna placement)

_Checked 2026-12-22. Each fact links its source. Anything not listed here: read the chip datasheet; don't rely on memory._

## ESP32 (classic, e.g. ESP32-WROOM-32 boards)
- Strapping pins: GPIO0, 2, 5, 12, 15 — boot mode/flash voltage depend on their level at reset. [ESP-IDF GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/gpio.html) → datasheet "Boot Configurations".
- GPIO6–11 (and 16–17 on modules with PSRAM) connect to flash/PSRAM: don't use. (same source)
- GPIO34–39 are input-only. (same source, "GPI")
- ADC2 (GPIO0, 2, 4, 12–15, 25–27) can't be used while Wi-Fi is on; use ADC1 (GPIO32–39). (same source)
- GPIO12–15 are JTAG; GPIO1/3 are UART0 TX/RX used for flashing and the boot log. (same source)
- Don't use GPIO36/39 interrupts with ADC or Wi-Fi/BT and sleep enabled (errata GPIO-3.11). (same source)

## ESP32-S3
- Strapping pins: GPIO0, 3, 45, 46. [ESP-IDF GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html)
- GPIO26–32: SPI flash/PSRAM. With octal flash or octal PSRAM, GPIO33–37 are also taken (e.g. modules with S3R8 chips). Check the exact module variant (N8, N16R8, …) in its datasheet. (same source)
- GPIO19/20: USB / USB-JTAG by default. (same source)
- ADC2 = GPIO11–20. Whether it works with Wi-Fi on S3: **not verified here** — read the ESP-IDF ADC "Hardware Limitations" section for S3.

## ESP32-C3
- Strapping pins: GPIO2, 8, 9. [ESP-IDF GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/gpio.html)
- GPIO12–17: SPI flash. GPIO18/19: USB-JTAG. ADC2 is GPIO5 only. (same source)

## Antenna placement (Espressif modules)
- Espressif recommends placing the module so its PCB antenna sits **outside** the base board, and keeping metal/other components away from the antenna. Their S3 layout guide recommends **≥ 15 mm clearance in all directions inside the housing** around the antenna. [ESP32-S3 PCB layout guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html). For other modules, copy the keep-out from that module's datasheet or its chip's hardware design guide; tag it `VERIFIED` with section, or `UNKNOWN`.
- Dev boards (DevKitC, SuperMini, etc.): copy the antenna keep-out from the board vendor if given; otherwise apply the module guidance and tag it `ASSUMED`.

## Power
- Wi-Fi TX causes sudden current increases that can collapse a weak 3.3 V rail and trigger brownout resets. Size the regulator and bulk capacitance from the chip's current figures. [ESP32 schematic checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html)
- Take peak/average currents from the module datasheet's RF current table; tag them `VERIFIED` with the table number.

## Other MCUs (RP2040, ATmega, STM32, nRF52…)
`check_pins.py` has no rules for them. Record boot/strapping pins, flash pins and USB pins from the datasheet in the pin table's Notes, with sources.
