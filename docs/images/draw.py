# Draws the pictures of the main README, connections.svg (wiring), bells.svg (how the two bells
# are told apart) and board.svg (the board explained), and contacts.svg for the installation
# guide (where the terminals are on the handset). The BellBridge board in them is the real one:
# outline, parts, pads and tracks come from hardware/generate.py, which places and routes them
# first (under a minute). Run it again after a layout change:
#
#     python docs/images/draw.py

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "hardware"))
sys.dont_write_bytecode = True
import generate as gen  # noqa: E402

FONT = "-apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif"
INK, MUTED, BORDER, PAPER, PANEL = "#1f2328", "#59636e", "#d1d9e0", "#ffffff", "#f6f8fa"
RED = "#c62f30"
USB_SIDE, BUS_SIDE = "#e1eee4", "#e6e9f3"
COPPER, COPPER_BACK, PAD, CHIP = "#b9cbbd", "#cbd8ce", "#c8cdd2", "#2f353c"

# One colour per wire to the intercom, the same in all pictures. DOOR, CHIME and FLOOR also
# differ for colour-blind readers and stand out from both sides of the board.
WIRE = {"GND": "#4d5963", "CHIME": "#2370cd", "FLOOR": "#e0620f", "DOOR": "#00937a"}
# The nets such a line runs through on the board: terminal, optocoupler LED, module pin.
SIGNAL = {
    "CHIME": "CHIME", "LED_CHIME": "CHIME", "GPIO18": "CHIME",
    "FLOOR": "FLOOR", "LED_FLOOR": "FLOOR", "GPIO20": "FLOOR",
    "DOOR": "DOOR", "LED_DOOR": "DOOR", "GPIO19": "DOOR",
}
# Ritto 7630: terminal, its name (two lines) and the BellBridge wire that goes there, as in
# docs/installation.md.
RITTO = (
    (1, "GND", "", "GND"),
    (2, "KLINGEL", "chime", "CHIME"),
    (3, "+24 V", "never connect", None),
    (4, "ETAGE", "floor", "FLOOR"),
    (5, "Door", "opener", "DOOR"),
    (6, "GND", "same as 1", None),
)


class Picture:
    def __init__(self, width, height, title):
        self.width, self.height, self.title = width, height, title
        self.items = []

    def add(self, tag, content=None, **attrs):
        def value(v):
            return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

        parts = [tag] + [f'{k.replace("_", "-")}="{value(v)}"' for k, v in attrs.items() if v is not None]
        self.items.append(f"<{' '.join(parts)}" + ("/>" if content is None else f">{content}</{tag}>"))

    def rect(self, x, y, w, h, fill="none", stroke=None, width=1.0, radius=0.0):
        self.add("rect", x=float(x), y=float(y), width=float(w), height=float(h), rx=float(radius) or None,
                 fill=fill, stroke=stroke, stroke_width=float(width) if stroke else None)

    def dot(self, x, y, r, fill, stroke=None, width=1.0):
        self.add("circle", cx=float(x), cy=float(y), r=float(r), fill=fill, stroke=stroke,
                 stroke_width=float(width) if stroke else None)

    def path(self, d, color, width, dash=None, cap="round", fill="none"):
        self.add("path", d=d, fill=fill, stroke=color, stroke_width=float(width), stroke_linecap=cap,
                 stroke_linejoin="round", stroke_dasharray=dash)

    def line(self, points, color, width, dash=None, cap="round"):
        self.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points), color, width, dash, cap)

    def text(self, x, y, label, size=15.0, weight=400, color=INK, anchor="start", halo=None):
        self.add("text", label, x=float(x), y=float(y), font_size=float(size), font_weight=weight, fill=color,
                 text_anchor=anchor, stroke=halo, stroke_width=4 if halo else None,
                 stroke_linejoin="round" if halo else None, paint_order="stroke" if halo else None)

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
                f'width="{self.width}" height="{self.height}" font-family="{FONT}" role="img">')
        card = (f'<rect x="0.5" y="0.5" width="{self.width - 1}" height="{self.height - 1}" rx="12" '
                f'fill="{PAPER}" stroke="{BORDER}"/>')
        text = "\n".join([head, f"<title>{self.title}</title>", card, *self.items, "</svg>"]) + "\n"
        (HERE / name).write_bytes(text.encode("utf-8"))  # LF on every platform


