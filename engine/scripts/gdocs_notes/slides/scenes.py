#!/usr/bin/env python3
"""Hand-made animations for the @course figures of a note (Rule 125). Reused by every deck."""
from slide_lib import (ACCENT, CENTER, DIM, GOOD, INK, LAYER, LEFT, LINE, MUTED, OVAL, PANEL, RECT, TEXT, WARN)

NAMES = {7: "Application", 6: "Presentation", 5: "Session", 4: "Transport", 3: "Network", 2: "Data link",
         1: "Physical"}


def stack(d, x, y, w, rh, active=(), numbers=(7, 6, 5, 4, 3, 2, 1), short=False):
    for i, n in enumerate(numbers):
        on = n in active
        d.box(x, y + i * rh, w, rh - 0.05, str(n) if short else f"{n}  {NAMES[n]}", LAYER[n] if on else PANEL,
              INK if on else MUTED, 15, on, shape=RECT)


def layer_chart(d, title, caps):
    units = {7: "Data", 6: "Data", 5: "Data", 4: "Segment", 3: "Packet", 2: "Frame", 1: "Bits"}
    words = {1: "Please", 2: "Do", 3: "Not", 4: "Throw", 5: "Sausage", 6: "Pizza", 7: "Away"}
    for k in range(1, 8):
        d.new(title, "Memory sentence, read from the bottom up: ==" + " ".join(words[i] for i in range(1, k + 1)) + "==")
        for i, n in enumerate(range(7, 0, -1)):
            y, on = 1.2 + i * 0.68, n <= k
            d.box(0.45, y, 2.2, 0.62, units[n] if on else "", PANEL if on else None, TEXT, 17, line=LINE)
            d.box(2.75, y, 6.6, 0.62, f"{n}  {NAMES[n]}" if on else "", LAYER[n] if on else None, INK, 19, True,
                  line=None if on else LINE)
            d.box(9.45, y, 3.43, 0.62, words[n] if on else "", DIM if n == k else (PANEL if on else None), WARN, 20,
                  True, line=LINE)


def presentation_arrows(d, title, caps):
    order = list(range(7, 0, -1)) + list(range(1, 8))
    for step, n in enumerate(order):
        down = step < 7
        d.new(title, f"{'Sending' if down else 'Receiving'}: the data is at layer {n}, {NAMES[n]}.")
        stack(d, 4.4, 1.2, 4.5, 0.68, active=(n,))
        x = 3.4 if down else 9.9
        d.arrow(x, 1.3 if down else 5.8, x, 5.8 if down else 1.3, ACCENT if down else GOOD, 6)
        d.dot(x, 1.5 + (7 - n) * 0.68, "", WARN, 0.45)
        d.text(x - 2.0 if down else x + 0.35, 3.1, 1.7, 0.8, "SEND" if down else "RECEIVE", 20,
               ACCENT if down else GOOD, True, CENTER)


