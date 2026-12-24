#!/usr/bin/env python3
"""Story animation for note 0.4, section 12. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    a = ['def wrap(payload, name, fields):', '    header = f"{name}[{fields}]|"', '    return header + payload',
         'def unwrap(data, name):', '    header, payload = data.split("|", 1)',
         '    if not header.startswith(name + "["):', '        raise ValueError("expected " + name)',
         '    return payload', 'segment = wrap("GET /news", "TCP", "dst=443")',
         'packet = wrap(segment, "IP", "dst=203.0.113.9")', 'frame = wrap(packet, "ETH", "dst=router")',
         'inner = unwrap(unwrap(frame, "ETH"), "IP")', 'print(unwrap(inner, "TCP"))']
    d.code("You wrap and unwrap a message in code", a, [
        (0, 2, "wrap puts a label in front and leaves your data as it was."),
        (3, 7, "unwrap checks the outer label and gives you what is inside."),
        (8, 10, "You wrap three times: TCP, then IP, then Ethernet."),
        (11, 12, "You unwrap in reverse, and the program prints GET /news.")])
    b = ['import struct', 'def parse_udp(data):', '    src, dst, length, check = struct.unpack("!HHHH", data[:8])',
         '    return {"src": src, "dst": dst, "length": length}', 'def parse_tcp(data):',
         '    src, dst, seq, ack, off, flags = struct.unpack("!HHIIBB", data[:14])',
         '    return {"src": src, "dst": dst, "seq": seq, "ack": ack,',
         '            "header": (off >> 4) * 4, "flags": flags}']
    d.code("Real headers are numbers, not text", b, [
        (1, 3, "Your code reads the 8 bytes of a UDP header as four numbers."),
        (4, 5, "For TCP, it reads ports, sequence, ack, length and flags."),
        (6, 7, "It returns the header length and the flags."),
        (0, 0, "The struct module turns bytes into numbers for you.")])
    d.end("Section 12 in one picture", ["Wrap from the inside out.", "Unwrap from the outside in.",
          "The last label added comes off first."], "Run both programs yourself and compare the output.")


run(build)
