#!/usr/bin/env python3
"""Story animation for note 0.12, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Three regions share", [("Peak 30,000","per second","The load."),("10,000 each","normal day","Capacity 15,000 each."),("One fails","15,000 each","Just fits, no headroom.")])
    d.chain("If capacity were 12,000", [("One fails","15,000 arrives","Too much."),("Both overload","slow, retries","More load."),("All down","chain reaction","Plan the failure load.")])
    d.end("Do the failure sum", ["Three equal regions need half the peak each","Allow for growth and retries","Revisit every quarter"], "Write the sum down.")


run(build)
