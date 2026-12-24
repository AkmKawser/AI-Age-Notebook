#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Common mistakes", [("Internet is down","page failed","One stage failed."),("DNS instant","you saved it","Caches."),("Padlock means honest","it shows","Proves name only."),("One page one request","looks like one","Many."),("Fast for me","caches","New users differ.")])
    d.chain("Stay safe", [("Fake shop","valid certificate","For its own name."),("Check the name","address bar","Not only padlock."),("Clear the cache","test cold","Now and then.")])
    d.end("Ask which stage", ["Not only whether it is broken","Name it"], "A padlock is not trust.")


run(build)
