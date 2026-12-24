#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("3 AM: what you see", [
        ("Web server down", "Restart, fail over", "Errors for everyone at once."),
        ("Mail queue grows", "Fix delivery", "Messages are late."),
        ("Broker down", "Cluster it", "No messages arrive."),
        ("Clock skew", "Repair time sync", "Odd login errors."),
        ("Expired certificate", "Rotate it", "Warnings appear.")])
    d.chain("Look in this order", [
        ("Health", "the service", "You check the service first."),
        ("Codes, logs", "what it says", "Then its status codes and logs."),
        ("Outside", "test it", "Then you test from outside."),
        ("Clock, DNS", "basics", "Then time and names.")])
    d.end("Notice before users do", ["Watch queue length.", "Send a test page, mail and message every few minutes."],
          "Alert when any one fails.")


run(build)
