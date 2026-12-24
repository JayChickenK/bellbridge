# BellBridge

**Brings a Ritto 7630 TwinBus apartment intercom into Home Assistant.**

BellBridge is a small ESP32-C6 board that connects to four terminals of the indoor station.
It tells the apartment bell from the street bell and can open the street door, all locally
through [ESPHome](https://esphome.io/), with no cloud. PCBWay assembles it completely.

**[Download v2.1](https://github.com/JayChickenK/bellbridge/releases/tag/v2.1)** (order files) ·
[Before you start](#before-you-start) · [Build your own](#build-your-own) ·
[Changelog](CHANGELOG.md)

<p align="center">
  <img src="docs/images/connections.svg" width="720" alt="Wiring: BellBridge DOOR to Ritto terminal 5, CHIME to 2, FLOOR to 4, GND to 1 (6 is the same). Terminal 3 (+24 V) is never connected. A USB supply powers the board, and Home Assistant shows Doorbell Main, Doorbell Apartment and an Open Door button over Wi-Fi.">
</p>

<!-- TODO after testing: replace the warning, e.g.
> [!NOTE]
> **Built and tested:** v2.1 on a Ritto 7630 (YYYY-MM-DD), see the [test report](docs/testing.md).
-->
> [!WARNING]
> **Not tested on an intercom yet.** One v1.0 board has been built; it starts and connects to
> Wi-Fi. v2.1 is designed and checked, but no v2.1 board has been built.

## What you get

- **Two separate doorbells** in Home Assistant: "Doorbell Main" and "Doorbell Apartment".
- **An "Open Door" button** that buzzes the street door.
- **Auto Open** for expected guests: while it is on, every street ring opens the door. It
  turns itself off after 30 minutes (adjustable) and on every restart.
- **Isolated from the intercom bus:** every signal crosses a gap as light, and the power comes
  from USB-C, not from the bus.
- **Works with existing [ritto-esp](https://github.com/duramson/ritto-esp) automations:** same
  terminal order, same names in Home Assistant.

## How it tells the bells apart

The chime line pulses on every ring. Only the apartment bell also pulls the floor line to
ground, about 1.6 s earlier. When the floor line drops, BellBridge reports "Doorbell
Apartment" and ignores the chime that follows.

<p align="center">
  <img src="docs/images/bells.svg" width="720" alt="Street bell: only CHIME pulses, and Home Assistant shows Doorbell Main. Apartment bell: FLOOR drops to ground first, CHIME pulses 1.6 s later and is ignored, and Home Assistant shows Doorbell Apartment.">
</p>

[ritto-esp](https://github.com/duramson/ritto-esp#reverse-engineering-the-bus) measured these
signals with an oscilloscope.

## The board

<p align="center">
  <img src="docs/images/board.svg" width="720" alt="The board from above: on the USB side the ESP32-C6 module with its antenna, the regulator and USB-C; on the intercom side the screw terminal. Between them runs the isolation gap, which the DOOR, CHIME and FLOOR signals cross as light in three optocouplers.">
</p>

<!-- TODO after building: show photos of v2.1 here instead of the render, e.g.
docs/images/assembled-top.jpg and docs/images/installed.jpg -->

| v2.1 (computer render, not a photo) | v1.0, the only version built so far (photo) |
| --- | --- |
| ![BellBridge v2.1 with all parts, computer render](docs/images/render-assembled.jpg) | ![BellBridge v1.0, assembled](docs/images/v1.0-assembled-angle.jpg) |

| | BellBridge v2.1 |
| --- | --- |
| Size | 27.5 × 28 mm with the antenna; tallest part 8.4 mm |
| Controller | ESP32-C6-MINI-1-N4, Wi-Fi 6, 4 MB flash |
| Power | 5 V from USB-C |
| Isolation | 1.6 mm gap without copper on both layers, 3,750 V<sub>rms</sub> optocouplers |
| Terminal | DOOR, CHIME, FLOOR, GND; wires 26–18 AWG |

The circuit, the parts list and the design checks are in
[hardware/README.md](hardware/README.md).

## Before you start

- **Your handset:** BellBridge is made for the Ritto 7630. The guides describe the board HW:16
  (printed on it); the older HW:15 has its contacts in the same places. Other Ritto handsets
  have not been checked.
- **Soldering:** BellBridge comes fully assembled, but its four wires have to be soldered to
  bare contacts inside the handset.
- **At the intercom:** 2.4 GHz Wi-Fi, and a 5 V USB supply with a USB-C cable.
- **Software:** [Home Assistant](https://www.home-assistant.io/) with ESPHome.
- **Cost:** one assembled v1.0 board cost $48.33 at PCBWay, shipping included. v2.1 has not been
  ordered yet.
- **Rented flat:** the intercom usually belongs to the building, so ask before you modify it.

## Build your own

1. **Order** the assembled board with the [v2.1 order files](https://github.com/JayChickenK/bellbridge/releases/tag/v2.1):
   [docs/ordering.md](docs/ordering.md).
2. **Flash** the firmware over USB-C: [firmware/README.md](firmware/README.md).
3. **Test** it on the bench: [docs/testing.md](docs/testing.md).
4. **Install** it at the intercom: [docs/installation.md](docs/installation.md). Never connect
   Ritto terminal 3 (+24 V).
5. **Automate** in Home Assistant. The
   [ritto-esp automations](https://github.com/duramson/ritto-esp/tree/main/home-assistant)
   (notifications, parcel mode, personal door webhooks) work unchanged.

<!-- TODO after testing: add a section "Test results" with the summary of docs/testing.md. -->

## Versions

v2.1 is the current version. Do not build an earlier one unchanged: it loads the handset's
apartment-bell line too heavily ([details](CHANGELOG.md#21---2026-12-22)). All versions have the
same terminal order and GPIOs, so the firmware runs on every one. The changelog
[compares them](CHANGELOG.md#versions-at-a-glance); each version's order files are attached to
its [release](https://github.com/JayChickenK/bellbridge/releases).

## Credits and license

- [duramson/ritto-esp](https://github.com/duramson/ritto-esp): reverse engineering of the
  7630, the circuit and the ESPHome firmware this board is built on (MIT License).
- [eibach/ritto-twinbus](https://github.com/eibach/ritto-twinbus): traced circuit of the 7630
  and bus measurements, which the bell inputs are designed for.
- [deh0511.de](https://deh0511.de/twinbus/) and
  [quhfan.de](https://quhfan.de/post/ritto-twinbus-7630-smart-home-assistant/): terminal
  pinout of the 7630.

[MIT License](LICENSE); the notice of ritto-esp is kept there and in the firmware file. Ritto
and TwinBus are trademarks of their respective owners. This project is not affiliated with or
endorsed by them. You build and install it at your own risk.
