#!/usr/bin/env python3
"""Story animation for note 0.27, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Network questions", [("Stateful firewall?","tracks and allows replies","Memory of connections."),("Where is the database?","data zone, narrow","No public door."),("VPN or TLS?","all traffic or one","Say which you need."),("What is Zero Trust?","verify every request","Assume breach."),("Is NAT a firewall?","no","Say it plainly.")], quiz=True)
    d.cards("Database questions", [("Limit a breach?","segment, least privilege","Keep damage small."),("Bind address?","where it listens","Loopback or private."),("Timeout or refused?","firewall or nothing","Two different walls."),("Verify certificates?","avoid an impostor","Check the name."),("Least privilege?","only needed rights","Nothing more.")], quiz=True)
    d.end("A strong answer", ["List public entry points first","Explain the path to the data","Say what you monitor and rotate"], "Include how an engineer gets in during an incident.")


run(build)
