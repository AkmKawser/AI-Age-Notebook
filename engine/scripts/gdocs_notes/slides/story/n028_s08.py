#!/usr/bin/env python3
"""Story animation for note 0.28, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("How much is in flight?", [("1 Gbit/s","times 100 ms","One hundred million bits."),("Divide by 8","12.5 MB","The product."),("64 KB window","about 5 Mbit/s","Half a percent of the line.")])
    d.seq("A page over HTTP/3", ("Browser","Server"), [(0,"QUIC hello","Learned from an earlier visit."),(1,"ready","One round trip."),(0,"a stream per request","Each has its own lane."),(1,"replies any order","Lost packet delays one stream.")])
    d.seq("The second request", ("Program","Server"), [(0,"lookup and handshakes","The first one pays."),(1,"secured","Certificate checked."),(0,"request one","Answer comes back."),(0,"request two","Sent at once, no setup."),(1,"answer","Only one round trip.")])
    d.end("Watch the edges", ["Window must match the product","UDP blocked falls back to TCP","Retire idle connections"], "A faster line alone would not help.")


run(build)
