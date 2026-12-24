#!/usr/bin/env python3
"""Story animation for note 0.28, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Read the symptom", [("Far users slow","latency","Region and trips."),("Big copies slow","window or loss","BDP and resends."),("Slow when busy","queues","Delay under load."),("Random pauses","loss","Retransmit counts."),("Slow first load","handshakes","Reuse and cache.")])
    d.cards("Typical waits", [("Web page","many files","HTTP/2 and cache."),("Mobile app","changing networks","QUIC migration."),("Service calls","new connection","Pool."),("Video","jitter","Buffer."),("Big backup","bandwidth","Parallel transfer.")])
    d.cards("The switches", [("HTTP client","pool size","Reuse the object."),("Database driver","min and max","Not per request."),("PostgreSQL","process each","Pooling proxy helps."),("Reverse proxy","upstream keep-alive","Often off.")])
    d.end("Write where you wait", ["Games want low latency","Video wants little jitter","A new client object is a new pool"], "Create it once and share it.")


run(build)
