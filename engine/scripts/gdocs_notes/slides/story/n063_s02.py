#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Ordering a book", [("Read the form","which shop, which book","The URL."),("Find the address","look it up","DNS."),("Call and check","the real shop","Connect and verify."),("Receive parcels","assemble and read","Response and render.")])
    d.cards("Two lessons", [("Wrong address book","parcels go astray","Nothing after it matters."),("Write it down","for next time","A browser caches."),("Many orders","at once","Browsers fetch many files.")])
    d.end("Where the picture stops", ["A browser does many jobs for many files","All at the same time"], "One wish starts a chain.")


run(build)
