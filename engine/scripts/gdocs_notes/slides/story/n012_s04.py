#!/usr/bin/env python3
"""Story animation for note 0.12, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Official names", [("AS","one administration","One country, own road rules."),("BGP","between systems","Which roads cross borders."),("Anycast","one address, many places","Nearest station answers."),("RDMA","remote memory","Reach into a named drawer."),("GSLB","global sharing","Send callers to a fitting branch.")])
    d.stack("How a route is picked", [("Local preference","your policy first",1,"Customers over peers over providers."),("AS path length","shorter wins",2,"Only after policy."),("Other tie breaks","the rest",3,"Small rules."),("Most specific prefix","when forwarding",4,"A /24 beats a /23.")])
    d.chain("Two famous failures", [("2008","more specific route","YouTube traffic was pulled away."),("2021","routes withdrawn","Facebook names stopped resolving."),("Lesson","check what you accept","And what you push.")])
    d.cards("Defences", [("Filters","what neighbours may say","First line."),("Max prefix limit","stop floods","A safety cap."),("RPKI","who may start","Not the whole path."),("Both","needed","No single one covers all.")])
    d.end("Key idea", ["BGP picks by policy","Forwarding picks the most specific","Trust needs checking"], "RPKI does not encrypt anything.")


run(build)
