#!/usr/bin/env python3
"""Story animation for note 0.1, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You send: See you at 6", [
        ("Your phone", "clock icon", "You tap Send. A clock shows, because nothing is confirmed yet."),
        ("Wi-Fi router", "your door out", "Your phone sends the words by radio to your router."),
        ("Provider", "across the city", "Your provider carries them on."),
        ("Chat server", "finds your friend", "The chat company's server finds your friend's phone."),
        ("Friend", "message lands", "The server pushes the message to your friend.")])
    d.seq("The tick is a message too", ("Your phone", "Chat server"), [
        (0, "See you at 6", "Your phone sends the message."),
        (1, "got it", "The server sends a small reply, and your screen shows a tick.")])
    d.chain("Your Wi-Fi drops", [
        ("Tap Send", "no signal", "You send while your Wi-Fi is down."),
        ("App waits", "keeps the words", "The app keeps your message on the phone."),
        ("Retries", "signal returns", "When the signal returns, the app sends it again."),
        ("Delivered", "tick", "Good software expects the network to fail.")])
    d.end("What to notice", ["The server is the meeting point.", "Confirmation costs a trip.", "Apps retry when the network fails."], "One tap used every part you learned.")


run(build)
