#!/usr/bin/env python3
"""Story animation for note 0.20, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("Safe client defaults", [
        "import ssl", "context = ssl.create_default_context()",
        "print(context.verify_mode == ssl.CERT_REQUIRED)", "print(context.check_hostname)",
        "context.minimum_version = ssl.TLSVersion.TLSv1_2"], [
        (1, 1, "You load your system's trusted roots."),
        (2, 3, "Both checks are already on."),
        (4, 4, "Old versions are refused.")])
    d.code("A real connection", [
        "def fetch_version(host):", "    context = ssl.create_default_context()",
        "    with socket.create_connection((host, 443), timeout=5) as raw:",
        "        with context.wrap_socket(raw, server_hostname=host) as tls:",
        "            return tls.version()"], [
        (2, 2, "First a TCP connection."),
        (3, 3, "The name drives SNI and the name check."),
        (4, 4, "You get the agreed version.")])
    d.end("Pass the server name", ["It is what the certificate is checked against.", "It prints True, True, TLSv1_2."],
          "Run: python tls_defaults.py")


run(build)
