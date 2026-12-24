#!/usr/bin/env python3
"""Story animation for note 0.4, section 3. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Learn the words by sending one photo", [
        ("Layer", "one job", "You send a photo to Maya. Each layer on your phone does one job."),
        ("Service", "what it offers", "A lower layer offers a service: it carries the bytes for the layer above."),
        ("Interface", "the door", "Your app asks through a door called an interface, such as a socket."),
        ("Protocol", "shared rules", "Your phone and Maya's phone follow the same rules at each level.")])
    d.cards("What gets added to your photo", [
        ("Byte", "8 bits, like one letter", "Your photo is a long row of bytes."),
        ("Header", "label in front", "Your phone puts a label in front of the bytes. It is a header."),
        ("Trailer", "check at the end", "Your phone adds a check at the end so Maya's side can spot damage."),
        ("Decapsulation", "take labels off", "Maya's phone removes the labels before she sees the photo.")])
    d.cols("Do not mix these two up", ("Service", "Protocol"), [
        ("What a layer does for the layer above", "How two machines talk at one level", "A service points up the stack. A protocol points across to the other machine."),
        ("TCP promises bytes in order", "TCP's messages make that happen", "TCP promises your app ordered bytes, and its messages keep the promise.")])
    d.chain("Where your app plugs in", [
        ("Your app", "writes bytes", "Your app writes the photo into a socket."),
        ("Socket", "the doorway", "The socket is the doorway between your app and the network code."),
        ("Lower layers", "do the rest", "The layers below label the bytes and send them for you.")])


run(build)
