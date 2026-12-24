#!/usr/bin/env python3
"""Story animation for note 0.4, section 2. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You send a gift to a friend", [
        ("The gift", "a card inside", "You wrap a gift for your friend in another city and add a card."),
        ("A box", "name + desk", "You put it in a box and write your friend's name and desk number on it."),
        ("A sack", "city address", "The post office puts your box in a sack marked with the city."),
        ("A tag", "next depot", "The driver ties on a tag that names only the next depot."),
        ("It arrives", "open in reverse", "At the other end, people open the tag, then the sack, then the box.")])
    d.wrap("Your computer does the same", "Page?", [
        ("port", "which program?", 4, "Your computer writes a port number: it names the program, like the desk."),
        ("IP", "which computer?", 3, "It writes an IP address: it names the computer, like the city."),
        ("MAC", "next device?", 2, "It writes a MAC address: it names the next device, like the depot tag.")],
        "Your browser has a message to send. This is your gift.")
    d.cols("Each helper reads only one label", ("Post world", "Network world"), [
        ("The desk number", "Port: the server picks the program", "The receiving building reads the desk. Your server reads the port."),
        ("The city address", "IP address: routers pick the way", "Sorting offices read the city. Routers read the IP address."),
        ("The depot tag", "MAC address: replaced at every stop", "Each depot swaps the tag. Each router writes a new MAC address.")])
    d.cols("Where the story stops being true", ("A parcel", "Network data"), [
        ("Travels in one piece", "Cut into many pieces", "Your computer cuts big data into pieces that may take different paths."),
        ("Labels stay as written", "Routers change small fields", "Each router lowers a hop counter, and your home router may change an address.")])
    d.end("The gift story in one picture", ["You add a label for each helper.", "Each helper reads only its own label.",
          "Labels come off in reverse order."], "You do your job and trust the others to do theirs.")


run(build)
