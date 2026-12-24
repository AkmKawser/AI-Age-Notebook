#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Sources", [("[1] RFC 9110","HTTP","2022."),("[2] RFC 8446","TLS 1.3","2018."),("[3] RFC 1034","domain names","1987."),("[4] RFC 9111","caching","2022."),("[5] Nasser","lecture","Clicking a link.")])
    d.cards("More sources", [("[6] CERN","web history","Online."),("RFC 9499","DNS terms","Definition."),("RFC 9293","TCP","Definition.")])
    d.end("Check any claim", ["Each number points to a source","Read further"], "One click, many standards.")


run(build)
