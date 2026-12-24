#!/usr/bin/env python3
"""Story animation for note 0.1, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Follow your message through the parts", [
        ("Host", "your laptop", "Your laptop creates the message."),
        ("Network card", "bits to signals", "Its network card turns the bits into signals."),
        ("Cable or radio", "carries signals", "The cable or radio carries them."),
        ("Switch", "inside one network", "A switch passes them to the right socket."),
        ("Router", "between networks", "A router sends them out to another network.")])
    d.cards("If this part dies", [
        ("End host", "one user is gone", "Your laptop fails: only you are affected."),
        ("Network card", "that host is cut off", "The card fails: your machine cannot speak."),
        ("Switch", "all its devices lose contact", "The switch fails: everyone plugged in goes quiet."),
        ("Router", "the office loses the outside", "The router fails: the whole office is cut off.")], quiz=True)
    d.cols("Cables as devices grow", ("Mesh: every pair", "Star: one switch"), [
        ("2 devices: 1", "2 devices: 2", "At two devices there is little difference."),
        ("10 devices: 45", "10 devices: 10", "At ten devices the mesh is far bigger."),
        ("100 devices: 4950", "100 devices: 100", "So you add a middle point, and then you protect it.")])
    d.end("Read the failure column", ["Shared parts hurt the most.", "A middle point saves cables.", "The middle point needs a spare."],
          "The designer asks who is hurt when each part fails.")


run(build)
