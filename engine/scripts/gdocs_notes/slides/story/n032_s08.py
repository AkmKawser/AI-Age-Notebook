#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Loading a page with HTTP/1.1", ("Browser", "Server"), [
        (0, "file 1?", "You ask for one file."),
        (1, "file 1", "You wait for it."),
        (0, "file 2?", "Only then you ask for the next."),
        (1, "file 2", "A slow one holds the others up.")])
    d.seq("The same page with HTTP/2", ("Browser", "Server"), [
        (0, "1, 2, 3 together", "You ask for all at once."),
        (1, "piece of 2", "Replies come in pieces."),
        (1, "piece of 1", "Each piece carries its stream number."),
        (1, "rest of 3 and 2", "A slow one does not block the rest.")])
    d.cols("What is still blocked", ("HTTP/2", "HTTP/3"), [
        ("One TCP connection", "Runs on QUIC", "The transport changed."),
        ("A lost packet pauses all", "Only that stream waits", "Loss matters most on mobile.")])
    d.end("Measure before you decide", ["HTTP/2 removes HTTP queueing.", "It does not remove TCP's own."],
          "Streams share one pipe.")


run(build)
