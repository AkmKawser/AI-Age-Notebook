#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Bigger services", [
        ("Several qualities", "One picture", "Forwarder picks."),
        ("Regions", "Join forwarders", "Connect nearby."),
        ("QUIC", "Newer transport", "Handles connections."),
        ("End to end", "Server blind", "Fewer features."),
        ("Mixing", "One sound stream", "Saves listener bandwidth.")], colour=ACCENT)
    d.chain("Why a mesh fails", [
        ("2 people", "1 upload", "Fine."),
        ("8 people", "7 uploads", "Heavy."),
        ("Groups", "need a server", "Mesh stops working.")])
    d.end("Phones bring duties", ["Emergency calls and caller identity have rules."],
          "Legal duties come with the phone network.")


run(build)
