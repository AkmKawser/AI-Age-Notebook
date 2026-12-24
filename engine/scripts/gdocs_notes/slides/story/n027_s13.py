#!/usr/bin/env python3
"""Story animation for note 0.27, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Quiet failures", [("Rule too wide","nothing until abused","Narrow the source."),("Rule too narrow","service breaks","Add the exact path."),("Stale access","former staff connect","Remove them."),("Shared account","no accountability","One each.")])
    d.cards("Common attacks", [("Port scan","probing doors","Close unused ports."),("SYN flood","half-open pile","SYN cookies."),("Man in middle","reads the path","Verify TLS."),("Password guessing","many tries","Rate limits.")])
    d.code("Stop a dangerous rule", ["source == '0.0.0.0/0'","and port in DATA_PORTS","-> refuse the release"], [(0,0,"Is it open to everyone?"),(1,1,"Is it a database port?"),(2,2,"Then the pipeline stops.")])
    d.end("Test what is refused", ["Try from outside, not only inside","Never scan what you do not own","Keep an emergency way in"], "A passing app proves nothing about strangers.")


run(build)
