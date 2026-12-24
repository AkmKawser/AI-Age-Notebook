#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The words", [("Content delivery","delivers content","The name says what it does."),("Network","many sites","Spread around the world."),("Anycast","send to any one","Usually the nearest by routing.")])
    d.timeline("How it grew", [("1993","Anycast","RFC 1546 describes it."),("1998","Akamai","Founded to cache the web."),("1999","HTTP caching","HTTP/1.1 settles it."),("2016","Mirai","Insecure devices flood the net."),("2022","RFC 9111","HTTP caching refreshed.")])
    d.end("An old idea, a new scale", ["Early web caches were single proxies","Universities and providers used them"], "Verify years in the sources before quoting.")


run(build)
