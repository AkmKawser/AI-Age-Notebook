#!/usr/bin/env python3
"""Story animation for note 0.27, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("An ordered access list", ["allow 203.0.113.0/24  22","allow 0.0.0.0/0      443","deny  0.0.0.0/0      any"], [(0,0,"SSH only from one trusted block."),(1,1,"The web is open to all."),(2,2,"Everything else is refused.")])
    d.code("Four tries", ["decide('203.0.113.9', 22)    allow","decide('198.51.100.7', 22)  deny","decide('198.51.100.7', 443) allow","decide('198.51.100.7', 5432) deny"], [(0,0,"The trusted block may SSH."),(1,1,"A stranger may not."),(2,2,"Anyone may browse."),(3,3,"The database stays closed.")])
    d.end("Try moving the deny", ["Put it first","Every request is refused","That is why order matters"], "It is for learning, not protecting.")


run(build)
