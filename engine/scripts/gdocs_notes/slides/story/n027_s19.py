#!/usr/bin/env python3
"""Story animation for note 0.27, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by value", [("Small public site","web ports only","Little effort."),("Database","data zone","Design an access path."),("Remote staff","VPN or proxy","Management."),("Two offices","site tunnel","Two ends to keep."),("High sensitivity","Zero Trust","Ongoing work.")])
    d.cards("Choose by caller", [("App service","private network","Group rule."),("Engineer","session tool","Own login."),("Analytics tool","a replica","Fixed source, TLS."),("Another cloud","private link","Network cost."),("Serverless","managed proxy","Extra service.")])
    d.end("A sensible default", ["No public access at all","A reason next to every rule","Remove access when the task ends"], "Make exceptions rare and temporary.")


run(build)
