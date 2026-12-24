#!/usr/bin/env python3
"""Story animation for note 0.4, section 14. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.wrap("You work from home through a VPN", "data", [
        ("TCP", "program?", 4, "Your computer adds TCP to your data."),
        ("IP", "office PC", 3, "It adds the inner IP header with the office computer's address."),
        ("VPN", "lock it", 6, "Your VPN program locks the whole packet and adds its own header."),
        ("IP", "VPN server", 3, "It adds an outer IP header that the public Internet can read.")],
        "You open a file on your office computer.")
    d.chain("Each wrapper takes space", [
        ("Packet limit", "MTU", "A link carries only a limited packet size."),
        ("More labels", "less data", "Each new wrapper leaves you less room."),
        ("Too big", "stalls", "Big transfers may hang while small requests work."),
        ("Suspect", "the tunnel", "When you see that, check the tunnel size first.")])
    d.cards("Where the neat model bends", [
        ("TLS", "Between app and TCP", "TLS fits no floor neatly. Ask what it protects."),
        ("QUIC, in HTTP/3", "Runs over UDP", "QUIC does its own resending and encryption."),
        ("Flow log", "Addresses and ports", "Your flow log shows only addresses and ports."),
        ("Proxy log", "Paths and status", "Your proxy log shows which page was asked for.")])
    d.end("Section 14 in one picture", ["Tunnels put a packet inside a packet.", "More wrapping leaves less room.",
          "Know what each tool can see."], "You keep captures private and delete them when the work is done.")


run(build)
