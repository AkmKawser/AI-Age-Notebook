#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The names", [("Capstone","last stone of an arch","Holds it together."),("Link","document to document","A connection."),("Browser","looking around","Wandering between pages.")])
    d.timeline("How it grew", [("1983","DNS","RFC 882, 883."),("1989","The web","Berners-Lee."),("1994","HTTPS","Netscape."),("2015","HTTP/2","RFC 7540."),("2022","HTTP/3","RFC 9114.")])
    d.end("Proposed at CERN", ["Linked documents in 1989","Verify dates in the sources"], "This note puts the series together.")


run(build)
