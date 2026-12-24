#!/usr/bin/env python3
"""Story animation for note 0.18, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your company's names grow", [
        ("One record", "one server", "You start with one A record."),
        ("Move", "lower TTL first", "Before a new server, you shorten the TTL."),
        ("More names", "web, api, mail", "Each service gets its own name.")])
    d.chain("Now users are everywhere", [
        ("GeoDNS", "answer by place", "Users in different places get different addresses."),
        ("Probe", "health check", "Your servers are checked."),
        ("Withdraw", "bad address", "A failing region leaves the answers."),
        ("Slowly", "caches delay", "Old copies still point there for a while.")])
    d.cols("Move answers toward users", ("Without an edge", "With an edge"), [
        ("Every user crosses the world", "A nearby copy answers", "Most requests stay close."),
        ("Your server does all work", "Edge asks you only if needed", "Your own servers rest.")])
    d.end("DNS steers, but slowly", ["Plan changes around caching.", "A lookup becomes a traffic tool."],
          "The same directory, used for more.")


run(build)
