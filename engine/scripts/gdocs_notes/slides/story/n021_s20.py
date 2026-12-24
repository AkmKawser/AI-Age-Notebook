#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer before you press Next", [
        ("Handshake steps?", "SYN, SYN-ACK, ACK", "Three arrows."),
        ("Why not two?", "Both confirm numbers", "Each side picks a number and the other confirms it."),
        ("TIME-WAIT for?", "Absorb late packets", "It finishes safely."),
        ("A reset means?", "Aborted at once", "No goodbye.")], quiz=True)
    d.cards("Two harder ones", [
        ("How is loss seen?", "Missing ACKs or gaps", "The numbers show what is missing."),
        ("Message based?", "No, a byte stream", "You mark the message ends yourself.")], quiz=True)
    d.end("A strong answer", ["Draw three arrows with numbers.", "Say what reuse saves.", "Link it to distant users."],
          "Each new far connection waits a full round trip before data.")


run(build)
