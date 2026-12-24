#!/usr/bin/env python3
"""Story animation for note 0.23, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Parts of a balanced service", [("Listener","accepts on port 443","If it fails, nobody connects."),("Routing rules","/api to one group","Wrong rule, wrong service."),("Backend pool","the servers","Fewer servers, less capacity."),("Algorithm","picks one","Bad choice, uneven load."),("Health checker","tests each","Without it, users see errors.")])
    d.cards("Two helpful extras", [("Weights","bigger takes more","A large server gets twice the requests."),("Draining","finish, then leave","Updates happen without cut requests.")])
    d.chain("Where bytes wait", [("Server buffer","to send","The server's own system holds some."),("Proxy","socket and app","The proxy holds some twice."),("Client buffer","to read","The slow phone holds the rest.")])
    d.end("The queues are linked", ["One fills, the one before it fills","Spill to disk saves memory but is slow","Very large buffers hide problems"], "A healthy graph can still hide waiting data.")


run(build)
