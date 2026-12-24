#!/usr/bin/env python3
"""Story animation for note 0.4, section 9. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You tap a news app on your phone", [
        ("HTTP", "ask", "You tap the app. It asks the news server for the front page."),
        ("TLS", "lock", "Your phone locks the request, so others on the radio cannot read it."),
        ("TCP", "number", "Your phone cuts it into segments and numbers them."),
        ("IP", "address", "It writes the news server's IP address on each piece."),
        ("Wi-Fi", "radio", "It sends radio frames to your home router, which passes them on.")])
    d.cols("You walk out of the house", ("On Wi-Fi", "On mobile data"), [
        ("Same news app", "Same news app", "You leave home and keep reading. You change nothing in the app."),
        ("Same HTTP, TLS, TCP, IP", "Same HTTP, TLS, TCP, IP", "Your phone keeps using the same upper layers."),
        ("Radio to your router", "Radio to a phone tower", "Only the bottom layers change.")])
    d.end("Section 9 in one picture", ["One tap uses all the layers.", "Lower layers stay hidden from the app.",
          "Routers read addresses, not your content."], "This walk is typical and simplified. Real companies keep details private.")


run(build)
