#!/usr/bin/env python3
"""Story animation for note 0.20, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Errors and safe reactions", [
        ("Expired", "Renew and reload", "Date warning."),
        ("Wrong name", "Issue right names", "Name mismatch."),
        ("Missing intermediate", "Send full chain", "Some devices fail."),
        ("Wrong client clock", "Fix the time", "A good certificate refused."),
        ("Key leaked", "Revoke, reissue", "Impersonation risk."),
        ("Checks off in code", "Turn them on", "Silent exposure.")])
    d.code("A test that catches weak settings", [
        "good = ssl.create_default_context()", "assert good.verify_mode == ssl.CERT_REQUIRED",
        "assert good.check_hostname", "", "bad.check_hostname = False", "bad.verify_mode = ssl.CERT_NONE"], [
        (0, 2, "The safe context keeps both checks."),
        (4, 5, "This is what a review should catch.")])
    d.end("Watch from outside", ["Alert on days left, as the public sees it.", "Test from more than one device.", "Check your list every month."],
          "The forgotten certificate is the one that expires.")


run(build)
