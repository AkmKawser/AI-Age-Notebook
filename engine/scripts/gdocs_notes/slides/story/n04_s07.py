#!/usr/bin/env python3
"""Story animation for note 0.4, section 7. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("The parts you meet at every level", [
        ("Layer", "one job", "Each layer on your computer does one job."),
        ("Header", "a label", "The layer writes a label for the other side."),
        ("Payload", "what it carries", "It carries whatever came from above, unchanged."),
        ("Interface", "the door", "The layer above asks through a door and never sees the inside."),
        ("Peer", "same layer there", "Only the same layer on the server reads that label.")])
    d.chain("What one frame carries", [
        ("Ethernet", "14 bytes", "Your computer adds 14 bytes to reach the next device."),
        ("IP", "20+ bytes", "It adds at least 20 bytes to reach the server."),
        ("TCP", "20+ bytes", "It adds at least 20 bytes to reach the program in order."),
        ("Your data", "about 1460", "About 1460 bytes are left for your own data."),
        ("Check", "4 bytes", "Four bytes at the end let the next device spot damage.")])
    d.stack("Seven jobs for one visit to google.com", [
        ("7 Application", "Chrome asks with HTTPS", 7, "You type google.com. HTTPS asks for the page."),
        ("6 Presentation", "translate, compress, encrypt", 6, "Your computer turns the text into codes, shrinks them and locks them."),
        ("5 Session", "open, keep apart, close", 5, "Your computer keeps Chrome's conversation apart from Outlook's."),
        ("4 Transport", "segments, TCP or UDP", 4, "It cuts the data into segments for one program."),
        ("3 Network", "packets, IP, routers", 3, "Routers choose a way to Google by IP address."),
        ("2 Data link", "frames, MAC, switches", 2, "A switch delivers the frame inside your network."),
        ("1 Physical", "bits: copper, light, radio", 1, "Your network card turns the bits into signals.")])
    d.cards("Layer 7: the program and its protocol", [
        ("You send email", "SMTP, IMAP, POP3", "Outlook speaks the mail protocols for you."),
        ("You browse", "HTTP, HTTPS", "Chrome asks for pages with HTTPS."),
        ("You log in remotely", "SSH, old Telnet", "PuTTY speaks SSH. Telnet sends without encryption.")])
    d.chain("Layer 6: your computer sends the word Hi", [
        ("Hi", "what you see", "You type Hi."),
        ("72 105", "ASCII codes", "Your computer turns the letters into numbers."),
        ("Smaller", "compressed", "It packs the numbers into fewer bytes."),
        ("Locked", "encrypted", "It locks them, so others on the way cannot read them."),
        ("Back to Hi", "reverse steps", "The other side unlocks, unpacks and reads the letters again.")])
    d.cards("Layer 5: three ways to talk", [
        ("A radio station", "Simplex: one way", "The station talks and you only listen."),
        ("A walkie-talkie", "Half duplex: take turns", "You wait until your friend stops, then talk."),
        ("A phone call", "Full duplex: both at once", "You and your friend can speak at the same moment.")], quiz=True)
    d.chain("Layer 4: you download a 1 GB file", [
        ("1 GB file", "on the server", "You click Download."),
        ("Cut", "segments", "The server cuts the file into a great many segments."),
        ("Number", "1, 2, 3", "It numbers them and writes your program's port."),
        ("Check", "any missing?", "Your computer spots a missing number, and the server sends that piece again."),
        ("Join", "whole file", "Your computer puts the pieces in order."),
        ("Pace", "not too fast", "Buffering and the window stop the server from flooding your computer.")])
    d.cols("Layer 4: two kinds of post", ("TCP: certified mail", "UDP: stamp and hope"), [
        ("Three messages open it", "Just send", "With TCP, your computer and the server greet each other first."),
        ("Arrival is confirmed", "Nobody reports back", "With UDP, your computer never learns whether it arrived."),
        ("Lost pieces are resent", "Lost stays lost", "You pick TCP when every byte matters.")])
    d.chain("Layer 3: your packet finds another city", [
        ("Segment", "from above", "Your computer has a segment for a far server."),
        ("Add IPs", "from and to", "It writes your IP address and the server's IP address."),
        ("Router", "next step", "Your router reads the destination and picks the next router."),
        ("More routers", "same IPs", "Router after router passes the packet on."),
        ("Server", "it is mine", "The server sees its own address and keeps the packet.")])
    d.cards("Layer 3: how routers know the way", [
        ("A person types it", "static route", "An admin writes a route into the router by hand."),
        ("Routers tell each other", "RIP, OSPF, EIGRP", "A router sends its neighbours news about paths."),
        ("Are you there?", "ICMP, used by ping", "You run ping, and the far machine answers.")])
    d.chain("Layer 2: laptop one sends to laptop two", [
        ("Laptop 1", "writes MACs", "Laptop one writes both hardware addresses on a frame."),
        ("Wait", "medium free?", "It listens and waits until the cable or air is free."),
        ("Switch", "looks in table", "The switch looks up laptop two in its CAM table."),
        ("One port", "only there", "The switch sends the frame out of that one port."),
        ("Laptop 2", "checks it", "Laptop two checks for damage and drops a broken frame.")])
    d.cols("Layer 2: two people talk at once", ("Cable: CSMA/CD", "Wi-Fi: CSMA/CA"), [
        ("Listen, then send", "Listen, then wait a bit", "Your device listens before it sends."),
        ("Crash heard: stop", "Cannot hear a crash", "A radio cannot easily hear a crash while it sends."),
        ("Wait, try again", "Receiver confirms", "Random waiting stops two devices from starting together again.")])
    d.cards("Layer 1: your bits become something real", [
        ("Copper cable", "electricity", "Your network card sends pulses of electricity."),
        ("Fiber cable", "light", "A fiber link sends flashes of light."),
        ("Wi-Fi", "radio waves", "Your laptop sends radio waves."),
        ("A hub", "repeats to all", "A hub copies the signal to every port and reads no address.")])
    d.end("Seven layers in one breath", ["Please Do Not Throw Sausage Pizza Away", "Physical, Data link, Network, Transport",
          "Session, Presentation, Application"], "Say the sentence and you have the seven layers from the bottom up.")


run(build)
