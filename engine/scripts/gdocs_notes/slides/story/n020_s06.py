#!/usr/bin/env python3
"""Story animation for note 0.20, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Where you decide about TLS", [
        ("Requirements", "Which data is private?", 2, "You first list private traffic."),
        ("High-level design", "Where does TLS end?", 3, "This is the main level: edge or service?"),
        ("Application", "Cookies marked secure?", 4, "You set cookies and headers."),
        ("Low-level design", "Which versions?", 5, "You set versions and timeouts.")])
    d.chain("Who can read it?", [
        ("Browser", "encrypted", "Your user's traffic is encrypted."),
        ("Load balancer", "can read", "Where TLS ends, requests are visible."),
        ("Inside", "plain or TLS?", "Encrypt again if the network is not fully trusted.")])
    d.end("Draw it on your picture", ["Mark each link encrypted or plain.", "A service mesh can add mTLS without code changes."],
          "Where TLS ends is a design decision.")


run(build)