def body(ref):
    # Package body of a part, seen from above: x0, y0, x1, y1 in board millimetres.
    part = next(q for q in gen.PARTS if q.ref == ref)
    x0, y0, x1, y1 = gen.BODIES[part.footprint]
    (ax, ay), (bx, by) = gen.rot_xy(x0, y0, part.rot), gen.rot_xy(x1, y1, part.rot)
    return part.x + min(ax, bx), part.y + min(ay, by), part.x + max(ax, bx), part.y + max(ay, by)


def pin_x(wire):
    # Position of a wire's pin on the terminal J1 (its nets are named like the wires).
    return next(p.x for p in gen.pads_of("J1") if p.net in (wire, f"{wire}_BUS"))


def draw_board(pic, left, top, s, all_copper=False):
    # The board from above at s pixels per millimetre; (left, top) is the upper left corner,
    # level with the antenna's tip. The three signals are coloured (dashed: on the back), other
    # copper is muted or left out. Returns the functions that turn millimetres into pixels.
    def px(x):
        return left + x * s

    def py(y):
        return top + y * s

    def box(rect, fill, stroke=None, width=1.0, radius=0.0):
        x0, y0, x1, y1 = rect
        pic.rect(px(x0), py(y0), (x1 - x0) * s, (y1 - y0) * s, fill, stroke, width, radius * s)

    def via(v, color, size):
        pic.dot(px(v.x), py(v.y), size * s, color)
        pic.dot(px(v.x), py(v.y), 0.15 * s, PAPER)

    # the two sides and the copper-free gap between them
    outline = (gen.BOARD_X0, gen.BOARD_Y0, gen.BOARD_W, gen.BOARD_H)
    gap = [(px(x), py(y)) for x, y in gen.BARRIER]
    box(outline, USB_SIDE)
    corners = [gap[0], (px(gen.BOARD_W), py(gen.BOARD_Y0)), (px(gen.BOARD_W), py(gen.BOARD_H)), *reversed(gap)]
    pic.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in corners) + " Z", "none", 0, fill=BUS_SIDE)
    pic.line(gap, PAPER, 2 * gen.ISO_HALF * s, cap="butt")
    box(outline, "none", "#7d8b81", max(1.2, 0.1 * s), 0.12)

    # copper
    if all_copper:
        for seg in gen.SEGS:
            if seg.net not in SIGNAL:
                color = COPPER if seg.layer == "F" else COPPER_BACK
                pic.line([(px(seg.x1), py(seg.y1)), (px(seg.x2), py(seg.y2))], color, max(1.0, seg.w * s))
        for v in gen.VIAS:
            if v.net not in SIGNAL:
                via(v, COPPER, 0.325)
    for p in gen.PADS:
        if p.layer != "B" and p.ref != "U1" and (p.net or not p.drill):
            box((p.x - p.hw, p.y - p.hh, p.x + p.hw, p.y + p.hh), PAD, radius=p.radius)
    for layer in ("B", "F"):
        dash = f"{0.55 * s:.1f} {0.55 * s:.1f}" if layer == "B" else None
        for seg in gen.SEGS:
            if seg.net in SIGNAL and seg.layer == layer:
                ends = [(px(seg.x1), py(seg.y1)), (px(seg.x2), py(seg.y2))]
                pic.line(ends, WIRE[SIGNAL[seg.net]], max(2.2, 0.3 * s), dash)
    for v in gen.VIAS:
        if v.net in SIGNAL:
            via(v, WIRE[SIGNAL[v.net]], 0.36)

    # resistors and capacitors with their metal ends, then the ICs with pin 1
    for part in gen.PARTS:
        if part.ref.rstrip("0123456789") in ("R", "C"):
            x0, y0, x1, y1 = body(part.ref)
            end = 0.25 * max(x1 - x0, y1 - y0)
            ex, ey = (end, 0.0) if x1 - x0 > y1 - y0 else (0.0, end)
            box((x0, y0, x1, y1), "#cfd4d9", radius=0.05)
            box((x0 + ex, y0 + ey, x1 - ex, y1 - ey), CHIP if part.ref[0] == "R" else "#a87c52")
    for ref in ("OK1", "OK2", "OK3", "U2", "U3"):
        box(body(ref), CHIP, radius=0.15)
        if ref.startswith("OK"):
            x0, y0, x1, y1 = body(ref)
            pin1 = gen.pads_of(ref, "1")[0]
            x = x0 + 0.55 if pin1.x < x0 else x1 - 0.55
            y = y0 + 0.55 if pin1.y < (y0 + y1) / 2 else y1 - 0.55
            pic.dot(px(x), py(y), 0.2 * s, "#e8e4d8")

    # module with a simplified antenna and its metal shield
    x0, y0, x1, y1 = body("U1")
    box((x0, y0, x1, y1), "#24292e", radius=0.2)
    track, x = [(x0 + 0.9, 4.6), (x0 + 0.9, 0.8)], x0 + 0.9
    for turn in range(6):
        x += 1.0
        track += [(x, 0.8), (x, 3.4)] if turn % 2 == 0 else [(x, 3.4), (x, 0.8)]
    track += [(x1 - 0.9, 0.8), (x1 - 0.9, 3.4)]
    pic.line([(px(a), py(b)) for a, b in track], "#d8b24a", 0.42 * s)
    box((x0 + 0.6, 6.1, x1 - 0.6, 16.1), "#dfe3e8", "#aeb6be", 1.0, 0.25)

    # USB-C receptacle and screw terminal
    x0, y0, x1, y1 = body("J2")
    box((x0, y0, x1, y1), "#cfd6dd", "#8f99a3", 1.0, 0.5)
    box((x0 + 0.7, y1 - 0.75, x1 - 0.7, y1 - 0.35), "#7a848e", radius=0.2)
    x0, y0, x1, y1 = body("J1")
    box((x0, y0, x1, y1), "#3fae6b", "#23784a", 1.2, 0.15)
    box((x0, y1 - 1.5, x1, y1), "#2f9359", radius=0.15)
    for p in gen.pads_of("J1"):
        pic.dot(px(p.x), py(p.y - 0.35), 0.95 * s, "#eef1f3", "#23784a", 1.2)
        pic.line([(px(p.x - 0.62), py(p.y - 0.35)), (px(p.x + 0.62), py(p.y - 0.35))], "#7a848e", 0.24 * s)
    return px, py


