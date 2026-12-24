#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Six parts in most protocols", [
        ("Method", "The action", "GET, or MAIL FROM."),
        ("Address", "What it applies to", "A path or a mailbox."),
        ("Headers", "Extra facts", "Such as content type."),
        ("Status", "The result", "404 or 250."),
        ("Body", "The content", "JSON or a file."),
        ("Session", "The conversation", "Login, keep-alive.")], colour=ACCENT)
    d.cards("Read the first digit", [
        ("2xx", "Success", "It worked."),
        ("3xx", "Redirect", "Look elsewhere."),
        ("4xx", "Your mistake", "Fix the request."),
        ("5xx", "Server's fault", "Check the server.")])
    d.end("Find the parts in a new protocol", ["Check the method before you retry.", "The Host header lets one server hold many names."],
          "A request is small and structured.")


run(build)
