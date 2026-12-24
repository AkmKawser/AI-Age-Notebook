#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your company starts talking", [
        ("Website", "HTTP + TLS", "First you serve web pages."),
        ("Account mail", "SMTP, IMAP", "Then you send mail and staff read it."),
        ("Partner files", "SFTP", "Then partners exchange files.")])
    d.chain("Then it grows", [
        ("Clocks", "NTP", "Your servers agree on the time."),
        ("Sensors", "MQTT", "Thousands of devices publish readings."),
        ("Broker", "passes on", "A broker delivers them.")])
    d.end("Every new protocol is a new door", ["List each service.", "Secure each one.", "Close the doors you forgot."],
          "A growing system speaks several languages at once.")


run(build)
