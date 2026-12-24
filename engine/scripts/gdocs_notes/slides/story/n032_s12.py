#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("A tiny server", [
        "class Handler(BaseHTTPRequestHandler):", "    def do_GET(self):",
        "        body = b\"hello from the server\"", "        self.send_response(200)",
        "        self.send_header(\"Content-Type\", \"text/plain\")",
        "        self.send_header(\"Content-Length\", str(len(body)))",
        "        self.end_headers()", "        self.wfile.write(body)"], [
        (1, 2, "When you ask with GET, it prepares a body."),
        (3, 5, "It sends the status and headers first."),
        (6, 7, "Then it sends the body.")])
    d.code("Your client reads it", [
        "with urllib.request.urlopen(url, timeout=5) as reply:",
        "    print(reply.status, reply.headers[\"Content-Type\"])",
        "    print(reply.read().decode())"], [
        (0, 0, "You connect, and never wait for ever."),
        (1, 1, "You read the status and a header."),
        (2, 2, "Then you read the body.")])
    d.end("Every reply starts with a status", ["It prints 200 text/plain and the message.", "It runs on your own machine."],
          "Run: python http_demo.py")


run(build)
