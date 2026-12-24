#!/usr/bin/env python3
"""Story animation for note 0.27, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Beginner beliefs", [("Office is safe","treat as untrusted","It only feels private."),("VPN makes it safe","infection comes along","Check the device."),("NAT protects","not a policy","Blocking is by chance."),("One firewall","threats move inside","Segment too."),("New port hides","scanners try all","Fewer guesses only.")])
    d.cards("More of them", [("Open for a while","scanned in hours","Never 0.0.0.0/0."),("Long password","leaks happen","Add walls."),("TLS means verified","name may be unchecked","Verify it."),("Admin in the app","bug drops tables","Limit rights.")])
    d.end("Know what each control misses", ["A firewall cannot stop a stolen password","Remove accounts when people leave"], "Old access is forgotten access.")


run(build)
