#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("A serious surprise", [("Alice","opens account","Her page is marked cacheable."),("Edge","stores it","It keeps her copy under the address."),("Bob","sees Alice","The next visitor gets her page.")])
    d.chain("The repair", [("Mark private","no-store","Personal pages must not be shared."),("Purge","remove copies","The leaked page is deleted."),("Test","two accounts","A check guards every release.")])
    d.end("What to notice", ["This is a security incident","Default to not caching","One account cannot reveal it"], "A response setting a cookie is a warning sign.")


run(build)
