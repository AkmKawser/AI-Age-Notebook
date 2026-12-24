#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Walk the click in design", [("Requirements","speed","What is acceptable?"),("High level","every hop","Between user and data."),("Application","caching","Not asked twice."),("Low level","headers, timeouts","How long cached.")])
    d.chain("Review question", [("What happens on click?","ask it","Gaps show."),("Draw the path","add times","On each arrow."),("Mark fallbacks","second address","Or stale page.")])
    d.end("The thread that ties it", ["Draw first, then numbers","Each arrow can fail"], "A review can start with one question.")


run(build)
