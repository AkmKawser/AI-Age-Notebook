#!/usr/bin/env python3
"""Story animation for note 0.27, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Parts of the network", [("Firewall rule","allow or deny","Wrong: exposed or broken."),("Segment","limits spread","Wrong: sideways movement."),("VPN gateway","tunnel end","Wrong: no access or leak."),("Identity provider","proves users","Wrong people get in."),("Logs","allowed and denied","Without them, unseen.")])
    d.stack("Controls, outside in", [("Private subnet","public address left on",1,"Common mistake here."),("Security group","allow all",2,"Common mistake here."),("Bind address","listen on everything",3,"Common mistake here."),("Access file","trust method",4,"No password at all."),("TLS","no certificate check",5,"Fakes slip in."),("Account rights","shared admin",6,"No one is accountable.")])
    d.end("Guard the secrets", ["Rotate keys","Use a secret store","A leaked key is an open door"], "Keep denied and allowed logs.")


run(build)
