#!/usr/bin/env python3
"""Story animation for note 0.27, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("The shortcut", [("App cannot reach","deadline near","Someone is in a hurry."),("Rule from anywhere","port 5432","It works at once."),("Scanners","guessing passwords","Within hours they arrive.")])
    d.chain("The repair", [("Remove rule","allow app group","Only the app may knock."),("Rotate","new passwords","Assume it was seen."),("Deploy check","fails if open","The mistake cannot return.")])
    d.chain("The careful shop", [("List callers","web, report, two people","Everyone is named."),("Private subnet","port from two groups","No public door."),("Own accounts","TLS required","Actions can be traced.")])
    d.end("What to notice", ["The wrong source was the fault","Automate the check, people forget","It cost only settings"], "An attacker must first get inside.")


run(build)
