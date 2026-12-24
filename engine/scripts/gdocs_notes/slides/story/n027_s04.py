#!/usr/bin/env python3
"""Story animation for note 0.27, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Three official names", [("Firewall","screens traffic","A guard with a list."),("VPN","private over public","A private corridor."),("Zero Trust","assume it is breached","A pass checked at every door.")])
    d.stack("Walls before the data", [("Private address","no public door",1,"Strangers cannot even find it."),("Security group","named sources only",2,"Others are dropped."),("Bind address","chosen interface",3,"Listens only where it should."),("Access file","who, from where",4,"pg_hba.conf decides."),("Account rights","only what is needed",5,"Damage stays small.")])
    d.cards("Seeing inside", [("WAF","reads web requests","An ordinary filter cannot."),("TLS","one application","A VPN carries all traffic."),("Segments","separate zones","One takeover stays in one zone.")])
    d.end("Key idea", ["Deny by default","Segment and tunnel","Verify each request"], "NAT is not a firewall.")


run(build)
