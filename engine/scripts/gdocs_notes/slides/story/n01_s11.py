#!/usr/bin/env python3
"""Story animation for note 0.1, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("One line of code starts a line of work", [
        ("Your program", "writes bytes into a socket", 7, "You write to a socket, almost like writing to a file."),
        ("Operating system", "cuts into pieces", 5, "The operating system copies the bytes and cuts them up."),
        ("Headers", "address and number", 4, "It labels every piece with sender, receiver and position."),
        ("Driver and card", "send signals", 2, "The driver hands each piece to the card, which sends it.")])
    d.chain("A 3 MB photo", [
        ("3 MB photo", "your upload", "You upload a photo."),
        ("About 1500 bytes", "per frame", "One Ethernet frame holds about 1500 bytes."),
        ("About 2000", "pieces", "So your photo leaves as about two thousand pieces.")])
    d.cards("What can run out first", [
        ("Sockets", "too many talks", "A busy server can run out of sockets."),
        ("Memory", "too much waiting data", "It can run out of memory."),
        ("Bandwidth", "the pipe is full", "Its link can fill up while the processor sits idle.")])
    d.end("You write, the layers work", ["Socket is the door.", "The system does the packet work.", "Watch packets only on networks you may inspect."], "A tool such as Wireshark lets you see the pieces.")


run(build)
