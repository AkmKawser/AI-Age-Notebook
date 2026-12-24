#!/usr/bin/env python3
"""Story animation for note 0.27, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Draw it before building", [("Requirements","what is sensitive?","Compliance and threats."),("High level","what faces the net?","Zones and entry points."),("Application","who may call?","Authentication."),("Low level","which ports, from where?","Rules and keys.")])
    d.chain("Arrows mean allowed", [("Web service","an arrow","It may talk to the data."),("Database","listed callers","The list is the first task."),("Stranger","no arrow","The connection is refused.")])
    d.end("Treat rules like code", ["Write them as code","Review them like software","Keep a list of public entry points"], "If you cannot list the callers, you cannot secure it.")


run(build)
