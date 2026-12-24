#!/usr/bin/env python3
"""Story animation for note 0.12, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Where the work is done", [("TCP","in the kernel","Everywhere, slow to change."),("QUIC","in the app, over UDP","Evolves with releases."),("RDMA","in the card","Very fast."),("Data centre control","early switch marks","Before loss happens.")])
    d.chain("One service, three transports", [("Phone","QUIC","Lossy mobile links."),("Inside","TCP","Simple and known."),("Storage","RDMA","Node to node.")])
    d.end("Control against effort", ["Move work where you can change it","QUIC avoids one loss blocking all"], "Choose by cost.")


run(build)
