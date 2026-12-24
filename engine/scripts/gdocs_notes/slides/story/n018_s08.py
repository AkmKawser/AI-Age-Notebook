#!/usr/bin/env python3
"""Story animation for note 0.18, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("First visitor: the full walk", ("Resolver", "Servers"), [
        (0, "root: where is com?", "Your resolver has no copy, so it asks the root."),
        (1, "ask the com servers", "The root points onward."),
        (0, "com: where is example.com?", "It asks com."),
        (1, "ask these name servers", "com points to the owner."),
        (0, "owner: address? TTL 300 back", "The owner answers, and the resolver keeps it.")])
    d.cols("Second visitor, within five minutes", ("First user", "Second user"), [
        ("Cache miss", "Cache hit", "Only the first pays the full cost."),
        ("Several round trips", "A few milliseconds", "The second gets the stored copy.")])
    d.chain("Then the page loads", [
        ("Address", "cache or search", "Your browser gets the address."),
        ("Connect", "TCP or QUIC", "It opens a connection."),
        ("Secure", "certificate = name", "The certificate must match the name you typed."),
        ("Request", "page arrives", "It asks for the page.")])
    d.end("A slow lookup delays everything", ["Browser cache, then system cache.", "Then the resolver.", "A repeat visit skips steps."],
          "Every later step waits for the name.")


run(build)
