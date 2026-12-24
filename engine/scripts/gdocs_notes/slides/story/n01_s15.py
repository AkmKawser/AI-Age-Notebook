#!/usr/bin/env python3
"""Story animation for note 0.1, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("Nobody invented it in one day", [
        ("1844", "Telegraph", "A message travels by wire from Washington to Baltimore."),
        ("1876", "Telephone", "Bell patents the telephone."),
        ("1964", "Packets", "Paul Baran describes sending small blocks over many paths."),
        ("1969", "ARPANET", "The first ARPANET message goes between two universities."),
        ("1976", "Ethernet", "Metcalfe and Boggs publish Ethernet for local networks."),
        ("1983", "TCP/IP", "ARPANET switches to TCP/IP."),
        ("1989", "The Web", "Tim Berners-Lee proposes the World Wide Web.")])
    d.chain("Net + work", [
        ("net", "knots and threads", "A net is knots joined by threads."),
        ("work", "a made structure", "Work means something that has been built."),
        ("network", "devices and links", "The devices are the knots. The links are the threads.")])
    d.cols("Do not mix these up", ("People say", "What it is"), [
        ("Network", "Any joined devices", "Two computers on one cable already count."),
        ("Internet", "A network of networks", "The Internet joins many networks."),
        ("Web", "Pages on the Internet", "The Web is one service that runs on the Internet.")])


run(build)
