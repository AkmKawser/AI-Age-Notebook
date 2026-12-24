#!/usr/bin/env python3
"""Story animation for note 0.1, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Networks by size", [
        ("PAN", "your watch and phone", "Your watch talks to your phone."),
        ("LAN", "home or office", "Your home devices talk to each other."),
        ("MAN", "a city", "A city-wide network covers many buildings."),
        ("WAN", "countries", "A wide area network joins cities and countries.")])
    d.cols("Delay has a floor", ("Distance", "Fastest round trip"), [
        ("200 km in glass", "about 2 ms", "Light in fibre covers about 200 km in one millisecond."),
        ("8,000 km", "about 80 ms", "No faster computer can beat this. So you put copies near users (a CDN).")])
    d.cols("Two ways to share a path", ("Circuit switching", "Packet switching"), [
        ("One path reserved for you", "Everyone shares, piece by piece", "An old phone call reserved a whole path."),
        ("Idle when you pause", "Fits bursts of traffic", "Computers send in bursts, so networks chose packets.")])
    d.cols("Two shapes", ("Star", "Mesh"), [
        ("All wired to one box", "Every pair wired", "Your home is a star. Main routers form a partial mesh.")])
    d.end("Remember", ["Distance sets the delay.", "Bandwidth and latency limit different work.", "Real networks mix star and mesh."], "A wider pipe does not fix a hundred small requests in a row.")


run(build)