def presentation(d, title, caps):
    stages = [("The page you see", "Hi"), ("ASCII numbers", "72  105"), ("In hexadecimal", "48  69"),
              ("Compressed", "smaller bytes"), ("Encrypted", "9F 1C E7 4A"), ("Travels like this", "9F 1C E7 4A")]
    notes = ["You read letters on the screen.", "Each letter gets a number: H is 72 and i is 105.",
             "The same numbers written in hexadecimal: 48 and 69.", "Compression makes the data smaller.",
             "Encryption hides it. These bytes are only an illustration.",
             "==The form you can read is not the form that crosses the network.=="]
    for k in range(len(stages)):
        d.new(title, notes[k])
        for i, (name, value) in enumerate(stages[:k + 1]):
            x, y = 0.45 + (i % 3) * 4.25, 1.4 + (i // 3) * 2.35
            d.box(x, y, 3.6, 0.6, name, ACCENT if i == k else PANEL, INK if i == k else MUTED, 17, True)
            d.box(x, y + 0.7, 3.6, 1.1, value, DIM, TEXT, 30, True, line=ACCENT if i == k else LINE)
            if i % 3:
                d.arrow(x - 0.6, y + 1.25, x - 0.05, y + 1.25, ACCENT)


def two_ends(d, left, right, sub_left="", sub_right=""):
    for x, name, sub in ((0.6, left, sub_left), (10.13, right, sub_right)):
        d.box(x, 2.3, 2.6, 1.6, name, PANEL, TEXT, 20, True, line=ACCENT)
        if sub:
            d.box(x, 4.0, 2.6, 0.6, sub, None, WARN, 18, True)


def session(d, title, caps):
    frames = [(0.15, ">", "Can we talk?", "The session is asked for."), (0.85, ">", "Can we talk?", "The question arrives."),
              (0.5, "<", "Yes", "The other side agrees."), (0.5, "<", "Here is the page", "Now the data flows."),
              (0.2, "<", "Here is the page", "The page arrives."), (0.5, ">", "Goodbye", "The session is ended.")]
    for pos, way, words, note in frames:
        d.new(title, note)
        two_ends(d, "Your computer", "Server")
        d.arrow(3.3, 3.1, 10.05, 3.1, LINE, 3, head=False)
        x = 3.5 + 4.6 * pos
        d.box(x, 2.3, 1.9, 0.65, words, WARN, INK, 16, True)
        d.dot(x + (1.7 if way == ">" else 0.2), 3.1, "", WARN, 0.3)


def segments(d, title, caps):
    order = [1, 2, 4, 3, 5, 7, 6, 8, 9, 11, 10, 12]

    def grid(x, have, newest, head):
        d.box(x, 1.2, 4.4, 0.55, head, PANEL, TEXT, 18, True)
        for n in range(1, 13):
            row, col = divmod(n - 1, 4)
            on = n in have
            d.box(x + col * 1.12, 1.9 + row * 1.0, 1.05, 0.9, str(n), (WARN if n == newest else ACCENT) if on else DIM,
                  INK if on else MUTED, 24, True, shape=RECT)

    steps = [(set(), None, "The page is one block of data.")]
    steps += [(set(order[:i]), order[i - 1], f"Piece {order[i - 1]} arrives. Its number says where it goes.")
              for i in range(1, 13)]
    for have, newest, note in steps:
        d.new(title, note)
        grid(0.6, set(range(1, 13)), newest, "Sender: cut into 12")
        grid(8.3, have, newest, "Receiver: rebuild")
        d.arrow(5.3, 3.3, 8.0, 3.3, ACCENT, 3)
        if newest:
            d.dot(6.65, 3.3, str(newest), WARN, 0.6, size=18)


def network(d, title, caps):
    src, dst = "192.168.1.18", "203.0.113.9"
    spots = [2.3, 3.6, 4.9, 6.2, 7.5, 8.8]
    for i, x in enumerate(spots):
        d.new(title, ["The segment gets two IP addresses and becomes a packet.", "The packet leaves your computer.",
                      "It reaches the Internet.", "Routers read only the destination address.",
                      "Each router picks the next step.", "The server sees its own address and keeps the packet."][i])
        two_ends(d, "PC", "Web server", src, dst)
        d.box(5.2, 2.2, 2.9, 1.8, "Internet\n(routers)", DIM, TEXT, 22, True, shape=OVAL)
        d.arrow(3.3, 3.1, 5.15, 3.1, LINE, 3, head=False)
        d.arrow(8.15, 3.1, 10.05, 3.1, LINE, 3, head=False)
        d.box(x, 4.75, 2.4, 1.15, f"from {src}\nto {dst}", WARN, INK, 14, True)
        d.arrow(x + 1.2, 4.72, x + 1.2, 4.2, WARN, 2.5)


def datalink(d, title, caps):
    frames = [(3.0, 0, "Laptop A writes both MAC addresses on the frame."), (4.4, 0, "The frame travels to the switch."),
              (5.9, 1, "The switch looks up the destination in its CAM table."),
              (5.9, 2, "It finds that B is on port 2."), (8.2, 2, "The frame leaves port 2 only."),
              (9.2, 2, "Laptop B receives it. Laptop C never sees it.")]
    for x, lit, note in frames:
        d.new(title, note)
        two_ends(d, "Laptop A\nMAC aa:aa", "Laptop B\nMAC bb:bb")
        d.box(5.3, 2.55, 2.75, 1.1, "Switch", ACCENT, INK, 22, True)
        d.box(5.3, 1.15, 2.75, 0.55, "Laptop C  MAC cc:cc", PANEL, MUTED, 14)
        d.arrow(6.67, 1.75, 6.67, 2.5, LINE, 2, head=False)
        d.arrow(3.3, 3.1, 5.25, 3.1, LINE, 3, head=False)
        d.arrow(8.1, 3.1, 10.05, 3.1, LINE, 3, head=False)
        for i, row in enumerate(["CAM table:  MAC  ->  port", "aa:aa  ->  1", "bb:bb  ->  2", "cc:cc  ->  3"]):
            d.box(4.6, 4.05 + i * 0.47, 4.15, 0.43, row, WARN if (i == 2 and lit == 2) else (DIM if i == 0 else PANEL),
                  INK if (i == 2 and lit == 2) else TEXT, 15, i == 0, shape=RECT)
        d.box(x - 0.55, 2.0, 1.7, 0.5, "to bb:bb", WARN, INK, 14, True)


def sublayers(d, title, caps):
    notes = ["Layer 2 has two halves.", "The upper half, LLC, faces layer 3. It looks after errors and flow.",
             "The lower half, MAC, faces layer 1. It looks after addresses and access to the medium."]
    for k in range(3):
        d.new(title, notes[k])
        d.box(4.4, 1.15, 4.5, 0.75, "3  Network", LAYER[3], INK, 20, True)
        d.box(1.0, 2.3, 2.8, 2.4, "2  Data link", LAYER[2], INK, 24, True)
        if k >= 1:
            d.box(4.4, 2.3, 4.5, 1.15, "LLC: Logical Link Control", DIM, TEXT, 20, True, line=ACCENT)
        if k >= 2:
            d.box(4.4, 3.55, 4.5, 1.15, "MAC: Media Access Control", DIM, TEXT, 20, True, line=ACCENT)
        d.box(4.4, 5.05, 4.5, 0.75, "1  Physical", LAYER[1], INK, 20, True)


def encapsulation(d, title, caps):
    heads = [("Segment header", 4), ("Packet header", 3), ("Frame header", 2)]

    def parcel(y, count, trailer, x=4.0):
        cells = [(t, LAYER[n]) for t, n in reversed(heads[:count])] + [("Data", TEXT)]
        if trailer:
            cells.append(("Trailer", LAYER[2]))
        w = 1.75
        start = x + (8.75 - w * len(cells)) / 2
        for i, (t, colour) in enumerate(cells):
            d.box(start + i * w, y, w - 0.05, 0.75, t, colour, INK, 15, True, shape=RECT)

    steps = [(7, 0, False, "S", "The browser makes the data at the top three layers."),
             (4, 1, False, "S", "Layer 4 adds the segment header: source and destination port."),
             (3, 2, False, "S", "Layer 3 adds the packet header: source and destination IP address."),
             (2, 3, True, "S", "Layer 2 adds a frame header in front and a trailer behind."),
             (1, 3, True, "S", "Layer 1 turns the whole frame into bits."),
             (1, 3, True, "W", "The bits cross the cable."),
             (1, 3, True, "R", "The receiver gathers the bits."),
             (2, 3, True, "R", "Layer 2 reads its header."),
             (3, 2, False, "R", "Layer 2 removed the frame header and trailer. Layer 3 reads the IP header."),
             (4, 1, False, "R", "Layer 3 removed its header. Layer 4 reads the port."),
             (7, 0, False, "R", "Only the data is left, exactly as it was sent.")]
    rows = {7: 1.2, 4: 2.2, 3: 3.15, 2: 4.1, 1: 5.05}
    for layer, count, trailer, side, note in steps:
        d.new(title, note)
        d.text(0.45, 0.98, 3.2, 0.3, "Receiver" if side == "R" else "Sender", 15, GOOD if side == "R" else ACCENT, True)
        for n, y in rows.items():
            on = n == layer
            d.box(0.45, y + 0.05, 3.2, 0.75, "7, 6, 5  Data" if n == 7 else f"{n}  {NAMES[n]}",
                  LAYER[n] if on else PANEL, INK if on else MUTED, 17, on, shape=RECT)
        if side == "W":
            d.arrow(4.2, 5.75, 12.6, 5.75, WARN, 3)
            d.box(6.0, 5.0, 5.0, 0.6, "1 0 1 1 0 0 1 0 1 1", DIM, WARN, 22, True)
        elif layer == 1:
            d.box(4.6, rows[1] + 0.05, 7.6, 0.75, "1 0 1 1 0 0 1 0 1 1 0 1", DIM, WARN, 22, True)
        else:
            parcel(rows[layer] + 0.05, count, trailer)


def low(layer):
    """Height of the path line: under the words of a layer box, never through them."""
    return 1.2 + (7 - layer) * 0.61 + 0.54


def path(d, title, caps, marked=False):
    devices = [("PC", 7), ("Switch 1", 2), ("Router", 3), ("Switch 2", 2), ("Web server", 7)]
    route = [(0, 7, "The browser asks for the page at layer 7."), (0, 4, "Going down: a transport header with the port."),
             (0, 3, "A packet header with the IP addresses."), (0, 2, "A frame header with MAC addresses."),
             (0, 1, "The bits leave the PC."), (1, 1, "Switch 1 receives the bits."),
             (1, 2, "It climbs only to layer 2 and reads the MAC addresses."), (1, 1, "Back down to the cable."),
             (2, 1, "The router receives the bits."), (2, 2, "It removes the old frame."),
             (2, 3, "It reads the destination IP address and lowers the TTL."),
             (2, 2, "It builds a ==new frame==. The MAC addresses change."), (2, 1, "Out onto the second network."),
             (3, 1, "Switch 2 receives the bits."), (3, 2, "It reads the new MAC addresses."),
             (3, 1, "It sends the frame out of the server's port only."), (4, 1, "The server receives the bits."),
             (4, 2, "Frame header removed."), (4, 3, "Packet header removed."), (4, 4, "Segment header removed."),
             (4, 7, "Only the request is left. The server now answers, and it all happens again in reverse.")]
    trail = []
    for device, layer, note in route:
        d.new(title, note)
        trail.append((device, layer))
        for i, (name, top) in enumerate(devices):
            x = 0.45 + i * 2.55
            numbers = [n for n in (7, 6, 5, 4, 3, 2, 1) if n <= top]
            offset = (7 - len(numbers)) * 0.61
            stack(d, x, 1.2 + offset, 2.0, 0.61, active=(layer,) if i == device else (), numbers=numbers)
            d.box(x, 5.55, 2.0, 0.45, name, DIM if i == device else PANEL, TEXT, 16, True)
        for a, b in zip(trail, trail[1:]):
            (i, n), (j, m) = a, b
            d.arrow(2.5 + i * 2.55, low(n), 2.5 + j * 2.55, low(m), WARN, 1.75, head=False)
        d.dot(2.5 + device * 2.55, low(layer), str(route.index((device, layer, note)) + 1) if marked else "",
              WARN, 0.3, size=11)


def path_marked(d, title, caps):
    marks = [(0, 7, "PC sends down its stack"), (1, 2, "Switch 1 reads MAC"), (2, 3, "Router reads IP"),
             (2, 2, "Router makes a new frame"), (3, 2, "Switch 2 reads MAC"), (4, 7, "Server unwraps everything")]
    devices = [("PC", 7), ("Switch 1", 2), ("Router", 3), ("Switch 2", 2), ("Web server", 7)]
    for k in range(len(marks)):
        d.new(title, f"Step {k + 1} of 6: {marks[k][2]}.")
        for i, (name, top) in enumerate(devices):
            x = 0.45 + i * 2.55
            numbers = [n for n in (7, 6, 5, 4, 3, 2, 1) if n <= top]
            stack(d, x, 1.2 + (7 - len(numbers)) * 0.61, 2.0, 0.61, active=(top,) if i == marks[k][0] else (),
                  numbers=numbers)
            d.box(x, 5.55, 2.0, 0.45, name, DIM if i == marks[k][0] else PANEL, TEXT, 16, True)
        for j, (device, layer, _) in enumerate(marks[:k + 1]):
            d.dot(2.5 + device * 2.55, 1.5 + (7 - layer) * 0.61, str(j + 1), WARN if j == k else ACCENT, 0.45)


SCENES = {f.__name__: f for f in (layer_chart, presentation_arrows, presentation, session, segments, network, datalink,
                                  sublayers, encapsulation, path, path_marked)}


def draw(d, name, title, captions, extra):
    if name not in SCENES:
        raise SystemExit(f"scenes.py has no animation for the course figure '{name}': add one (Rule 125)")
    SCENES[name](d, title, extra)
