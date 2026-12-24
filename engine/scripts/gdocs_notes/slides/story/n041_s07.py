#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Parts of an edge", [("Edge cache","answers nearby","Wrong: stale content."),("Cache key","decides sharing","Wrong: data leaks."),("Origin","the truth","Wrong: overload."),("Steering","DNS or anycast","Wrong: users sent far.")])
    d.cards("Two watchers", [("Filter","WAF and limits","Wrong: real users blocked."),("Logs","what happened","Without them you are blind.")])
    d.chain("The shield layer", [("Many edges","many cities","Each edge asks the shield."),("Shield","one place","Only the shield asks you."),("Origin","relaxed","Far fewer requests arrive.")])
    d.end("Purging is not instant", ["It must reach every site","Do not count on a sudden change"], "Plan releases around that delay.")


run(build)
