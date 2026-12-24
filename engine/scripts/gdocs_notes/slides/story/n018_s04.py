#!/usr/bin/env python3
"""Story animation for note 0.18, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("You open shop.example.com", ("Your device", "Resolver"), [
        (0, "Address of shop.example.com?", "Your device asks one question."),
        (1, "203.0.113.10, TTL 300", "The resolver does the whole search and answers.")])
    d.chain("What the resolver walks", [
        ("Root", "ask com", "The root says where com is."),
        ("com server", "ask example", "com says where example.com is."),
        ("Owner server", "here it is", "The owner's server gives the address."),
        ("Cache", "keep by TTL", "The resolver keeps a copy.")])
    d.cards("Records say different things", [
        ("A / AAAA", "IPv4 / IPv6 address", "Send visitors to your server."),
        ("CNAME", "An alias", "One name points to another."),
        ("MX", "Mail servers", "Where your email goes."),
        ("NS", "Who is responsible", "Delegates a zone."),
        ("TXT", "Text proof", "Ownership and mail rules."),
        ("SOA", "Zone facts", "Also how long to keep a missing name.")], colour=ACCENT)
    d.end("Remember", ["The resolver searches.", "The owner's server has the answer.", "TTL says how long to remember it."],
          "Port 53, mostly UDP. A CNAME cannot sit at the top of a zone.")


run(build)
