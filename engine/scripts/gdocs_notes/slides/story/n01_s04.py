#!/usr/bin/env python3
"""Story animation for note 0.1, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Three things make a network", [
        ("Devices", "phone, server", "You need machines that send and receive."),
        ("Paths", "copper, glass, radio", "You need something that carries the signal between them."),
        ("Rules", "protocols", "Both sides must follow the same rules, or they only hear noise.")])
    d.cols("Take one away", ("Missing", "What you get"), [
        ("No path", "Separate islands", "Your two computers cannot reach each other."),
        ("No devices", "An unused cable", "A cable alone sends nothing."),
        ("No rules", "Noise", "Two radios talk at once and garble each other.")])
    d.chain("Big data travels in packets", [
        ("Big file", "your video", "You upload a video."),
        ("Cut up", "small packets", "Your computer cuts it into packets and addresses each one."),
        ("Share path", "others fit between", "Other people's packets travel between yours."),
        ("Lost one?", "resend only it", "If one packet is lost, your computer sends only that one again."),
        ("Rebuilt", "at the other end", "The receiver puts the pieces back in order.")])
    d.cols("Two numbers for quality", ("Latency", "Bandwidth"), [
        ("How long one piece takes", "How much fits each second", "Think of a road: its length, and its number of lanes."),
        ("Long road, slow reply", "Wide road, big downloads", "A fast download speed does not promise a quick reply.")])
    d.end("A network is", ["Devices", "Paths", "Rules (protocols)"], "It is not the Internet or the Web: one cable between two computers is already a network.")


run(build)
