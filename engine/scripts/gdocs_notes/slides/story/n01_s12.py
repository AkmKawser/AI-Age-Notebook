#!/usr/bin/env python3
"""Story animation for note 0.1, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("server.py waits and answers", [
        "import socket", "", "with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:",
        "    server.bind((\"127.0.0.1\", 5000))", "    server.listen()", "    conn, address = server.accept()",
        "    with conn:", "        data = conn.recv(1024)", "        conn.sendall(data.upper())"], [
        (2, 2, "You create a socket: AF_INET means Internet address, SOCK_STREAM means TCP."),
        (3, 4, "Your server claims port 5000 and says it is ready."),
        (5, 5, "It waits here until a client arrives."),
        (7, 8, "It reads your words and sends them back in capitals.")])
    d.code("client.py asks", [
        "import socket", "", "with socket.create_connection((\"127.0.0.1\", 5000), timeout=3) as client:",
        "    client.sendall(b\"hello\")", "    print(client.recv(1024).decode())"], [
        (2, 2, "Your client connects, and gives up after three seconds."),
        (3, 3, "It sends hello."), (4, 4, "It prints the reply: HELLO.")])
    d.seq("The talk between them", ("client.py", "server.py"), [
        (0, "connect", "The client connects."), (0, "hello", "It sends hello."),
        (1, "HELLO", "The server answers in capitals."), (0, "close", "The client closes.")])
    d.end("Every network program", ["Connect", "Send", "Receive", "Close"], "Run server.py first, then client.py.")


run(build)
