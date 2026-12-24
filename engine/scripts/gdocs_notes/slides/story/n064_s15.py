#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("How live calls grew", [
        ("1996", "RTP", "First published."),
        ("2002", "SIP", "RFC 3261."),
        ("2003", "RTP", "RFC 3550."),
        ("2011", "WebRTC", "Google opens the code."),
        ("2018", "ICE", "RFC 8445."),
        ("2021", "Standard", "W3C and IETF.")])
    d.cards("The names", [
        ("WebRTC", "Web real-time comms", "Talk from a page."),
        ("VoIP", "Voice over IP", "Calls on networks."),
        ("Signalling", "Phone word", "Sets up calls.")])
    d.end("Check the sources", ["Standards are revised often.", "Verify dates before quoting."],
          "Calls on packet networks are older than the web.")


run(build)
