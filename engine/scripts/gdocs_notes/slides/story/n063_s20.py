#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Questions", [("What happens first?","parse and cache","URL."),("Resolve the name?","caches, resolver","Then servers."),("Secure it?","TLS","Certificate check."),("Redirect?","server response","Starts again."),("Second visit faster?","caches, reuse","Fewer steps.")], quiz=True)
    d.end("A strong answer", ["Seven stages in outline","What could fail at each","One stage in depth"], "Keep the order while going deep.")


run(build)
