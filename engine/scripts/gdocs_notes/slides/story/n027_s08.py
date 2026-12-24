#!/usr/bin/env python3
"""Story animation for note 0.27, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("A developer gets in", ("Developer","Network"), [(0,"connect VPN","You prove who you are."),(1,"reach bastion only","You land in a narrow zone."),(0,"log in to database","With your own account."),(1,"all of it logged","Each step leaves a trace.")])
    d.seq("An app reads an order", ("Web app","Database"), [(0,"connect to 5432","A private address is used."),(1,"group allows it","The source is checked."),(0,"start TLS","The certificate name is verified."),(1,"check access file","User, database and source."),(1,"session begins","The password is accepted.")])
    d.cards("Read the symptom", [("Times out","a firewall","Packets are dropped."),("Refused","nothing listening","It answers no."),("Auth error","you passed the network","Check file and account.")])
    d.end("No single credential opens it all", ["VPN, host and database each check","Each layer can be revoked alone"], "A stolen VPN key alone reads nothing.")


run(build)
