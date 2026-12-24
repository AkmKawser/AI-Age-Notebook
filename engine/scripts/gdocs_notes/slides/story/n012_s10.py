#!/usr/bin/env python3
"""Story animation for note 0.12, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Read the symptom", [("Some countries down","leak or hijack","Check route collectors."),("Name fails everywhere","name servers","Query from outside."),("Far users slow","one region","Measure by place."),("Failover did nothing","cached DNS","Check time to live."),("Overload after failover","headroom","Do the sum.")])
    d.chain("One view is not enough", [("Your office","all looks fine","Only one path."),("Another provider","unreachable","A different route."),("Outside probes","see both","Keep them working.")])
    d.end("Test from many places", ["Keep a list of outside probes","Check that they still work"], "Real users may see what you cannot.")


run(build)