def connections():
    # Which wire goes where, and what Home Assistant gets.
    pic = Picture(680, 556, "BellBridge between a Ritto 7630 intercom and Home Assistant")
    left, top, s = 127, 34, 10
    strip = 422                                      # upper edge of the Ritto terminals

    def terminal_x(number):
        return 164 + 90 * (number - 1)

    pic.rect(112, strip - 12, 548, 122, BUS_SIDE, radius=10)
    usb = left + s * sum(body("J2")[0::2]) / 2
    pic.path(f"M{usb:.1f},{top + 284} C{usb:.1f},{top + 340} 64,{strip - 90} 64,{strip}", "#aeb6be", 9)
    pic.rect(22, strip, 84, 56, "#f3f5f7", "#aeb6be", 1.5, 8)
    pic.text(64, strip + 24, "USB supply", 12.5, 700, anchor="middle")
    pic.text(64, strip + 43, "5 V", 12.5, 400, MUTED, "middle")

    # Wires with a white edge, so that FLOOR visibly passes over CHIME.
    wired = {wire: number for number, _, _, wire in RITTO if wire}
    for wire in ("GND", "CHIME", "FLOOR", "DOOR"):
        x0, x1 = left + s * pin_x(wire), terminal_x(wired[wire])
        y0, y1 = top + 286, strip - 24
        curve = f"M{x0:.1f},{y0} C{x0:.1f},{y0 + 46} {x1},{y1 - 46} {x1},{y1 + 10}"
        pic.path(curve, PAPER, 10)
        pic.path(curve, WIRE[wire], 5)
    draw_board(pic, left, top, s)

    for number, name, note, wire in RITTO:
        x, warn = terminal_x(number), name == "+24 V"
        color = INK if wire else RED if warn else MUTED
        pic.rect(x - 42, strip, 84, 64, PAPER if wire else "#f3f5f7", "#8f99a3" if wire else "#c3cad1", 1.5, 6)
        pic.text(x, strip + 22, number, 17, 700, color, "middle")
        pic.text(x, strip + 41, name, 13.5, 600, color, "middle")
        if note:
            pic.text(x, strip + 56, note, 11 if warn else 12, 400, RED if warn else MUTED, "middle")
        if warn:
            pic.path(f"M{x - 9},{strip - 22} l18,18 M{x + 9},{strip - 22} l-18,18", RED, 3.5)
        if wire:
            width = 9.6 * len(wire) + 20
            pic.rect(x - width / 2, strip - 35, width, 26, PAPER, WIRE[wire], 3, 13)
            pic.text(x, strip - 16.8, wire, 15, 700, anchor="middle")
    pic.text(386, strip + 93, "Terminals of the Ritto 7630 indoor station (schematic)", 15, 600, anchor="middle")

    pic.text(22, 56, "BellBridge", 18, 700)
    pic.text(22, 76, f"{gen.BOARD_W:g} × {gen.BOARD_H:g} mm", 13.5, 400, MUTED)
    for r in (16, 28, 40):
        pic.path(f"M{312 + 0.72 * r:.1f},{58 - 0.7 * r:.1f} A{r},{r} 0 0 1 {312 + 0.72 * r:.1f},{58 + 0.7 * r:.1f}", INK, 3.2)
    pic.text(364, 53, "Wi-Fi", 15, 600)
    pic.text(364, 71, "no cloud", 13.5, 400, MUTED)
    pic.rect(440, 34, 218, 214, PANEL, BORDER, 1.5, 10)
    pic.text(456, 62, "Home Assistant", 17, 700)
    entities = (("Doorbell Main", "the street bell rang", "CHIME"), ("Doorbell Apartment", "the apartment bell rang", "FLOOR"),
                ("Open Door", "buzzes the street door", "DOOR"))
    for i, (name, note, wire) in enumerate(entities):
        y = 76 + 56 * i
        pic.rect(452, y, 194, 48, PAPER, BORDER, 1.2, 7)
        pic.dot(465, y + 24, 6, WIRE[wire])
        pic.text(478, y + 21, name, 14.5, 600)
        pic.text(478, y + 38, note, 12.5, 400, MUTED)
    pic.save("connections.svg")


