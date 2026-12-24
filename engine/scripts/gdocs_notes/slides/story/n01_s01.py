#!/usr/bin/env python3
"""Story animation for note 0.1, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("A photo is stuck on one computer", [
        ("Your photo", "on computer A", "You have a photo on your computer. Your colleague needs it on theirs."),
        ("USB stick", "you copy it", "With no network, you copy the photo onto a USB stick."),
        ("You walk", "across the room", "You walk to your colleague's desk with the stick."),
        ("Copy again", "on computer B", "You copy it again. One photo has now cost you a trip.")])
    d.chain("Now a bank with fifty branches", [
        ("Branch A", "money taken out", "A customer takes out money at one branch."),
        ("A bus", "takes a day", "A person carries the new balance to the other branches by bus."),
        ("Branch B", "old balance", "Until the bus arrives, another branch still shows the old balance."),
        ("Spent twice", "bank loses", "The customer can spend the same money twice.")])
    d.cols("A network sends the data instead", ("Carry it", "Send it"), [
        ("A person travels", "Only the data travels", "You stay at your desk. The data moves."),
        ("Takes hours or days", "Takes under a second", "Your branch sends the new balance to every branch at once.")])
    d.end("Why networks exist", ["People stay where they are.", "Data gets its own path.", "Everyone sees the new value quickly."],
          "A network replaces carrying with sending.")


run(build)
