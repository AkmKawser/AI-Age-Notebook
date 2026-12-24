#!/usr/bin/env python3
"""Story animation for note 0.1, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("You think... but in truth", [
        ("Network = Internet", "two computers count", "You join two laptops: that is a network."),
        ("It is reliable", "packets get lost", "Your code must expect a lost reply."),
        ("Calls are instant", "far calls take time", "A far server takes many milliseconds."),
        ("More speed fixes all", "delay is separate", "A bigger pipe does not shorten the road.")], quiz=True)
    d.cards("Two more", [
        ("Server is a big box", "server is a role", "Your laptop can be a server."),
        ("Wi-Fi = Internet", "Wi-Fi is the local link", "Wi-Fi only reaches your router.")], quiz=True)
    d.chain("The expensive one", [
        ("You pay", "tap Pay", "You tap Pay."),
        ("Reply lost", "no answer", "The bank charges you, but the reply is lost."),
        ("App retries", "sends again", "The app sends the payment again."),
        ("Charged twice", "bad code", "Code that never expected a lost reply charges you twice.")])
    d.end("Ask about every arrow", ["What if it is slow?", "What if it never answers?"], "Your laptop hides delay and failure from you.")


run(build)
