#!/usr/bin/env python3
"""Story animation for note 0.4, section 5. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Grow a network, one problem at a time", [
        ("Two computers", "one wire", "You join two computers with one wire and send bits."),
        ("A third joins", "who is it for?", "A third computer joins, so your frame must name one hardware address."),
        ("Another city", "far away", "Your friend is on another network, so you add an IP address."),
        ("Many apps", "which one?", "Your friend runs a browser, mail and a game, so you add a port."),
        ("Lost pieces", "resend", "Some pieces get lost, so TCP numbers them and sends them again."),
        ("Meaning", "HTTP", "Both programs must understand the words, so they use HTTP.")])
    d.wrap("Each problem added one label", "GET /", [
        ("TCP port", "which program?", 4, "The port and TCP solve the many apps problem."),
        ("IP", "which computer?", 3, "The IP address solves the far away problem."),
        ("MAC", "who on this wire?", 2, "The hardware address solves the shared wire problem.")],
        "You start with the words: an HTTP request.")
    d.cards("One question, one layer", [
        ("Who on this wire?", "MAC, link layer", "A switch reads the MAC address."),
        ("Which computer?", "IP, network layer", "A router reads the IP address."),
        ("Which program?", "Port, transport", "The server reads the port."),
        ("What is being asked?", "HTTP, application", "The web program reads the HTTP request.")], quiz=True)
    d.chain("The server cuts a 3000-byte reply", [
        ("3000 bytes", "one reply", "The server has a 3000-byte reply for you."),
        ("Segment 1", "up to 1460", "It puts the first 1460 bytes in one frame."),
        ("Segment 2", "up to 1460", "It puts the next 1460 bytes in a second frame."),
        ("Segment 3", "the last 80", "It sends the last 80 bytes in a third frame.")])


run(build)
