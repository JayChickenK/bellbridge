# Installing BellBridge at a Ritto 7630

> [!CAUTION]
> The TwinBus runs on about 24 to 30 V DC and is shared by every flat in the building. A short
> between bus lines can disturb the whole intercom system. **Never connect Ritto
> terminal 3 (+24 V) to BellBridge.** In a rented flat the intercom usually belongs to the
> building, so ask before you modify it.

Flash and bench-test the board first ([firmware/README.md](../firmware/README.md),
[testing.md](testing.md)), so that any problem shows up before the intercom is open.

## You need

- BellBridge, flashed and tested
- a USB-C cable and a 5 V USB power supply (0.5 A is plenty)
- four short, thin wires: 26 or 24 AWG suits the handset's narrow contacts and J1 (which
  takes 26–18 AWG, up to 1.0 mm²); strip 4–5 mm for J1
- a soldering iron with a fine tip, and solder
- a small flat screwdriver for J1's M1.6 screws (at most 0.1 N·m)
- double-sided foam tape or another insulating mount (the board has no mounting holes)
- a multimeter

## Terminals

BellBridge connects to bare contact fingers on two edges of the 7630's board, not to the green
plug of the bus cable:

![Where terminals 1 to 6 are on the board of the Ritto 7630](images/contacts.svg)

The numbers are not printed on the board. Terminals 1, 2 and 3 are the three contacts at the
top edge, right of the green plug. At the bottom edge there are seven: from the left, 4 is
the first, 5 the third and 6 the fourth. The second one belongs to the handset's light
button; leave it free. The older board HW:15 has the contacts in the same places.

The contacts have no screws or clamps, so the wires are soldered on, as in ritto-esp's build
([photo](https://github.com/duramson/ritto-esp/blob/main/images/hardware/installed.jpg)).

Terminals 1 and 6 are the handset's own ground, behind its bridge rectifier. They are not the
bus wire a or b, so never connect J1's GND to the green plug.

The signals are from
[ritto-esp](https://github.com/duramson/ritto-esp#reverse-engineering-the-bus), confirmed by
[quhfan.de](https://quhfan.de/post/ritto-twinbus-7630-smart-home-assistant/) (with a photo of
the contacts), [deh0511.de](https://deh0511.de/twinbus/) and the circuit traced by
[eibach/ritto-twinbus](https://github.com/eibach/ritto-twinbus):

| Ritto terminal | Signal | BellBridge J1 |
| --- | --- | --- |
| 1 | GND | GND (1 or 6, one is enough) |
| 2 | KLINGEL, chime: ~5 V pulse on any ring | CHIME |
| 3 | +24 V: the rectified bus voltage, up to about 30 V | **not connected** |
| 4 | ETAGE, floor: idles at ~5 V, drops to GND on an apartment ring | FLOOR |
| 5 | door opener: buzzes when pulled to GND | DOOR |
| 6 | GND | GND (1 or 6, one is enough) |

J1's pins from right to left (top view, wire openings at the bottom) are DOOR, CHIME,
FLOOR, GND, as printed above the terminal. The Ritto side of this picture is schematic; go by
the numbers, not by the order:

![Wiring between BellBridge and the Ritto 7630](images/connections.svg)

## Steps

1. **Measure before connecting anything.** With the intercom idle, measure against
   terminal 1: terminal 2 about 0 V, terminal 4 about 5 V, terminal 3 about 24 to 30 V. Ring the
   street bell: terminal 2 rises to about 5 V for about half a second. If your board
   behaves differently, stop and compare with the ritto-esp measurements.
2. **Unplug the bus cable.** Pull the green plug off the handset's board and leave its wires in
   it. The handset is off now, and soldering cannot short the bus. Wait until terminal 3 reads
   about 0 V against terminal 1.
3. **Solder the wires** to terminals 2, 4, 5 and 1 (or 6), with BellBridge not connected yet.
   Tin the contact and the wire first and keep the joints small: terminal 3 (+24 V) is right
   next to 2. Then check with the multimeter that no soldered contact is connected to its
   neighbours.
4. **Connect BellBridge** at J1: DOOR to 5, CHIME to 2, FLOOR to 4 and GND to 1 (or 6), as in
   the ritto-esp build. Check that no wire touches terminal 3.
5. **Plug the bus cable back in** and measure terminal 4 again: with BellBridge connected it
   should read about 3.0 to 3.5 V. If it is below 2.5 V, disconnect FLOOR, because the handset
   may then take the apartment button for pressed.
6. **Place the board** with the antenna up and the cables down: USB-C and J1 sit side by
   side on the bottom edge, so the USB cable and the bus wires both leave the board
   downward. The module's antenna is the part beyond its metal shield that sticks out
   5.2 mm past the top edge, along the left half of it. Espressif recommends at least 15 mm
   of free space around it in all directions inside the housing: keep metal (back boxes,
   mounting plates, the intercom's chassis), the housing wall and the bus wiring that far
   away, and do not put the board in a metal box. Do not push, wedge or rest the board on
   the antenna.
   Insulate the back of the board with foam tape: the J1 pins, the USB shell lugs and the
   two test pads are exposed there. J1 stands 8.4 mm tall plus the wires, and the USB-C
   plug below the board needs room for its cable bend.
7. **Power it** from the USB-C supply. Within a few seconds the node is online in Home
   Assistant.
8. **Test it at the door** (section 4 of [testing.md](testing.md)). Then check that the
   handset still rings and opens the door as before.
9. **Close the housing** and check that the lid and the handset still fit.

<!-- TODO after installing: describe where the board fits in or behind the 7630 housing,
how the USB cable is routed, and add a photo (docs/images/installed.jpg). Blur names and
flat numbers on the photo. -->
