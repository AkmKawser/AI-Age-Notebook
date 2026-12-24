#!/usr/bin/env python3
"""Story animation for note 0.4, section 22. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Want to check a claim? Go here", [
        ("The big picture", "Tanenbaum; Kurose", "You read a textbook chapter for the whole map [1] [2]."),
        ("Internet's own layers", "RFC 1122", "You read what an Internet computer must do [3]."),
        ("TCP, IP, UDP", "RFC 9293, 791, 768", "You read the exact rules of each protocol [4] [5] [9]."),
        ("The OSI model", "ISO 7498, X.200", "You read the official layer definitions [6] [13]."),
        ("QUIC", "RFC 9000", "You read how QUIC works over UDP [7]."),
        ("First design", "Cerf and Kahn, 1974", "You read how joining networks began [8]."),
        ("The course", "Udemy, section 7", "You watch the OSI lessons the note drew from [10]."),
        ("Short definitions", "RFC 1983, 1208", "You look up one word quickly [11] [12].")])


run(build)
