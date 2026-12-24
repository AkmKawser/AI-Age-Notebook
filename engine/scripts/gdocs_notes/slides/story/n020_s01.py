#!/usr/bin/env python3
"""Story animation for note 0.20, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your password crosses strangers' machines", [
        ("You", "type a password", "You log in on cafe Wi-Fi."),
        ("Router", "can read", "A plain page travels as readable text."),
        ("Carrier", "can change", "Someone can add an advert or a false account number."),
        ("Site?", "who is it", "You cannot tell who is at the other end.")])
    d.cards("Three jobs", [
        ("Hide", "Secrecy", "Nobody on the way can read it."),
        ("Detect", "Integrity", "A change is noticed."),
        ("Prove", "Identity", "You know who is at the other end.")], colour=ACCENT)
    d.end("TLS does all three", ["HTTPS is HTTP carried inside TLS.", "The server must prove its name first.", "Never switch checking off."],
          "Without it, an expired certificate can take you offline.")


run(build)
