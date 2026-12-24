#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("A first visit", ("Browser","Network and server"), [(0,"resolve name","Unknown host if it fails."),(0,"handshake","Silent drop means timeout."),(1,"certificate","Mismatch means warning."),(0,"request","Ask for the page."),(1,"HTML","Then more files.")])
    d.chain("After the HTML", [("Ask for files","styles, scripts, images","Many requests."),("Lay out","where things go","Then paint."),("Redirect","short address","Repeats steps 2 to 6.")])
    d.cards("Remember", [("Errors","name the stage","Read before changing."),("Cookies","travel with requests","HTTP forgets.")])
    d.end("Each stage fails its own way", ["Each redirect adds delay","Read the message first"], "Say what would break at each step.")


run(build)
