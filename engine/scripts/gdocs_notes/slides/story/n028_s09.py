#!/usr/bin/env python3
"""Story animation for note 0.28, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("The eight second dashboard", [("40 requests","in a chain","The waterfall shows it."),("150 ms each","another region","Server work is small."),("Combine, parallel","cache","Under two seconds.")])
    d.chain("The news site on phones", [("Reuse, compress","first gains","Handshakes fall."),("Nearby images","delivery network","Distance shrinks."),("HTTP/3","TCP as fallback","Slow cases improve most.")])
    d.chain("The bank app", [("Five hosts","five setups","On a slow mobile link."),("One host name","HTTP/2 shares","One setup."),("Resumption","returning users","Measured again.")])
    d.end("What to notice", ["Look at the pattern, not one request","The biggest gain came before new protocols","Test on a real mobile link"], "Measurement decided, not guessing.")


run(build)
