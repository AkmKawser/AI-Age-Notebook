#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Two offices pass a list of figures", ("You", "Other office"), [
        (0, "Can you hear me?", "You call the other office."),
        (1, "Yes. Can you hear me?", "They answer and ask the same."),
        (0, "Yes, I hear you", "Now both directions are proven."),
        (0, "Line 1, line 2", "You read the figures in numbered lines."),
        (1, "Got up to line 2", "They repeat the last number they received.")])
    d.chain("A cough on the line", [
        ("Line 3", "you read it", "You read line 3."),
        ("Cough", "not heard", "A cough covers it."),
        ("Silence", "no repeat back", "They never confirm line 3."),
        ("Line 3 again", "only that one", "You read line 3 again, not the whole list.")])
    d.cols("Where the story stops being true", ("Phone call", "TCP"), [
        ("Counts lines", "Counts bytes", "TCP numbers every byte, not every line."),
        ("You hear where a line ends", "No message ends", "The other side cannot see where your message stops.")])
    d.end("Goodbye has two halves", ["Each side says goodbye by itself.", "One may finish while the other still talks."],
          "Confirm both ways before you start, and close both ways at the end.")


run(build)
