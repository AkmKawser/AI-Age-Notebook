#!/usr/bin/env python3
"""Story animation for note 0.1, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Where to read more", [
        ("Tanenbaum", "Computer Networks", "Uses, hardware and shapes."),
        ("Kurose and Ross", "A Top-Down Approach", "Hosts, packets and delay."),
        ("RFC 1122", "what a host is", "The official rules for Internet hosts."),
        ("RFC 1983", "Internet glossary", "The official definitions used in this note.")])
    d.cards("History sources", [
        ("Baran, 1964", "message blocks", "The idea behind packets."),
        ("Metcalfe, 1976", "Ethernet", "The local network paper."),
        ("RFC 801", "move to TCP/IP", "The 1983 switch plan."),
        ("Internet Society", "brief history", "ARPANET and the Web.")])


run(build)
