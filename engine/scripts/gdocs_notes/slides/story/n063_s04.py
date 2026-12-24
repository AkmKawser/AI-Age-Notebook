#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Official names", [("DNS","query and response","Ask by name."),("TCP","reliable, in order","Loses nothing."),("TLS","stops spying and faking","Sealed envelope."),("HTTP","stateless","Each request stands alone.")])
    d.stack("Find the server", [("Own cache","maybe no network",4,"Fastest."),("Operating system","then",1,"Next."),("Resolver","asks others",2,"Root, top, authoritative."),("Gateway","ARP",3,"Local address is direct.")])
    d.chain("Connect and ask", [("TCP or QUIC","open","Address and port."),("TLS","keys and name","Certificate check."),("HTTP request","host, types, cookies","Ask.")])
    d.stack("Answer and draw", [("CDN, balancer, proxy","on the way",1,"Maybe."),("App, cache, database","builds",2,"The response."),("Status","maybe redirect",5,"Start again."),("Browser","parse, style, paint",3,"Page.")])
    d.end("Key idea", ["Name, route, connect, secure, ask, answer, draw","Caches and HTTP/3 change the steps"], "Check what your own browser did.")


run(build)
