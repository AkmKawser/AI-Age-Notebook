#!/usr/bin/env python3
"""Story animation for note 0.23, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Proxies you meet", [("Office proxy","acts for staff","Filters and logs what leaves."),("Reverse proxy","acts for your servers","TLS and routing."),("CDN edge","acts for your site","Caches near the users."),("API gateway","acts for services","Keys and rate limits."),("Mesh sidecar","acts for one service","Secure internal calls.")])
    d.cards("The same setting, many names", [("nginx","proxy_buffering","On by default for HTTP."),("HAProxy","buffer size","One main size."),("Cloud network LB","pass-through","Little to tune."),("Live routes","buffering off","Events must not wait.")])
    d.end("Look before you assume", ["Check response headers like Via","Count the proxies before your code","Read your version's real defaults"], "Defaults differ between versions.")


run(build)
