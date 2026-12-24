#!/usr/bin/env python3
"""Story animation for note 0.18, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("A caching resolver in a few lines", [
        "ZONE = {\"shop.example.com\": (\"203.0.113.10\", 300)}", "cache = {}", "",
        "def resolve(name, now):", "    if name in cache and cache[name][1] > now:",
        "        return cache[name][0], \"cache\"", "    address, ttl = ZONE[name]",
        "    cache[name] = (address, now + ttl)", "    return address, \"authoritative\""], [
        (0, 1, "The owner's record with its TTL, and the resolver's cache."),
        (4, 5, "While the timer runs, the copy is used."),
        (6, 8, "Otherwise it asks the owner and starts a new timer.")])
    d.code("The owner changes the record", [
        "print(resolve(\"shop.example.com\", 0))", "print(resolve(\"shop.example.com\", 100))",
        "ZONE[\"shop.example.com\"] = (\"203.0.113.20\", 300)",
        "print(resolve(\"shop.example.com\", 200))", "print(resolve(\"shop.example.com\", 301))"], [
        (0, 1, "First you ask the owner, then you are served from cache."),
        (2, 3, "The record changed, but you still see the old address."),
        (4, 4, "After 300 seconds you see the new one.")])
    d.code("Ask your own computer", [
        "def addresses(name):", "    found = socket.getaddrinfo(name, 443, proto=socket.IPPROTO_TCP)",
        "    return sorted({item[4][0] for item in found})", "", "print(addresses(\"localhost\"))",
        "try:", "    addresses(\"name.invalid\")", "except socket.gaierror:", "    print(\"that name does not exist\")"], [
        (0, 2, "It asks for every address of a name."),
        (4, 4, "localhost is your own machine."),
        (5, 8, "A .invalid name never exists, so handle the error.")])
    d.end("Always handle a failed lookup", ["The owner cannot force a change early.", "Wait for the timer."],
          "Run: python resolve.py")


run(build)
