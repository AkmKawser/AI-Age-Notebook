#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Other walks", [("API call","program asks","No rendering."),("Email","to a server","Other protocols."),("Video","manifest","Small segments."),("Mobile app","a tap","Own cache rules."),("Internal call","service to service","Discovery, not public DNS.")])
    d.chain("Reuse the method", [("Name","route","Every one needs it."),("Connection","then","Same."),("New parts","retries, offline","Add them.")])
    d.end("Learn it once", ["Draw each path","See which stages repeat"], "Then add what is special.")


run(build)
