#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("How they arrived", [
        ("1971", "Email", "Early email on networks."),
        ("1982", "SMTP", "SMTP is standardised."),
        ("1985", "FTP", "FTP is standardised."),
        ("1997", "HTTP/1.1", "The first HTTP/1.1 standard."),
        ("1999", "MQTT", "MQTT is created."),
        ("2015", "HTTP/2", "HTTP/2 is standardised.")])
    d.cards("The names say the job", [
        ("HTTP", "Hypertext Transfer Protocol", "Moves web pages."),
        ("SMTP", "Simple Mail Transfer Protocol", "Moves mail."),
        ("MQTT", "Began as telemetry at IBM", "Carries readings.")], colour=ACCENT)
    d.end("Cite the newest document", ["Many were revised.", "HTTP's texts were reorganised in 2022."],
          "Check dates in the sources before you quote them.")


run(build)
