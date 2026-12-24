#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("What people think, what is true", ("You think", "In fact"), [
        ("SFTP is FTP with TLS", "It runs inside SSH", "The names mislead."),
        ("HTTP keeps login", "Cookies or tokens do", "Each request stands alone."),
        ("HTTP/2 is a new web", "Same meanings", "Only the wire format changed."),
        ("Sent means delivered", "Mail may bounce", "Check the outcome.")])
    d.chain("Your order email", [
        ("Leaves you", "accepted", "Your server accepts the mail."),
        ("Their server", "refuses", "The receiver rejects it."),
        ("Bounce", "only clue", "Only the bounce tells you.")])
    d.end("Say which step worked", ["Clocks drift, so NTP is not optional.", "Check the result, not just the handoff."],
          "Name the part of the chain that failed.")


run(build)
