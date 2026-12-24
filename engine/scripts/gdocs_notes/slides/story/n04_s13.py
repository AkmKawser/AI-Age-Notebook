#!/usr/bin/env python3
"""Story animation for note 0.4, section 13. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Your site is down. Test from the bottom", [
        ("Layer 7", "Is the answer correct? curl", 7, "Last, you ask whether the reply is right."),
        ("Layer 4", "Is the port open? ss", 4, "Then you try to connect to the port."),
        ("Layer 3", "Far address? ping", 3, "Then you try the far address."),
        ("Layer 2", "Local router? arp -a", 2, "Then you check your local router."),
        ("Layer 1", "Is there a link? Port light", 1, "First, you look at the cable and the port light.")])
    d.chain("Go up one step at a time", [
        ("Link up?", "cable", "You look at the light. Is it on?"),
        ("Router?", "local", "You reach your router."),
        ("Far address?", "route", "You reach the server's address."),
        ("Port open?", "service", "You connect to the port."),
        ("Reply OK?", "app", "You read the reply. Stop at the first step that fails.")])
    d.cards("Never trust a header", [
        ("Data too short", "Check length first", "A sender sends half a header. Your code checks the size first."),
        ("Impossible size", "Reject it", "A header claims under 20 bytes. Your code refuses it."),
        ("Length too big", "Reject it", "A header claims more data than arrived. Your code refuses it."),
        ("Bad checksum", "Drop it", "The bytes are damaged, so your code drops them.")], quiz=True)
    d.code("You test the bad cases too", [
        'def udp_ok(data):', '    if len(data) < 8:', '        return False',
        '    length = int.from_bytes(data[4:6], "big")', '    return 8 <= length <= len(data)',
        'good = bytes([0, 1, 0, 2, 0, 8, 0, 0])', 'assert udp_ok(good)', 'assert not udp_ok(good[:5])',
        'assert not udp_ok(bytes([0, 1, 0, 2, 0, 9, 0, 0]))'], [
        (0, 4, "Your check compares the claimed length with the bytes you really have."),
        (5, 6, "A good header must pass."),
        (7, 8, "A cut header and a false length must fail.")])
    d.end("Section 13 in one picture", ["Go bottom-up and stop at the first failure.", "A silent ping does not prove a server is down.",
          "A header is only the sender's claim."], "You try the faults before your users meet them.")


run(build)
