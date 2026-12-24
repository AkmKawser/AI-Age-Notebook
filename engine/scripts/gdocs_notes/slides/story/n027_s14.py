#!/usr/bin/env python3
"""Story animation for note 0.27, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Bigger policies", [("Identity proxy","sign in per app","No VPN for that app."),("Microsegmentation","rules per workload","Based on identity."),("Device posture","patched? encrypted?","Checked before access."),("Short credentials","expire alone","Leaks die by themselves.")])
    d.cards("For databases", [("Cloud identity","no shared password","Access follows the service."),("Mutual TLS","both prove names","The database checks you."),("Audit logs","who read what","Admins cannot erase them."),("Disk encryption","stolen drive","Not a logged in query.")])
    d.chain("Plan for failure", [("Identity down","you are locked out","Keep a sealed emergency account."),("Watch its use","test it","Know it works."),("Exceptions","owner and end date","Review and remove.")])
    d.end("Zero Trust is a direction", ["Not a product to switch on","Start with the most sensitive system"], "Build it step by step.")


run(build)
