#!/usr/bin/env python3
"""Story animation for note 0.20, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer before you press Next", [
        ("Three things?", "Secrecy, integrity, identity", "TLS gives all."),
        ("Why two kinds?", "Agree keys, then fast", "Slow once, fast after."),
        ("Forward secrecy?", "Old traffic safe", "Even if the key leaks."),
        ("Mutual TLS?", "Both show certificates", "Two-sided check.")], quiz=True)
    d.cards("Harder ones", [
        ("Trust how?", "Chain to a root", "Plus a name match."),
        ("SNI?", "Name in first message", "Picks certificate."),
        ("0-RTT risk?", "Replay", "Early data."),
        ("Authority does?", "Signs key to name", "Others trust it.")], quiz=True)
    d.end("A strong answer", ["Offer, certificate, check, secret, data.", "Say where you would end TLS and why.", "Mention expiry and renewal."],
          "In an outage, check the dates first.")


run(build)
