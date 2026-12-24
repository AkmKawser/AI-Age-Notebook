#!/usr/bin/env python3
"""Story animation for note 0.27, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Where you meet these", [("Home router","firewall","Watch open port forwarding."),("Cloud server","security group","Watch wide sources."),("Two offices","IPsec tunnel","Settings must match."),("Remote staff","VPN or proxy","No shared accounts."),("Services","mutual TLS","Remove unused rules.")])
    d.cards("Each product's switch", [("PostgreSQL","listen_addresses, pg_hba","One restarts, one reloads."),("MySQL","bind-address","The account names a source."),("MongoDB","bindIp, authorization","Turn it on."),("Redis","never expose","Built for trusted networks."),("Cloud database","public access off","Keep it off.")])
    d.end("Check your defaults", ["Caches and queues need it too","Older versions were more open"], "Read what your product really does.")


run(build)
