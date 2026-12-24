#!/usr/bin/env python3
"""Story animation for note 0.23, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your one server is full", [("Users","thousands","Your app is popular and requests keep coming."),("One server","busy","One machine can answer only so many a second."),("Queue","growing","New requests wait, then time out.")])
    d.chain("Add a door in front", [("User","one address","The user still visits one address."),("Proxy","picks","A middle machine receives every request."),("Server","healthy one","It hands the request to a server that works.")])
    d.cards("The same door has a second job", [("Fast server","sends at once","Your server can reply in milliseconds."),("Slow phone","takes its time","The phone on a weak link reads slowly."),("Proxy","holds or slows","The middle machine decides who waits.")])
    d.end("Two problems, one place", ["Share the work across servers","Hide a dead or restarting server","Absorb the gap between fast and slow"], "Every byte passes through, so this box matters.")


run(build)
