#!/usr/bin/env python3
"""Story animation for note 0.4, section 11. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You write one line that sends data", [
        ("Your code", "write", "Your program writes to a socket."),
        ("Kernel", "copies", "The kernel, the core of your operating system, copies the bytes into a buffer."),
        ("TCP code", "cuts", "The kernel cuts the bytes into segments."),
        ("IP code", "next hop", "It looks in the routing table and picks the next hop."),
        ("Network card", "sends", "Your network card adds the check value and sends the frame.")])
    d.chain("A server receives a frame", [
        ("Frame type", "IPv4 or IPv6?", "The server reads the frame type first."),
        ("IP protocol", "6 TCP, 17 UDP", "Then it reads which transport is inside."),
        ("Port", "which socket?", "The destination port picks the socket."),
        ("Program", "gets data", "Your web program receives the bytes.")])
    d.cards("Thousands of users on one port", [
        ("You: 10.0.0.5", "port 53100", "You connect to port 443 from your port 53100."),
        ("Your second tab", "port 53101", "Your second tab uses another port, so the server can tell them apart."),
        ("A friend", "port 53100", "Your friend may use the same port, but has a different address.")])
    d.stack("Where each layer runs", [
        ("Your program", "application: you write this", 7, "You write only the top part."),
        ("Operating system", "transport and network", 4, "Your operating system does TCP and IP for you."),
        ("Network card", "link and physical", 2, "Your card handles frames and signals.")])
    d.end("Section 11 in one picture", ["One write call starts a chain of work.", "Each header points to the next handler.",
          "Know where a layer lives before you tune it."], "Tools such as ss, ip and Wireshark show each layer. Capture only what you may inspect.")


run(build)
