#!/usr/bin/env python3
"""Story animation for note 0.27, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Grow the company", [("Office router","blocks inbound",1,"A single office."),("Cloud rules","web ports only",2,"Servers move out."),("Data zone","database apart",3,"Data gets its own room."),("VPN","remote staff",4,"People work from home."),("Zero Trust","identity and device",5,"Each request is checked.")])
    d.stack("The database journey", [("Laptop","loopback only",1,"Only you can reach it."),("Server","open to all",6,"The risky shortcut."),("Firewalled","app server only",2,"Scanners are stopped."),("Private subnet","no public address",3,"Out of sight."),("Full setup","TLS, accounts, logs",4,"Every wall in place.")])
    d.end("Review after each change", ["Temporary access often stays forever","Watch where the listener changes"], "The risk appears when someone opens it to all.")


run(build)
