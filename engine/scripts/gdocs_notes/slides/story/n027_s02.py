#!/usr/bin/env python3
"""Story animation for note 0.27, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The office building", [("Guard at gate","firewall","Strangers are turned away."),("Floor badges","segments","A visitor cannot enter records."),("Private tunnel","VPN","Remote staff reach the office unseen."),("Door checks again","verify each time","The server room asks every time.")])
    d.chain("The bank vault", [("Private road","private network","Passers-by never reach the door."),("Gate list","access rule","Only staff vehicles enter."),("Vault key","its own register","Every opening is recorded.")])
    d.end("Where the picture stops", ["Rules act on packets at machine speed","A database can be copied through a normal connection"], "One locked front door is not enough.")


run(build)