def bells():
    # The two rings over time. Levels, the 0.5 s chime and its 1.6 s delay as measured by
    # ritto-esp; the 4 s that a doorbell stays on (and the chime ignored) as in the firmware.
    pic = Picture(680, 352, "How the signals tell the street bell from the apartment bell")
    s = 42                                           # pixels per second
    chime, floor, home, axis = 78, 158, 236, 290     # upper edges of the rows
    for y, name, terminal in ((chime, "CHIME", 2), (floor, "FLOOR", 4)):
        pic.text(22, y + 14, name, 15, 700)
        pic.text(22, y + 32, f"terminal {terminal}", 12.5, 400, MUTED)
        pic.text(128, y + 5, "5 V", 12.5, 400, MUTED, "end")
        pic.text(128, y + 45, "0 V", 12.5, 400, MUTED, "end")
    pic.text(22, home + 13, "Home", 15, 700)
    pic.text(22, home + 30, "Assistant", 15, 700)

    press, rings, held = 0.6, 0.5, 4.0
    for left, title, apartment in ((142, "Street bell", False), (412, "Apartment bell", True)):
        def at(t, left=left):
            return left + s * t

        end = at(5.7)
        start = press + 1.6 if apartment else press  # the chime begins
        on = press + (0.05 if apartment else 0.1)    # the firmware's debounce time later
        pic.rect(left - 8, 18, end - left + 16, 316, PANEL, radius=10)
        pic.text((left + end) / 2, 45, title, 18, 700, anchor="middle")
        for y in (chime, floor):
            pic.line([(left, y + 40), (end, y + 40)], BORDER, 1)
        if apartment:
            pic.rect(at(on), chime - 8, held * s, 56, "#e2e6ea", radius=4)
            pic.text(at(on) + 6, chime + 8, "ignored", 12.5, 600, MUTED)
            low = [(at(press), floor), (at(press), floor + 40), (at(press + 0.4), floor + 40), (at(press + 0.4), floor)]
            y = floor + 58
            for a, b in (((at(press), y), (at(start), y)), ((at(press), y - 5), (at(press), y + 5)), ((at(start), y - 5), (at(start), y + 5))):
                pic.line([a, b], INK, 1.2)
            pic.text(at(start) + 7, y + 4, "1.6 s", 13, 600)
        else:
            low = []
        high = [(at(start), chime + 40), (at(start), chime), (at(start + rings), chime), (at(start + rings), chime + 40)]
        pic.line([(left, chime + 40), *high, (end, chime + 40)], WIRE["CHIME"], 3)
        pic.line([(left, floor), *low, (end, floor)], WIRE["FLOOR"], 3)
        pic.rect(at(on), home, held * s, 30, WIRE["FLOOR" if apartment else "CHIME"], radius=5)
        pic.text(at(on + held / 2), home + 20, "Doorbell Apartment" if apartment else "Doorbell Main", 14, 700, PAPER, "middle")
        pic.line([(left, axis), (end, axis)], MUTED, 1)
        for t in range(6):
            pic.line([(at(t), axis), (at(t), axis + 5)], MUTED, 1)
            pic.text(at(t) + (3 if t == 0 else 0), axis + 21, f"{t} s" if t in (0, 5) else t, 12.5, 400, MUTED, "middle")
    pic.save("bells.svg")


