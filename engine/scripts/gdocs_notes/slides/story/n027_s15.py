#!/usr/bin/env python3
"""Story animation for note 0.27, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Why these names", [("Firewall","wall that stops fire","It stops spread."),("VPN","private without cables","Virtual and private."),("Bastion","a fortification","It takes the attack."),("pg_hba","host based","The host decides the rule.")])
    d.timeline("How it grew", [("1988","Morris worm","Trouble spreads fast."),("1994","Firewalls","Products become common."),("1998","IPsec","RFC 2401."),("1999","TLS 1.0","RFC 2246."),("2010","Zero Trust","The term spreads."),("2018","TLS 1.3","RFC 8446."),("2020","NIST 800-207","Guidance arrives.")])
    d.end("An older idea", ["Least privilege was stated in 1975","Early firewalls saw only ports"], "Verify years in the sources.")


run(build)
