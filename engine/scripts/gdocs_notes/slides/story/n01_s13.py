#!/usr/bin/env python3
"""Story animation for note 0.1, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("What breaks and what you do", [
        ("Nobody listening", "report, retry later", "Your call is refused."),
        ("Other side silent", "stop after a limit", "Your call times out."),
        ("Path breaks midway", "check how much came", "You receive only part of the data."),
        ("Very slow network", "set a deadline", "Your user needs to see what is happening.")], quiz=True)
    d.chain("No timeout", [
        ("Database silent", "no reply", "Your database stops answering."),
        ("Call waits", "for ever", "A worker in your website waits for ever."),
        ("More wait", "workers fill up", "More requests arrive and they wait too."),
        ("Site frozen", "everyone stuck", "Your whole website freezes. A timeout would have stopped this.")])
    d.chain("Test from the nearest point out", [
        ("My address", "ipconfig", "First check that your own machine has an address."),
        ("My router", "ping router", "Then check that your router replies."),
        ("Far machine", "ping far", "Then check that a far machine replies."),
        ("The program", "is it listening?", "Last, check that the program on the other side is listening.")])
    d.end("Fail safely", ["Set a timeout on every call.", "Test the failing case too.", "Fix the nearest broken link first."], "A test passes only if the failure is handled.")


run(build)
