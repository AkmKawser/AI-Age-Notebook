#!/usr/bin/env python3
"""Story animation for note 0.27, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("A firewall's order", [("Known connection?","connection table",1,"Fast path for replies."),("New one","compare rules",2,"In order or most specific."),("Allowed","add with timeout",3,"It is remembered."),("Count and log","decision recorded",4,"You can read it later.")])
    d.stack("Inside one machine", [("Cloud rules","security group",1,"First gate."),("Host firewall","its own table",2,"Second gate."),("Listening socket","address and port",3,"Is anyone there?"),("Handshake","queued",4,"Connection set up."),("Database","access file",5,"Last gate.")])
    d.cards("Details that bite", [("Full table","flood of half-opens","New users are refused."),("First line wins","order is a rule","Broad early defeats strict."),("Reload needed","old rules stay","Apply your change.")])
    d.end("Stateful or not", ["A security group allows replies","A plain subnet list needs both ways"], "The firewall itself can be a target.")


run(build)
