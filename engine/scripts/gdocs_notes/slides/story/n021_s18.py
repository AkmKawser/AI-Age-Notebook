#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("TCP's neighbours", [
        ("UDP", "No order, no repair", "UDP sends single datagrams and promises nothing."),
        ("QUIC", "Streams over UDP", "QUIC is reliable and encrypted."),
        ("TLS", "Encryption over TCP", "TLS runs on top and keeps data secret."),
        ("Socket", "How you use TCP", "Your program talks to TCP through a socket.")], colour=ACCENT)
    d.chain("How the web moved on", [
        ("HTTP keep-alive", "reuse", "Your browser reuses one connection."),
        ("HTTP/2", "many at once", "Many requests share one TCP connection."),
        ("One loss", "delays all", "One lost packet still delays every request."),
        ("HTTP/3", "uses QUIC", "So HTTP/3 changed the transport.")])
    d.end("Reuse saves twice", ["The TCP handshake.", "The TLS handshake that follows it."],
          "Each handshake you skip saves a round trip.")


run(build)
