#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("The server side", [
        "import socket", "import threading", "", "server = socket.socket()",
        "server.bind((\"127.0.0.1\", 0))", "server.listen()", "port = server.getsockname()[1]", "",
        "def serve():", "    conn, addr = server.accept()", "    with conn:",
        "        while data := conn.recv(1024):", "            conn.sendall(data.upper())"], [
        (3, 6, "Your program creates a listening socket on a free port of your own machine."),
        (9, 9, "accept() takes one caller from the queue."),
        (11, 12, "It echoes the bytes in capitals until the caller closes.")])
    d.code("The client side", [
        "worker = threading.Thread(target=serve)", "worker.start()", "",
        "with socket.create_connection((\"127.0.0.1\", port), timeout=5) as client:",
        "    client.sendall(b\"hello tcp\")", "    print(client.recv(1024).decode())",
        "worker.join()", "server.close()"], [
        (0, 1, "The server runs in the background."),
        (3, 3, "Connect does the handshake, and gives up after five seconds."),
        (4, 5, "You send, read the answer and print HELLO TCP.")])
    d.end("Listen, connect, accept, talk, close", ["One recv may return only part of a message.", "Real code loops until it has the full length."],
          "Run: python tcp_echo.py")


run(build)
