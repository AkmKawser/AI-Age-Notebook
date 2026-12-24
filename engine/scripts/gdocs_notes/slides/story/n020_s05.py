#!/usr/bin/env python3
"""Story animation for note 0.20, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your website grows safer", [
        ("Plain HTTP", "readable", "Your passwords can be read on open Wi-Fi."),
        ("Certificate", "HTTPS", "You add a certificate."),
        ("Redirect + HSTS", "HTTPS only", "Nobody can push visitors back to plain.")])
    d.chain("Then operations", [
        ("Renew by hand", "fails", "One holiday, you forget."),
        ("Automate", "ACME", "Now renewal is automatic."),
        ("mTLS", "services", "Your inner services check each other."),
        ("Manage", "many keys", "At scale you manage and rotate centrally.")])
    d.end("The need grows", ["First privacy.", "Then identity.", "Then management."],
          "Each stage closes a gap.")


run(build)
