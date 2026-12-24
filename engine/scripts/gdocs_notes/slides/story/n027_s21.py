#!/usr/bin/env python3
"""Story animation for note 0.27, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [("Default deny?","refuse the unlisted","The safe start."),("Stateful adds?","connection memory","Replies pass."),("VPN protects?","between two points","Not the machines."),("Trusts no location?","Zero Trust","Check every request."),("Never expose to?","the whole internet","The database.")], quiz=True)
    d.cards("Now the database", [("First step after exposure?","close, then rotate","Then read logs."),("Everybody means?","0.0.0.0/0","Every address."),("PostgreSQL rules file?","pg_hba.conf","Host based."),("Which line wins?","the first match","Order matters."),("TLS proves the server?","no","Verify the certificate.")], quiz=True)
    d.end("Practise", ["Add a database port rule and predict","Find where your local database listens","Confirm public access is off"], "Draw zones and a rule for each arrow.")


run(build)
