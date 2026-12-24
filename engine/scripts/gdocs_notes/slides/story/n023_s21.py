#!/usr/bin/env python3
"""Story animation for note 0.23, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [("Reverse proxy acts for?","the servers","Think who it answers for."),("Which layer reads the path?","layer 7","It understands requests."),("Removes a dead server?","a health check","Repeated, not once."),("Rule for long requests?","least connections","Count who is busy."),("Where do sessions live?","a shared store","Not in one server.")], quiz=True)
    d.cards("Now the waiting side", [("What is backpressure?","slowing the sender","When buffers fill."),("Which proxy has two connections?","one that terminates","It can buffer."),("Is a buffer a cache?","no","It is not reused."),("Zero window means?","stop for now","Space will reopen."),("What must not be buffered?","live events","Send as they arrive.")], quiz=True)
    d.end("Practise", ["Add a fourth server and count moves","Run the buffer with drain 5","Draw the queues of a system you know"], "If one was hard, reread section 4.")


run(build)