def board():
    # What is on the board, and the way of the three signals across the isolation gap.
    pic = Picture(760, 586, "The BellBridge board: USB side, isolation gap and intercom side")
    px, py = draw_board(pic, 146, 24, 17, all_copper=True)
    for name, pin, row in gen.J1_LABELS:             # printed on the board like this
        x, y = gen.j1_label_at(pin, row)
        pic.text(px(x), py(y) + 5, name, 14, 700, anchor="middle", halo=BUS_SIDE)
    pic.text(px(gen.U1_X), py(11.4), "ESP32-C6", 24, 700, "#3d444d", "middle")
    pic.text(px((gen.XB + gen.XJ) / 2), py(gen.YK) + 5, "isolation gap", 14, 600, MUTED, "middle")

    callouts = (                                     # text position, anchor, name, notes, target in mm
        (130, 70, "end", "Antenna", ("outside the board",), (3.6, 2.7)),
        (130, 204, "end", "Module", ("Wi-Fi, ESPHome",), (4.4, 10.7)),
        (130, 392, "end", "Regulator", ("5 V to 3.3 V",), (1.5, 21.7)),
        (130, 486, "end", "USB-C", ("power, first flash",), (5.9, 27.2)),
        (630, 174, "start", "Optocouplers", ("signals cross", "the gap as light"), (24.9, 10.6)),
        (630, 462, "start", "Terminal", ("4 wires to", "the intercom"), (26.6, 26.6)),
    )
    for x, y, anchor, name, notes, target in callouts:
        pic.text(x, y, name, 16, 700, anchor=anchor)
        for i, note in enumerate(notes):
            pic.text(x, y + 18 + 16 * i, note, 13.5, 400, MUTED, anchor)
        pic.line([(x + (8 if anchor == "end" else -8), y - 5), (px(target[0]), py(target[1]))], INK, 1.2)
        pic.dot(px(target[0]), py(target[1]), 3.2, INK, PAPER, 1.2)

    x, y = 74, 558
    for color, label in ((USB_SIDE, "USB side"), (BUS_SIDE, "intercom side")):
        pic.rect(x, y - 8, 16, 16, color, "#7d8b81", 1, 3)
        pic.text(x + 22, y + 5, label, 14)
        x += 42 + 7.6 * len(label)
    for color, label, dash in ((WIRE["CHIME"], "CHIME", None), (WIRE["FLOOR"], "FLOOR", None), (WIRE["DOOR"], "DOOR", None),
                               (MUTED, "track on the back", "7 9")):
        pic.line([(x, y), (x + 24, y)], color, 5, dash)
        pic.text(x + 31, y + 5, label, 14)
        x += 51 + 7.6 * len(label)
    pic.save("board.svg")


