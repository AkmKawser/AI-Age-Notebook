#!/usr/bin/env python3
"""Story animation for note 0.23, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Balancing questions", [("Layer 4 or layer 7?","speed against content routing","Say what you need to route on."),("Dead server removed?","repeated health checks","Not one slow reply."),("Single point of failure?","run a pair","Or use a managed service."),("Sticky sessions break?","load and restarts","Keep sessions in a store."),("Why consistent hashing?","few keys move","When servers change.")], quiz=True)
    d.cards("Buffering questions", [("When can it buffer?","when it ends the connection","It is receiver and sender."),("Buffer fills?","it stops reading","The sender slows."),("Why turn it off?","live responses","Delay hurts each event."),("Total memory?","size times connections","Do the sum aloud."),("Slow clients?","keep workers waiting","Say what you would measure.")], quiz=True)
    d.end("A strong answer", ["Name the algorithm and why","Show where the session lives","Finish with one failure you would test"], "Interviewers want your sense of queues.")


run(build)
