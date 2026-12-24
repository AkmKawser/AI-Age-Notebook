#!/usr/bin/env python3
"""Story animation for note 0.23, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("Three ways to pick", ["turn = itertools.cycle(servers)","min(busy, key=busy.get)","hash(key) % len(servers)"], [(0,0,"Round robin takes turns."),(1,1,"Least connections takes the quietest."),(2,2,"Hashing sends the same user to the same place.")])
    d.code("A buffer with two marks", ["if not paused: held += size","held = max(0, held - drain)","if held >= high: paused = True","elif held <= low: paused = False"], [(0,0,"Data is accepted only while reading."),(1,1,"The slow client drains a little."),(2,3,"The two marks switch reading off and on.")])
    d.end("Run them yourself", ["pick.py prints a, b, c, a then b, True","buffer_marks.py shows the pause","The paused sender loses nothing"], "A plain hash moves most users when you add a server.")


run(build)
