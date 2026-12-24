#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.end("Official definition", ["\"TCP provides a reliable, in-order,", "byte-stream service to applications.\"", "RFC 9293, section 2.2"],
          "In simple words: a pipe that loses nothing and mixes nothing up.")
    d.seq("Three messages open the connection", ("Your browser", "Server"), [
        (0, "SYN, my number is 1000", "Your computer proposes a starting number."),
        (1, "SYN-ACK, mine is 5000, got 1001", "The server proposes its own and confirms yours."),
        (0, "ACK, got 5001", "You confirm. Data can now flow, one round trip later.")])
    d.chain("Numbers prove what arrived", [
        ("You send", "bytes 1001-2460", "You send bytes 1001 to 2460."),
        ("They answer", "ACK 2461", "ACK 2461 means: I have everything before 2461."),
        ("Silence?", "no ACK in time", "If you hear nothing, you send the bytes again."),
        ("Duplicate?", "thrown away", "The numbers show a repeat, so it is thrown away.")])
    d.seq("Closing takes two goodbyes", ("Side A", "Side B"), [
        (0, "FIN, I have no more", "One side says it has no more data."),
        (1, "ACK", "The other confirms."),
        (1, "FIN, me too", "Later it says goodbye as well."),
        (0, "ACK, then TIME-WAIT", "The first closer waits, so old packets cannot confuse a new talk.")])
    d.end("Remember", ["Three messages open.", "Byte numbers keep order.", "Two FINs close. TIME-WAIT protects."],
          "TCP does not encrypt. You need TLS for that.")


run(build)
