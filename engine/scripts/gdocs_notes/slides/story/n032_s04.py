#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("You ask a web server", ("Browser", "Server"), [
        (0, "GET /orders", "You ask for your list."),
        (1, "200 + list", "The server says it worked and sends it."),
        (0, "POST /orders", "You create a new order."),
        (1, "201 created", "The server confirms.")])
    d.chain("An email has two journeys", [
        ("Your app", "SMTP", "You submit the message."),
        ("Your server", "SMTP", "It passes it on."),
        ("Their server", "stores", "Their server keeps it."),
        ("Reader", "IMAP", "The reader fetches it.")])
    d.cards("Others at work", [
        ("HTTP/2", "Many streams", "One connection, binary frames."),
        ("SFTP", "Files inside SSH", "Not the same as FTP."),
        ("SSH", "Encrypted login", "It checks the server's host key."),
        ("NTP", "Right time", "It allows for network delay."),
        ("MQTT", "Publish, subscribe", "A broker passes messages on.")])
    d.end("Pick by the conversation", ["HTTP does not remember you.", "A name is not a promise of security.", "Several need TLS added."],
          "Ask, forward, fetch, publish or keep time.")


run(build)
