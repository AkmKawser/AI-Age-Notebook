#!/usr/bin/env python3
"""Story animation for note 0.23, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Where to read more", [("[1] NGINX","load balancing","The product guide."),("[2][7] RFC 9110","intermediaries","The official words."),("[3] HAProxy","configuration manual","Buffer settings."),("[4] nginx proxy","proxy_buffering","The switch itself.")])
    d.cards("The protocol sources", [("[5] RFC 9293","TCP","Windows and flow control."),("[6] RFC 5681","congestion control","Protecting the network."),("[8] Wikipedia","load balancing","The definition."),("[9] Wikipedia","data buffer","The definition.")])
    d.end("Check the claims", ["Every number points to a source","Read defaults for your own version"], "Now you can stand at the front door with confidence.")


run(build)
