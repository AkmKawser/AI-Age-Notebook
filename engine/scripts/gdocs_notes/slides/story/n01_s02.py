#!/usr/bin/env python3
"""Story animation for note 0.1, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You post a letter to a friend", [
        ("Write address", "on the envelope", "You write your friend's address on the envelope."),
        ("Post office", "nearest point", "You hand the letter to the nearest post office."),
        ("Sorting centre", "picks next leg", "A sorting centre chooses where the letter goes next."),
        ("Friend", "letter arrives", "Your friend receives it. Nobody needed to know the whole road.")])
    d.cols("Letters and data", ("Post", "Network"), [
        ("Your laptop writes letters", "Your laptop makes packets", "Your laptop cuts a photo into small addressed pieces."),
        ("Post office", "Home router", "Your router takes each piece and passes it on."),
        ("Sorting centre", "Provider's routers", "Each router only picks the next step."),
        ("Shared van", "Shared cable", "Your message rides the same cable as your neighbour's video."),
        ("A letter can get lost", "A packet can get lost", "So the sender must notice the loss and send again.")])
    d.cols("Where the story stops being true", ("A letter", "A packet"), [
        ("Takes days", "Takes thousandths of a second", "Your packet crosses the world far faster than any letter."),
        ("Rarely copied", "Copied at every hop", "Each device on the way handles a copy, so you encrypt private data.")])
    d.end("The post office in one picture", ["You only need a path to the nearest helper.", "Helpers pass it on, step by step.", "Anyone in the middle can see unprotected data."],
          "You hand over the piece; the helpers do the rest.")


run(build)
