#!/usr/bin/env python3
"""Story animation for note 0.6, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Neighbouring tools", [
        ("Webhook", "Server calls server", "No open line."),
        ("MQTT", "Devices, a broker", "Suits weak links."),
        ("WebRTC data", "Browser to browser", "Peer to peer."),
        ("Mobile push", "Through phone maker", "Works when app is closed.")], colour=ACCENT)
    d.chain("One app, two tools", [
        ("App open", "socket", "Live messages."),
        ("App closed", "push", "A socket cannot wake it."),
        ("You tap", "socket again", "Back to live.")])
    d.end("Choose by receiver", ["Voice and video are covered in note 0.6.4."],
          "Who is receiving, and is it running?")


run(build)
