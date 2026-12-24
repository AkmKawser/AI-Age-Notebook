#!/usr/bin/env python3
"""Story animation for note 0.18, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("You ask the information desk", ("You", "Desk"), [
        (0, "Number for Acme sales?", "You ask your local desk."),
        (1, "Not in my notebook", "Nobody asked recently, so it must search."),
        (0, "Please find it", "The desk does the walking for you."),
        (1, "It is 555-01, valid 1 hour", "It gives the number and writes it down.")])
    d.chain("How the desk finds it", [
        ("National index", "like the root", "It asks which region handles the name."),
        ("Region", "like .com", "The region points to the company's office."),
        ("Company", "owns the number", "The company gives the exact number."),
        ("Notebook", "kept a while", "The next caller is answered at once.")])
    d.end("Where the story stops", ["A DNS answer sits in millions of caches.", "Nobody can call those copies back."],
          "Each level knows only the next level down.")


run(build)
