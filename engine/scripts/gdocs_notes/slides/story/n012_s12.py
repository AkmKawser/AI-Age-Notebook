#!/usr/bin/env python3
"""Story animation for note 0.12, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("Choosing a route", ["customer  pref 200  path 3 hops","peer      pref 150  path 2 hops","provider  pref 100  path 2 hops"], [(0,0,"Longest path, highest preference."),(1,1,"Second choice."),(2,2,"Last.")])
    d.code("The rule", ["max(routes, key = (pref, -len(path)))","-> customer"], [(0,0,"Preference first, then shorter path."),(1,1,"Policy beats path length.")])
    d.end("Only the order of tests", ["Real routers use more tie breaks","Numbers are documentation ranges"], "Change a preference and predict.")


run(build)
