#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("Time the stages", ["lookup  -> gethostbyname","connect -> port 443","tls     -> verify name","bytes   -> status line"], [(0,0,"Name to address."),(1,1,"Time limit 5 seconds."),(2,2,"Certificate checked."),(3,3,"Server answered.")])
    d.chain("Run it", [("python walk.py","four timings","Plus status line."),("Numbers change","each run","Caches and distance."),("Compare","two sites","Find the gap.")])
    d.end("Do the path yourself", ["Each stage is timed separately","Small standard library program"], "See where the time goes.")


run(build)
