#!/usr/bin/env python3
"""Story animation for note 0.1, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Stage 1: two computers", [
        ("Computer A", "one socket", "You have computer A."),
        ("Computer B", "one socket", "You join it to computer B with one cable. They can talk."),
        ("Computer C", "no free socket", "You buy a third computer, and there is no socket left.")])
    d.cols("Wire every pair?", ("Computers", "Cables needed"), [
        ("2", "1", "Two computers need one cable."),
        ("4", "6", "Four computers already need six."),
        ("10", "45", "Ten computers need forty-five. You cannot keep adding wires.")])
    d.chain("Stage 2: add a switch", [
        ("Switch", "shared middle", "You put a switch in the middle."),
        ("One cable each", "4 devices, 4 cables", "Each device now needs only one cable to the switch."),
        ("Sends to one", "only the right socket", "The switch passes your data only to the socket that needs it.")])
    d.chain("Stage 3: add a router", [
        ("Your home", "a LAN", "Your home network works. A company in another town is out of reach."),
        ("Router", "the door", "You send data to your router, the door of your network."),
        ("Providers", "long distance", "Providers carry it across the country."),
        ("Company", "another LAN", "The company's router delivers it to their server.")])
    d.end("One new part per problem", ["Cable: joins two machines.", "Switch: joins many machines.", "Router: joins many networks."],
          "The Internet is many networks that agreed to forward for each other.")


run(build)
