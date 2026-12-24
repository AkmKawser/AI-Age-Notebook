#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("One click", [("You click","a link","It feels like one action."),("Page appears","under a second","Many steps behind it."),("Slow or broken","which step?","The word network explains nothing.")])
    d.stack("Hidden work", [("Name","looked up",1,"Find the address."),("Connection","opened",2,"Reliable bytes."),("Keys","agreed",3,"Private."),("Files","fetched",4,"Then drawn.")])
    d.end("A map for problems", ["Know where time goes","Know where things fail","A common interview question"], "Do not fix the server if the name is wrong.")


run(build)
