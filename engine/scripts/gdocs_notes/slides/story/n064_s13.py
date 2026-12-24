#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Problems and reactions", [
        ("Signalling down", "Cannot start", "Reconnect with backoff."),
        ("No relay", "Never connects", "TURN on several ports."),
        ("Heavy loss", "Robotic voice", "Lower bitrate, keep audio."),
        ("Permission denied", "No sound", "Explain and retry."),
        ("Network change", "Silence", "Restart ICE.")], colour=ACCENT)
    d.code("Guard the gap filling", [
        'assert play([(2,"b"), (1,"a")]) == ["a","b"]',
        'assert play([(1,"a"), (3,"c")]) == ["a","-","c"]',
        'assert play([(7,"z")]) == ["z"]'], [
        (0, 0, "Order is restored."),
        (1, 1, "A gap is filled."),
        (2, 2, "One packet still plays.")])
    d.end("Test the hard paths", ["Mobile data and strict office networks.", "Offer voice alone as a fallback.", "Record where calls fail."],
          "The office test proves little.")


run(build)
