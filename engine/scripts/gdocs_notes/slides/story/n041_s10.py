#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("What helps where", [("Images and scripts","long cache, new names","Watch for stale names."),("Public pages","short cache","Watch freshness."),("Logged in pages","no shared cache","Watch for leaks."),("Video","segments at the edge","Watch the cost."),("Attack traffic","filter and limit","Watch false blocking.")])
    d.chain("Check before blaming", [("Response","headers","It says hit or miss."),("Region","test several","Sites behave differently."),("Verdict","edge or origin","Now you know where to look.")])
    d.end("Video caches well", ["Small segments","Popular ones stay on the edge","Many viewers reuse them"], "Measure from more than one place.")


run(build)
