#!/usr/bin/env python3
"""Story animation for note 0.4, section 8. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.wrap("Your PC asks a far server for a page", "GET /", [
        ("TCP", "which program?", 4, "Your PC adds a segment header with the ports."),
        ("IP", "which computer?", 3, "Your PC adds a packet header with both IP addresses."),
        ("Frame", "next device?", 2, "Your PC adds a frame header for the router and a check at the end.")],
        "Your browser asks for the page.", tail="check")
    stops = [("PC", 7), ("Switch", 2), ("Router", 3), ("Switch", 2), ("Web server", 7)]
    colours = {1: LAYER[1], 2: LAYER[2], 3: LAYER[3], 4: LAYER[4], 5: LAYER[5], 6: LAYER[6], 7: LAYER[7]}
    captions = ["Your PC wraps the request through all seven layers and sends bits.",
                "Switch 1 reads only the MAC address and passes the frame to the router.",
                "The router reads the IP address, lowers the hop limit and builds a new frame.",
                "Switch 2 reads the new MAC address and sends the frame to the server.",
                "The web server removes every label and reads your request."]
    for n in range(5):
        d.slide("How high does each device look?", captions[n])
        for i, (name, top) in enumerate(stops):
            x = 0.8 + i * 2.5
            for level in range(1, top + 1):
                lit = i <= n
                d.box(x, 4.75 - (level - 1) * 0.52, 1.7, 0.46, str(level), colours[level] if lit else PANEL,
                      INK if lit else MUTED, 15, True)
            d.box(x - 0.2, 5.35, 2.1, 0.6, name, DIM, TEXT, 17, True, WARN if i == n else LINE)
    d.cols("Which addresses change on the way?", ("IP addresses", "MAC addresses"), [
        ("From your PC to the server", "From your PC to the router", "On the first hop, the frame names your router and the packet names the server."),
        ("Stay the same", "New at every router", "Each router writes a new frame, but keeps the IP addresses."),
        ("Home router may translate", "Never leave the local link", "Your home router usually swaps your private IP for a public one.")])
    d.seq("Counting bytes between you and a server", ("Your computer", "Server"), [
        (0, "seq 1000, 100 bytes", "You send 100 bytes, numbered from 1000."),
        (1, "ack 1100", "The server answers: send byte 1100 next."),
        (1, "seq 7000, 500 bytes", "The server sends you 500 bytes, numbered from 7000."),
        (0, "ack 7500", "Your computer answers: send byte 7500 next."),
        (1, "no ack? send again", "If no ack comes, a timer runs out and the server sends the bytes again.")])
    d.end("Section 8 in one picture", ["Your PC wraps on the way down.", "Devices in the middle read little.",
          "The server unwraps on the way up."], "An ack names the next byte wanted.")


run(build)
