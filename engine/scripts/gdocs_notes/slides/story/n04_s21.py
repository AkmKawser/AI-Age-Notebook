#!/usr/bin/env python3
"""Story animation for note 0.4, section 21. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Test yourself: answer aloud first", [
        ("Data at layer 3?", "Packet", "You got it if you said packet."),
        ("Data at layer 2?", "Frame", "A frame lives on one link."),
        ("Who encrypts in OSI?", "Presentation, layer 6", "Layer 6 translates and locks."),
        ("Who manages dialogue?", "Session, layer 5", "Layer 5 opens and closes the conversation."),
        ("Order from layer 1 up?", "Please Do Not Throw...", "Please Do Not Throw Sausage Pizza Away."),
        ("A walkie-talkie is?", "Half duplex", "You and your friend take turns."),
        ("How high is a router?", "Layer 3", "It climbs no higher to forward."),
        ("ack 1100 means?", "Send byte 1100 next", "The receiver has everything before it."),
        ("UDP protocol number?", "17", "TCP is 6 and UDP is 17."),
        ("Checksum stops attackers?", "No", "It catches accidents only.")], quiz=True)
    d.chain("Your final exercise", [
        ("Change flags", "0x02, 0x11", "You change the flags in headers.py and predict the names."),
        ("Capture", "your own request", "You capture one of your own web requests."),
        ("Point", "at each field", "You point at each header and say which question it answers."),
        ("Stuck?", "sections 4, 8", "If one answer was hard, you follow a packet again.")])


run(build)
