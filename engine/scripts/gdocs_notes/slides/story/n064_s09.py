#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("A video visit to a doctor", ("Patient", "Doctor"), [
        (0, "join the room", "Through the signalling server."),
        (1, "offer and answer", "They pass through it."),
        (0, "direct check fails", "Mobile network hides you."),
        (1, "relay selected", "The call connects."),
        (0, "weak signal", "Picture softens, voice continues.")])
    d.end("What made it work", ["The relay was not optional.", "Voice is protected before video.", "Quality adjusted itself."],
          "Words matter most.")


run(build)
