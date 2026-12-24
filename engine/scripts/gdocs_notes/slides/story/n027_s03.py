#!/usr/bin/env python3
"""Story animation for note 0.27, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words for filtering", [("Firewall","filters traffic","Block inbound by default."),("ACL","ordered allow and deny","The first match often wins."),("Stateful","remembers connections","Replies are allowed."),("DMZ","public servers zone","Web in front, data behind.")])
    d.cards("Words for tunnels", [("VPN","private tunnel","Remote work."),("IPsec","at the IP layer","Office to office."),("WireGuard","small and modern","Laptop to office."),("NAT","rewrites addresses","It is not a security rule.")])
    d.cards("Words for the database", [("Bind address","where it listens","127.0.0.1 means only itself."),("Security group","cloud firewall","5432 from the app group."),("Private subnet","no direct entry","The database tier."),("TLS","encryption","sslmode verify-full.")])
    d.end("Least privilege", ["Default deny refuses the unlisted","Give only the access the job needs"], "Ask: who may knock, and from where?")


run(build)
