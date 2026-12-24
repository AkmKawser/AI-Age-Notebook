#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("Small writes: group or send now?", ("Group them", "Send at once"), [
        ("Fewer packets", "Less delay", "TCP may wait briefly to group small writes."),
        ("Nagle's algorithm", "TCP_NODELAY", "An interactive program can turn the waiting off.")])
    d.chain("A quiet connection dies in the middle", [
        ("Idle link", "no data", "Your connection says nothing for a long time."),
        ("Firewall", "forgets it", "A box in the middle silently removes it."),
        ("Keepalive", "probe", "A small probe sent often enough keeps it alive."),
        ("Your setting", "shorter", "The default wait is hours, so set your own.")])
    d.chain("One lost piece holds the rest", [
        ("Piece 1", "arrives", "Piece 1 arrives."),
        ("Piece 2", "lost", "Piece 2 is lost."),
        ("Pieces 3, 4", "wait", "Later pieces arrive but must wait."),
        ("QUIC", "separate streams", "QUIC keeps other streams moving.")])
    d.end("Change one thing and measure", ["Fast Open: data in the handshake, for repeat visits.", "Half-close: stop sending, keep receiving."],
          "A bigger buffer may help a long path and do nothing on a short one.")


run(build)
