#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("A hotel network", ("User","Hotel network"), [(0,"open the shop","From a hotel."),(1,"own login page","Traffic intercepted."),(0,"certificate warning","Not the real site."),(0,"finish hotel login","Captive portal."),(1,"shop loads","Valid certificate.")])
    d.chain("Without and with", [("Without","restart healthy servers","Wasted hours."),("With the message","points near the user","The path matters."),("Result","no server fix","Saved time.")])
    d.end("What to notice", ["The same link behaved differently by network","The browser protected the user"], "Ask for the exact message.")


run(build)
