#!/usr/bin/env python3
"""Story animation for note 0.4, section 17. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Catch the beginner's mistake", [
        ("OSI runs the Internet", "No: TCP/IP does", "You learn OSI first, but your computer runs TCP/IP."),
        ("Routers read web addresses", "No: IP headers", "Your router normally looks only at IP."),
        ("MAC goes end to end", "No: each hop", "Each router writes new MAC addresses on your frame."),
        ("Chrome is layer 7", "No: HTTP is", "Chrome is your program. HTTP is in the layer."),
        ("Window sets segment size", "No: MSS does", "The window limits the bytes you have not had confirmed."),
        ("Ethernet repairs frames", "No: it drops them", "TCP on your computer sends the data again."),
        ("Lock icon hides all", "No: IPs show", "Others can still see which address you visit."),
        ("UDP has no checksum", "It has one", "Only over IPv4 may your sender leave it out."),
        ("A port is a socket hole", "No: a number", "A port is just a number in your header."),
        ("TCP sends messages", "No: a byte stream", "TCP may split or join what you send."),
        ("Checksum means secure", "No: accidents only", "An attacker can change bytes and redo the sum.")], quiz=True)
    d.seq("You expect one message. TCP disagrees", ("Your program", "Server"), [
        (0, "send HELLO", "You send HELLO with one call."),
        (0, "send WORLD", "You send WORLD with a second call."),
        (0, "arrives: HELLOWOR", "The server's first read may return both, cut anywhere."),
        (0, "arrives: LD", "The rest comes in a later read."),
        (1, "fix: mark each end", "You add a length or a separator, and the server keeps reading.")])
    d.end("Section 17 in one picture", ["Tie each layer to a real fault.", "Ask which header a part reads.",
          "Mark where your own messages end."], "Write the layer beside every box in your own diagrams.")


run(build)
