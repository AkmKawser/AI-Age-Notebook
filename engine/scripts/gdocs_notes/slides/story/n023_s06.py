#!/usr/bin/env python3
"""Story animation for note 0.23, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("On your design diagram", [("Requirements","how much downtime?","Traffic and availability come first."),("High level","balancers and regions","This is where the box appears."),("Application","where is the session?","Can any server answer?"),("Low level","timeouts and retries","How long before giving up?")])
    d.chain("Keep servers interchangeable", [("User","logs in","The login is saved outside the server."),("Shared store","sessions","Every server can read it."),("Any server","can answer","So you add and remove servers freely.")])
    d.code("Estimate the memory", ["connections   = 10,000","buffer        = 64 KB each","per direction = 640 MB"], [(0,0,"Ten thousand users are connected."),(1,1,"Each holds one 64 KB block."),(2,2,"That is memory you must plan for.")])
    d.end("Draw it honestly", ["Two balancers, or a managed service","Sessions outside the servers","Write 'no buffering' on live routes"], "Then the design survives restarts.")


run(build)
