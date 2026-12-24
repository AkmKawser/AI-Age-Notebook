#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("A picture's life", ("User","Edge"), [(0,"first request","The edge has no copy."),(1,"fetch, keep 1 hour","It asks the origin and stores it."),(0,"next user","A neighbour asks."),(1,"stored copy","No origin needed."),(1,"old copy still","You changed the file but it remains.")])
    d.cards("How to show a new version", [("Wait","until it expires","The old one lingers."),("Purge","remove early","It takes time to spread."),("New name","logo.3f2a.png","The surest way.")])
    d.end("Change the name", ["The name changes with the content","The old name can keep its old copy"], "No user is harmed by the old copy.")


run(build)