def contacts():
    # Where terminals 1-6 are on the board of the Ritto 7630 (HW:15 and HW:16), simplified from the
    # photos of ritto-esp and quhfan.de; positions in mm from the board's upper left corner.
    pic = Picture(680, 536, "Where terminals 1 to 6 are on the board of the Ritto 7630")
    left, top, s = 60, 84, 7.0

    def px(x):
        return left + x * s

    def py(y):
        return top + y * s

    def button(x, y, name, side):
        pic.rect(px(x) - 21, py(y) - 21, 42, 42, "#8a7f78", radius=4)
        pic.dot(px(x), py(y), 10, "#5f5650")
        pic.text(px(x) + 28 * side, py(y) + 5, name, 13.5, 400, MUTED, "start" if side > 0 else "end")

    # board with the opening for the handset cord, chip, capacitors, handset socket and buttons
    edge = [(0, 0), (78.5, 0), (78.5, 54), (46, 54), (46, 48), (35, 48), (35, 54), (0, 54)]
    pic.path("M" + " L".join(f"{px(x):.1f},{py(y):.1f}" for x, y in edge) + " Z", "#8f99a3", 1.6, fill=BUS_SIDE)
    pic.rect(px(47.5), py(11.5), 7.5 * s, 12 * s, CHIP, radius=2)
    for x, y in ((28.5, 21), (71, 13)):
        pic.dot(px(x), py(y), 3.1 * s, "#c8cdd2", "#8f99a3", 1.2)
    pic.rect(px(34.5), py(29), 11.5 * s, 16 * s, CHIP, radius=4)
    pic.text(px(40.25), py(36.5), "handset", 13, 400, PAPER, "middle")
    pic.text(px(40.25), py(39), "socket", 13, 400, PAPER, "middle")
    button(24.5, 31, "Einstellen", -1)
    button(68.5, 33.5, "Lautst.", -1)
    button(68.5, 46, "TÜ", -1)
    pic.text(px(3), py(51), "Ritto 7630, board HW:16", 14.5, 600)

    # green plug of the bus cable
    pic.rect(px(8), top - 58, 14.5 * s, 58 + 5 * s, "#3fae6b", "#23784a", 1.2, 3)
    for i, name in enumerate(("a", "b", "ED", "ED")):
        pic.text(px(10 + 3.5 * i), top - 34, name, 13, 700, PAPER, "middle")
    pic.text(px(15.25), top - 6, "bus cable", 13, 400, PAPER, "middle")

    # edge contacts; the wired ones have a tag with their number and BellBridge's wire
    def finger(x, y, h, color):
        pic.rect(px(x) - 5, y, 10, h, color, radius=1.5)

    def contact(number, wire, x, bottom, tag_x, note=None):
        color = WIRE[wire] if wire in WIRE else RED
        y = py(54) - 34 if bottom else top
        tag_y = py(54) + 40 if bottom else top - 44
        width = 9.4 * len(f"{number} {wire}") + 20
        pic.line([(px(x), y + 34 if bottom else y), (tag_x, tag_y - 13 if bottom else tag_y + 13)], color, 2.5)
        finger(x, y, 34, color)
        pic.rect(tag_x - width / 2, tag_y - 13, width, 26, PAPER, color, 3, 13)
        pic.text(tag_x, tag_y + 5.2, f"{number} {wire}", 15, 700, INK if wire in WIRE else RED, "middle")
        if note:
            pic.text(tag_x + width / 2 + 9, tag_y + 5, note, 13.5, 600 if color == RED else 400, color if color == RED else MUTED)

    for i in range(7):
        finger(48.3 + 2.4 * i, py(54) - 34, 34, "#aab2ba")
    contact(1, "GND", 27.0, False, 268)
    contact(2, "CHIME", 29.3, False, 360)
    contact(3, "+24 V", 31.6, False, 462, "never connect")
    contact(4, "FLOOR", 48.3, True, 330)
    contact(5, "DOOR", 53.1, True, 430)
    contact(6, "GND", 55.5, True, 522, "same as 1")
    pic.save("contacts.svg")


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        gen.place_all()
        gen.route()
        gen.apply_hand_routes()
    connections()
    bells()
    board()
    contacts()
    print("connections.svg, bells.svg, board.svg and contacts.svg written to", HERE.relative_to(HERE.parents[1]))


if __name__ == "__main__":
    main()
