#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer before you press Next", [
        ("HTTP stateless?", "Each request alone", "No memory."),
        ("New in HTTP/2?", "Frames, many streams", "One connection."),
        ("Which reads mail?", "IMAP", "SMTP sends."),
        ("SFTP vs FTP?", "Runs over SSH", "One connection.")], quiz=True)
    d.cards("Two more", [
        ("MQTT for?", "Publish, subscribe", "Lightweight."),
        ("Why NTP?", "Logs and certificates", "They need time.")], quiz=True)
    d.end("A strong answer adds the trade", ["HTTP/2 helps many small requests.", "A lost packet still stalls all streams.", "Then mention QUIC."],
          "End with how you would secure and monitor it.")


run(build)
