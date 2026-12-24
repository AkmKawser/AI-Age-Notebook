#!/usr/bin/env python3
"""Story animation for note 0.4, section 19. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("You must pick: what do you pay?", [
        ("Strict layers", "Easy change, extra copies", "You change and test easily, but pay with headers and copies."),
        ("Shortcuts", "Speed, harder change", "You gain speed, and your code gets harder to change."),
        ("Layer 4 balancer", "Fast, blind to requests", "You spread connections fast, without reading them."),
        ("Layer 7 balancer", "Smart, more work", "You route by path or user, and must decrypt the traffic.")])
    d.cards("Which transport for your feature?", [
        ("Bank transfer", "TCP", "You need every byte in order, and accept the delay."),
        ("Live game position", "UDP", "You want the newest value and handle loss yourself."),
        ("Many streams at once", "QUIC", "Your streams do not block each other, at more processing cost.")], quiz=True)
    d.chain("How to decide", [
        ("Need", "what must work?", "You write down what the feature needs."),
        ("Simplest layer", "enough?", "You start with the simplest layer that can decide."),
        ("TCP by default", "unless it hurts", "You keep TCP unless you can say why its promises hurt."),
        ("Measure", "then switch", "You write the reason down and measure before you switch.")])


run(build)
