#!/usr/bin/env python3
"""Story animation for note 0.23, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Balancing in layers", [("DNS or anycast","picks a region",1,"First you land in the right place."),("Network balancer","spreads connections",2,"Then on one of many proxies."),("App proxy","routes requests",3,"Then to the right service."),("Sidecar","between services",4,"Inside the cluster too.")])
    d.cards("Clever tricks", [("Two random choices","take the less busy","No crowd rushes one target."),("Slow start","traffic grows gradually","A new server warms its caches."),("Overload protection","reject early","Serve most well, not all badly.")])
    d.cards("Deeper buffering", [("Streams","window per stream","One slow stream does not stop all."),("Bufferbloat","huge queues","Long delays under load."),("Congestion control","protects the network","Flow control protects the receiver.")])
    d.end("It is all flow control", ["Budget memory per stream","Buffer slow uploads before the app","One setting is never the whole story"], "A proxy handles both limits on each side.")


run(build)
