#!/usr/bin/env python3
"""Story animation for note 0.12, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Questions", [("What does BGP do?","exchange routes","Between autonomous systems."),("Why did a /24 win?","longest prefix","Most specific."),("What does RPKI check?","who may originate","Origin only."),("Anycast or GeoDNS?","routing or lookup","When the choice happens."),("Survive a region loss?","data, capacity, drill","All three.")], quiz=True)
    d.end("A strong answer", ["Failure load and recovery goals","What you would test","An incident and its lesson"], "Say what you know and what you do not.")


run(build)
