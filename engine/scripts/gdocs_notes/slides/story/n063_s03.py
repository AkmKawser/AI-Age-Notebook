#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Six words in work order", [("URL","the address","https://example.com/page"),("DNS","names to numbers","A phone book."),("TCP","ordered bytes","The connection."),("TLS","secrecy and identity","The padlock."),("HTTP","ask and answer","GET and 200."),("Render","files to pixels","The visible page.")])
    d.chain("Parts of a URL", [("Scheme","how","https implies port 443."),("Host","where","The server name."),("Path","what","Which page.")])
    d.end("Read in order", ["That is also the order of work","A port is optional"], "How, where and what.")


run(build)
