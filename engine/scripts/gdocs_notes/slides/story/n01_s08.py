#!/usr/bin/env python3
"""Story animation for note 0.1, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your message, step by step", [
        ("1 Program", "makes data", "Your chat app hands the words to the operating system."),
        ("2 Card", "makes signals", "Your network card turns them into radio waves or pulses."),
        ("3 Path", "hop by hop", "Switches and routers pass them on, one hop at a time."),
        ("4 Arrive", "back to data", "The receiving card turns signals into data for the waiting program.")])
    d.seq("A reply makes a round trip", ("Your phone", "Server"), [
        (0, "request", "Your phone sends a request to the server."),
        (1, "reply", "The server sends the reply back the same way."),
        (0, "so delay = there + back", "The delay you feel is both journeys added together.")])
    d.stack("Each layer trusts the one below", [
        ("Your program", "writes words, not signals", 7, "Your program only writes the message."),
        ("Operating system", "cuts and addresses", 5, "The operating system cuts it up and addresses it."),
        ("Network card", "sends signals", 3, "The card sends signals."),
        ("Cable or radio", "carries them", 1, "The path carries them. You can swap it without changing your program.")])
    d.end("Software asks, hardware carries", ["Program creates.", "Card sends.", "Path carries.", "Card receives, program reads."], "Four steps, then the reply does them again.")


run(build)
