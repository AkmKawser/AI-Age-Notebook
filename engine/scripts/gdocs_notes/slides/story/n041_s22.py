#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Books and RFCs", [("[1] Kurose and Ross","chapter 2","The textbook."),("[2] Grigorik","browser networking","Practical detail."),("[3][9] RFC 4786","anycast","Operating it."),("[4] RFC 9111","HTTP caching","The current rules.")])
    d.cards("More sources", [("[5] NIST, CISA","denial of service","Response guidance."),("[6] NGINX","cache lock","Merging misses."),("[7] RFC 5861","stale content","Serve old while fetching."),("[8] RFC 6707","CDN definition","The official words."),("[10][11] Glossaries","DDoS, edge","Definitions.")])
    d.end("Check the claims", ["Each number points to a source","Read your provider's own rules"], "Now you can serve people from nearby.")


run(build)
