#!/usr/bin/env python3
"""Story animation for note 0.4, section 4. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("What the official words mean", [
        ("OSI model", "a seven-floor map", "The OSI model is a map that says which job happens on which floor."),
        ("Encapsulation", "envelope in envelope", "On the way down, your computer puts the data in one envelope after another."),
        ("PDU", "one layer's unit", "PDU is the name for the piece of data that one layer handles.")])
    d.stack("Seven floors, top to bottom", [
        ("7 Application", "Data: your browser asks with HTTP", 7, "Floor 7: your browser asks for the page."),
        ("6 Presentation", "Data: TLS locks it", 6, "Floor 6: your computer translates, shrinks and locks the request."),
        ("5 Session", "Data: one conversation", 5, "Floor 5: your computer keeps this conversation apart from others."),
        ("4 Transport", "Segment: TCP or UDP", 4, "Floor 4: your computer cuts the data into segments for one program."),
        ("3 Network", "Packet: IP, routers", 3, "Floor 3: your computer writes the server's IP address."),
        ("2 Data link", "Frame: Ethernet, Wi-Fi, switches", 2, "Floor 2: your computer addresses the next device on your network."),
        ("1 Physical", "Bits: cable, radio", 1, "Floor 1: your network card sends the bits.")])
    d.cols("Two maps of the same work", ("OSI: seven", "TCP/IP: five"), [
        ("Application, Presentation, Session", "Application", "TCP/IP puts the top three OSI floors into one."),
        ("Transport", "Transport", "Both maps keep a transport floor."),
        ("Network", "Internet", "OSI says network. TCP/IP says Internet."),
        ("Data link, Physical", "Link, Physical", "Some books join these two and count four floors.")])
    d.wrap("Going down: your computer wraps", "GET /", [
        ("TCP", "which program?", 4, "The transport layer on your computer adds a TCP header."),
        ("IP", "which computer?", 3, "The network layer adds an IP header."),
        ("Frame", "next device?", 2, "The data link layer adds a frame header in front and a check at the end.")],
        "Your browser writes: please give me your home page.", tail="check")
    d.wrap("Going up: the server unwraps", "GET /", [
        ("TCP", "", 4, "The server's transport layer reads the port and removes the TCP header."),
        ("IP", "", 3, "Its network layer checks the address and removes the IP header."),
        ("Frame", "", 2, "Its data link layer removes the frame.")], "", remove=True,
        done="The web program gets your request")
    d.cards("A port names one program", [
        ("Port 443", "web server", "The server program waits on port 443."),
        ("Port 53100", "your browser tab", "Your browser picks a temporary port for this connection."),
        ("0 to 65535", "all possible ports", "A port is only a number, from 0 to 65535.")])
    d.cols("Two ways to ship the data", ("UDP: 8 bytes", "TCP: 20 to 60 bytes"), [
        ("Two ports", "Two ports", "Both write which program sends and which receives."),
        ("Length and checksum", "Checksum", "Both let the receiver notice damaged bytes."),
        ("No numbering", "Sequence and ack numbers", "TCP numbers your bytes, so the server can ask for lost ones."),
        ("No pacing", "Window: how much may wait", "With TCP, the receiver tells your computer how much it can take.")])
    d.chain("The six TCP flags", [
        ("SYN", "start", "Your computer sends SYN to open a connection."),
        ("ACK", "got it", "ACK says: the acknowledgment number here is valid."),
        ("FIN", "I am done", "FIN closes one direction."),
        ("RST", "stop now", "RST cuts the connection at once."),
        ("PSH", "hand it over", "PSH asks the receiver to deliver the data promptly."),
        ("URG", "urgent", "URG marks urgent data.")])
    d.end("Section 4 in one picture", ["Each layer does one job.", "Going down, your computer adds labels.",
          "Going up, the server removes them.", "A map for thinking, not separate boxes."],
          "A part that reads only addresses cannot choose a server by the page you asked for.")


run(build)
