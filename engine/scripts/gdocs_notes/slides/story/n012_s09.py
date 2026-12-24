#!/usr/bin/env python3
"""Story animation for note 0.12, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Moving data with RDMA", ("Machine A","Machine B"), [(0,"register memory","The card learns the block."),(0,"card writes into B","Straight into memory."),(1,"no CPU work","The processor stays free."),(0,"delay falls","Less work per byte.")])
    d.cards("What to notice", [("Skips the kernel","faster","Less work per byte."),("Needs low loss","controlled network","Data centres only."),("Special cards","careful tuning","Storage and AI clusters.")])
    d.end("Not for web pages", ["RoCE carries RDMA over Ethernet","Copying would limit large transfers"], "Right tool, right place.")


run(build)
