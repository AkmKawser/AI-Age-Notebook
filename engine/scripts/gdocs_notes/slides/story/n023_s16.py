#!/usr/bin/env python3
"""Story animation for note 0.23, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The phone rings", [("Balancer down","all requests fail","The standby takes over."),("All checks failing","sudden errors","Review the check."),("Bad rule","one path breaks","Roll the change back."),("Certificate expired","browser warnings","Renew it.")])
    d.cards("The slow failures", [("Out of memory","proxy restarts","Lower buffers, add capacity."),("Workers waiting","requests queue","Buffer small replies."),("Spill disk full","write errors","Cap the size."),("Stuck connections","count climbs","Add timeouts.")])
    d.chain("Your first moves", [("One or all?","scope","Is it one server or every one?"),("Health page","balancer view","See what it believes."),("Recent change","config, certificate","Then check the certificate.")])
    d.end("Be ready before 3 AM", ["Configuration in version control","Practise the standby switch","Graph connections beside memory"], "Rehearse with a slow test client.")


run(build)
