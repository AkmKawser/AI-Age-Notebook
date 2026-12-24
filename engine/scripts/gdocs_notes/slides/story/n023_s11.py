#!/usr/bin/env python3
"""Story animation for note 0.23, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Inside the balancer", [("Connection table","who went where","It remembers each choice."),("Health list","down or up","Several failures down, several successes up."),("Hash ring","few keys move","Adding a server moves a small share."),("Connection reuse","no new handshake","Backend links are kept open.")])
    d.chain("The buffering loop", [("Server has data","room left","The proxy reads from the server."),("Buffer","holds bytes","It waits for the client."),("Client ready","write","It sends and frees the space.")])
    d.cards("High mark and low mark", [("Above high","stop reading","The server is made to wait."),("Below low","read again","The gap stops rapid on and off.")])
    d.end("Handle with care", ["Retry a payment only with a key","One slow reply must not eject a server","The kernel can move bytes without copies"], "Two pieces of state run the whole box.")


run(build)
