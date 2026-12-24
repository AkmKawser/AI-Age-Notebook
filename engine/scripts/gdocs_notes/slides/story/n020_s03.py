#!/usr/bin/env python3
"""Story animation for note 0.20, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words in certificate errors", [
        ("Encryption", "Scrambling", "Only key holders read it."),
        ("Symmetric key", "One shared key", "Fast."),
        ("Public/private", "A pair", "One shared, one secret."),
        ("Certificate", "Signed statement", "Who owns a key."),
        ("Authority", "Signs certificates", "Your browser trusts it."),
        ("Handshake", "Opening talk", "Sets up security."),
        ("Trust store", "Trusted authorities", "Already on your device."),
        ("SNI", "Site name, sent early", "Picks the certificate.")], colour=ACCENT)
    d.chain("A chain of trust", [
        ("Your cert", "your site", "Your certificate names your site."),
        ("Intermediate", "signs yours", "An intermediate signed it."),
        ("Root", "trusted", "A root signed the intermediate.")])
    d.end("Two kinds of keys", ["The key pair is slower, used at the start.", "The shared key is fast, used for the data."],
          "A signature proves who made something.")


run(build)
