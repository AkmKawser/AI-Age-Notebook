#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("When it fails, react on purpose", [
        ("Connection refused", "Retry with backoff", "The server is down. Wait longer between tries."),
        ("Timeout", "Set a time limit", "The network is silent. Do not wait for ever."),
        ("Empty read", "Treat it as the end", "The other side closed. Do not loop on it."),
        ("Half a message", "Read until complete", "Count the length you expect.")])
    d.chain("A retry can pay twice", [
        ("You pay", "request", "Your app sends a payment."),
        ("Link breaks", "after arrival", "The server got it, but the reply is lost."),
        ("Retry", "same key", "You send again with the same request key."),
        ("Once", "no double charge", "The server sees the key and charges only once.")])
    d.chain("Mark where each message ends", [
        ("4 bytes", "the length", "You put the length first."),
        ("Message", "that many bytes", "Then the message itself."),
        ("Cut short?", "keep waiting", "If the bytes are not all there, you give out nothing."),
        ("Test", "one byte at a time", "Test with cut messages before you use a socket.")])
    d.end("Also close what you open", ["Use with blocks.", "Leaked sockets end in too many open files.", "Test the failing cases too."],
          "Match the symptom before you change anything.")


run(build)
