#!/usr/bin/env python3
"""Story animation for note 0.6, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer before Next", [
        ("Users on two servers?", "Shared channel", "Publish and subscribe."),
        ("Why events for AI answers?", "One way, plain HTTP", "Simple."),
        ("Idle line alive?", "Heartbeat", "Shorter than shortest timeout."),
        ("Offline users?", "Store, resume by number", "Nothing lost.")], quiz=True)
    d.cards("And restarts", [
        ("What on restart?", "Drain and jitter", "Gentle return."),
        ("Order promised?", "Within one conversation", "Ignore copies.")], quiz=True)
    d.end("A strong answer names the state", ["Which server holds the socket?", "How do others find it?", "Say what you measure first."],
          "Delivery delay and reconnect rate.")


run(build)
