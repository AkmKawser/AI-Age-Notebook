#!/usr/bin/env python3
"""Story animation for note 0.28, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Inside the machine", [("Socket buffers","in flight",1,"How much can travel."),("Congestion control","window growth",2,"Kernel decides."),("Network card","offload",3,"Processing cost."),("Queue discipline","who goes first",4,"And how long."),("Your threads","reading speed",5,"A slow reader slows all.")])
    d.cards("Details that bite", [("MSS","segment size","Tunnels can stall."),("Nagle","holds small writes","Adds delay."),("Delayed ACK","waits to confirm","With Nagle, pauses."),("PMTUD","largest packet","Blocked ICMP breaks it."),("TCP Fast Open","early data","Support varies.")])
    d.stack("A connection pool", [("Ask","borrow",1,"A caller needs one."),("Idle one?","lend at once",2,"Fast."),("Room to grow","open new",3,"Under the limit."),("Limit hit","queue and timeout",4,"Wait."),("Return","or discard",5,"Failed ones go.")])
    d.end("Size by measuring", ["Too small queues callers","Too large overloads the server","Too many short connections use up ports"], "QUIC does not widen a crowded road.")


run(build)
