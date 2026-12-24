#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [
        ("Mail between servers?", "SMTP", "Store and forward."),
        ("SSH port?", "22", "SFTP too."),
        ("Status 404?", "Not found", "Your request's side."),
        ("A broker does?", "Passes messages", "To subscribers.")], quiz=True)
    d.cards("More", [
        ("Keeps clocks?", "NTP", "Time."),
        ("HTTP stateless?", "Yes", "Cookies carry state.")], quiz=True)
    d.end("Try it yourself", ["Run the HTTP demo.", "Add a path that returns 404.", "Break the retry key check and watch it fail."],
          "If one was hard, list each protocol's conversation shape.")


run(build)
