#!/usr/bin/env python3
"""Story animation for note 0.12, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Incidents and tools", [("[1] RIPE NCC","2008 case study","The hijack."),("[2] RIPE RIS","route data","See the world's view."),("[3] Meta","2021 outage","Their own report.")])
    d.cards("Standards", [("RFC 4271","BGP 4","The protocol."),("RFC 6480","route security","RPKI."),("RFC 9000","QUIC","Transport."),("RFC 4786, 5040","anycast, RDMA","Definitions."),("Cloudflare","GSLB","Explanation.")])
    d.end("Check the details", ["Each number points to a source","Read the operator's own report"], "Routes are promises; verify them.")


run(build)
