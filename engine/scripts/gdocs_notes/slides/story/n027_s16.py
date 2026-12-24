#!/usr/bin/env python3
"""Story animation for note 0.27, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The night calls", [("Open data port","whole data set","Close, rotate, investigate."),("Leaked key","odd sources","Revoke and reissue."),("Full table","new users fail","Filter floods."),("Over strict rule","app times out","Roll it back."),("Expired certificate","all clients fail","Renew and reload.")])
    d.chain("A data incident", [("Cut access","stop the leak","If data may be leaving."),("Keep logs","evidence","Do not delete."),("Rotate secrets","then tell people","The law may require it.")])
    d.end("Before 3 AM", ["Know if a dead firewall blocks or allows","Keep a separate management path","Alert on new public rules"], "Keep backups where the attacker cannot reach.")


run(build)
