#!/usr/bin/env python3
"""Story animation for note 0.4, section 6. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("You are designing a shop website", [
        ("Requirements", "Must every byte of an order arrive?", 7, "First you ask what shoppers must be able to do."),
        ("High-level design", "Layer 4 or layer 7 balancer?", 4, "Then you pick which layer each part works at."),
        ("App architecture", "HTTP or WebSocket?", 3, "Then you choose the words your programs exchange."),
        ("Low-level design", "Sockets, timeouts, buffers", 2, "Last, you decide what your code does when data is slow or short.")])
    d.cols("A balancer shares out your shoppers", ("Layer 4 balancer", "Layer 7 balancer"), [
        ("Reads address and port", "Reads the request itself", "A shopper asks for /images. What can each balancer see?"),
        ("Cannot see /images", "Sends /images to one group", "Only the layer 7 balancer can choose by the page path."),
        ("Little work: fast", "More work per request", "The higher a part looks, the more work it does for each shopper.")])
    d.chain("Encryption hides the upper layers", [
        ("Your browser", "locks the request", "Your browser encrypts the request."),
        ("Middle device", "sees addresses", "A device in the middle still reads the addresses and ports."),
        ("Middle device", "not the path", "It cannot read the path, so it cannot route by it."),
        ("Server side", "unlocks", "The part that holds the key unlocks the request and can then route it.")])
    d.end("Section 6 in one picture", ["Name the layer each part works at.", "Layer 4 sees address and port.",
          "Layer 7 sees the request."], "The layer you work at decides what you can control.")


run(build)
