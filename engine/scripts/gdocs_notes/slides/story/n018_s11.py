#!/usr/bin/env python3
"""Story animation for note 0.18, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Inside your resolver", [
        ("Cache?", "name + type", "It looks for a stored answer."),
        ("Ask", "random id, port", "If none, it asks with a random number and port."),
        ("Check", "reply matches?", "It checks that the reply fits the question."),
        ("Keep", "with a timer", "Then it stores the answer.")])
    d.cards("Also in there", [
        ("Popular name", "Refreshed early", "It can renew before the timer ends."),
        ("Missing name", "Cached too", "The SOA record says for how long."),
        ("Where you are", "Part of your address", "A resolver may pass it on for a nearer answer.")])
    d.cols("A long TTL or a short one", ("Long", "Short"), [
        ("Less load", "Changes show sooner", "Neither is right everywhere."),
        ("Slow to change", "More lookups", "You trade speed of change for load.")])
    d.end("Check before you keep", ["A fake reply must not be cached.", "GeoDNS often sees the resolver, not you."],
          "That is why two users in one office can get different answers.")


run(build)
