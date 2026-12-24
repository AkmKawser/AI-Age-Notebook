#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Inside the browser", [("Network service","caches, connections",1,"Reuse."),("Parser","reads early",2,"Finds files."),("Style","joins rules",3,"With structure."),("Layout","where boxes go",4,"Positions."),("Paint","draws pixels",5,"Scripts may repeat.")])
    d.chain("First paint", [("Page starts","before all files","Order matters."),("Blocking script","delays all after","Load it later."),("Reused connection","only first pays","Same site.")])
    d.end("Order and size decide", ["What the user sees first matters","Parts run side by side"], "Watch blocking scripts.")


run(build)
