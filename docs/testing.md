# BellBridge test report

Bring-up and acceptance tests for a manufactured board. Fill in the **Result** column as
you go, then add the result to the [main README](../README.md).

<!-- TODO: fill in -->

| | |
| --- | --- |
| Board revision | v2.1 |
| Boards received / tested | |
| PCBWay order (date, finish) | |
| ESPHome version | |
| Tested by, date | |

## 1. Inspection (unpowered)

The board has no room for part names, so use this picture to find the parts. The supply pads
are in colour, which also helps with the measurements in section 2.

![BellBridge v2.1, top side with the part names](../hardware/plots/parts.svg)

| # | Check | Expected | Result |
| --- | --- | --- | --- |
| 1.1 | U1 (module) | antenna sticking out past the top edge, undamaged; silkscreen pin-1 dot beside the module's upper-left corner (the small dot on the module's shield sits at its lower left, as in Espressif's drawing) | |
| 1.2 | J2 (USB-C) | opening at the bottom edge; signal pads and the four shell lugs soldered | |
| 1.3 | U2, U3 | pin 1 at the dots (U2 lower left; U3 bottom right, just above J2) | |
| 1.4 | OK1–OK3 | pin 1 at the dots (upper left on OK1, lower right on OK2 and OK3) | |
| 1.5 | J1 | wire openings toward the bottom edge, four pins soldered | |
| 1.6 | Solder joints | no bridges at U1, J2, U3 (0.5 mm pitch); no 0402 part standing on one end | |

## 2. Isolation and power

| # | Check | Expected | Result |
| --- | --- | --- | --- |
| 2.1 | Resistance J1 GND ↔ USB-C shell | open (meter shows OL) | |
| 2.2 | Resistance J1 DOOR, CHIME, FLOOR ↔ USB-C shell | open | |
| 2.3 | Resistance across C1 (VBUS ↔ GND), unpowered | no short | |
| 2.4 | 3.3 V across C5 or C2, powered from USB | 3.25–3.35 V | |
| 2.5 | Supply current at 5 V, Wi-Fi connected | record (typically below 100 mA) | |

## 3. Firmware and bench tests

For 3.6–3.11 use a separate 5 V source, such as a second USB supply or a lab supply, with
its minus on J1 GND. If you take it from the supply that powers BellBridge, the two grounds
are joined during the test. The tests still work, but the isolation is bypassed.

| # | Check | Expected | Result |
| --- | --- | --- | --- |
| 3.1 | USB-C to a computer | USB JTAG/serial debug unit, VID:PID 303A:1001 | |
| 3.2 | `esphome run firmware/ritto-intercom.yaml` | flashes, boots, joins Wi-Fi | |
| 3.3 | Plug in USB with TP1 and TP2 (back) bridged by tweezers, run `esptool --before no-reset chip-id`; then replug without the bridge | the chip answers (download mode); without the bridge the firmware starts | |
| 3.4 | Home Assistant | device adopted with the API key; the entities listed in `firmware/README.md` present | |
| 3.5 | Wi-Fi signal on the bench | record dBm and distance | |
| 3.6 | CHIME: 5 V for about 0.5 s | "Doorbell Main" on for 4 s | |
| 3.7 | FLOOR connected to 5 V through a 10 kΩ resistor, as in the handset; then pulled to GND for about 0.5 s | about 3.0 V on FLOOR at rest, no ring; then "Doorbell Apartment" on for 4 s | |
| 3.8 | FLOOR pulled to GND, CHIME pulse within 4 s | only "Doorbell Apartment" | |
| 3.9 | DOOR: 5 V through 1 kΩ to DOOR, voltmeter DOOR ↔ GND, press "Open Door" | about 5 V idle, below 0.4 V for 0.5 s | |
| 3.10 | Same setup, unplug and replug USB, wait for the boot | DOOR stays high, no pulse | |
| 3.11 | Current into CHIME at 5 V (optional) | about 0.4 mA | |
| 3.12 | FLOOR pulled to GND twice, 3 s apart; CHIME pulse about 1.6 s after the second | only "Doorbell Apartment", on until 4 s after the second | |
| 3.13 | Setup of 3.9, "Door Open Duration" set to 2 s, press "Open Door"; then restart the board | DOOR below 0.4 V for 2 s; the setting is still 2 s after the restart | |
| 3.14 | Setup of 3.9, "Auto Open" on, CHIME pulse; then the sequence of 3.8 | "Doorbell Main" and DOOR low about 2 s after the pulse; the sequence of 3.8 does not open | |
| 3.15 | "Auto Open" on, then restart the board | "Auto Open" is off after the restart | |
| 3.16 | "Auto Open Time" 1 min, "Auto Open" on; then "Auto Open Time" 0, "Auto Open" on | off again after about 1 min; with 0 it stays on until switched off | |

Keep FLOOR connected to 5 V through the 10 kΩ resistor during all bench tests. With FLOOR
open, the input reads as a held apartment button.

## 4. On the intercom

| # | Check | Expected | Result |
| --- | --- | --- | --- |
| 4.1 | Voltage on terminal 4 against terminal 1, BellBridge connected, no bell pressed | 3.0–3.5 V; if it is below 2.5 V, disconnect FLOOR, as the handset may then take the apartment button for pressed ([why](../hardware/README.md#signals)) | |
| 4.2 | Street bell | only "Doorbell Main" | |
| 4.3 | Apartment bell, short press | only "Doorbell Apartment" | |
| 4.4 | Apartment bell, long press (more than 2 s) | only "Doorbell Apartment" | |
| 4.5 | "Open Door" in Home Assistant | street door buzzes | |
| 4.6 | Handset with BellBridge connected | rings for the street bell and for the apartment bell, opens the door as before | |
| 4.7 | Wi-Fi signal, installed | record dBm (−75 dBm or better is comfortable) | |
| 4.8 | Ringer muted on the handset, then street bell (optional) | record whether "Doorbell Main" still appears | |
| 4.9 | "Auto Open" on, street bell; turn it off afterwards | street door buzzes about 2 s after the ring | |

## 5. Long-term

| # | Check | Expected | Result |
| --- | --- | --- | --- |
| 5.1 | One week in service | no false or missed rings, no unexpected reboots (uptime) | |

## Problems found

<!-- TODO: list every problem, its workaround, and whether it needs a hardware change (v2.2).
If none: "None." -->

## Photos

<!-- TODO: add to docs/images/ and link here: assembled board (top and bottom), installed
board, and optionally scope captures. Remove names and flat numbers from photos of the
intercom, and strip location data (EXIF) before committing. -->
