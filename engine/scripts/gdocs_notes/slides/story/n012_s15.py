#!/usr/bin/env python3
"""Story animation for note 0.12, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The names", [("BGP","Border Gateway Protocol","Gate between networks."),("RPKI","resource public keys","Owner signs."),("QUIC","a transport name","Over UDP.")])
    d.timeline("How it grew", [("1989","BGP","RFC 1105."),("1995","BGP 4","CIDR."),("2006","Current text","RFC 4271."),("2008","YouTube hijack","Incident."),("2012","RPKI","RFC 6480."),("2021","QUIC","RFC 9000.")])
    d.end("Trust added later", ["Checks were fitted to a running system","Verify dates in the sources"], "Old core, still in service.")


run(build)
