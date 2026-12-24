#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Daily use", [("Page slow","longest stage","Network panel."),("Site down","first failing stage","curl -v and dig."),("Launch","hop capacity","Diagram."),("Security","readable where?","TLS ends."),("Cost","what travels far","CDN reports.")])
    d.chain("Two commands", [("curl -v","address, handshake","Most of the path."),("dig","answer and time","How long kept."),("Private window","first visit cost","No cache.")])
    d.end("Returning users are faster", ["Empty the cache to see a first visit","Far beyond interviews"], "Find the longest stage.")


run(build)
