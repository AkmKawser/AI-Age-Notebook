#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Neighbours", [
        ("WebSocket", "Two-way messages", "Starts as HTTP."),
        ("gRPC", "Remote calls", "Binary, over HTTP/2."),
        ("FTPS", "FTP over TLS", "Still separate data lines."),
        ("POP3", "Downloads mail", "Usually removes it."),
        ("AMQP", "Message queues", "Richer routing than MQTT.")], colour=ACCENT)
    d.chain("One product, two languages", [
        ("Mobile app", "HTTP", "Your app speaks plain HTTP."),
        ("Your API", "front door", "The front service answers."),
        ("Inside", "gRPC", "Your services use gRPC.")])
    d.end("Write names in full", ["FTPS and SFTP are easy to confuse.", "The clients decide the choice."],
          "gRPC is another way to use HTTP/2.")


run(build)
