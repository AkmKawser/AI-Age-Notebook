#!/usr/bin/env python3
"""Story animation for note 0.23, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("When checks go wrong", [("No check","one in three fails","Add health checks."),("Too shallow","broken looks healthy","Test a real dependency."),("Too deep","all removed at once","Keep checks light.")])
    d.cards("When waiting goes wrong", [("Retry storm","load multiplies","Limit retries and add delay."),("Buffered events","arrive in bursts","Turn it off on that path."),("Huge buffers","memory runs out","Cap and count connections."),("No idle timeout","stuck connections","Set sensible timeouts.")])
    d.code("Prove it with a test", ["healthy['b'] = False","assert 'b' not in chosen","all down -> RuntimeError"], [(0,0,"You mark one server down."),(1,1,"No request may reach it."),(2,2,"With none left, say so clearly.")])
    d.end("Test on purpose", ["Stop one server during a load test","Use a deliberately slow client","Watch each server, not the average"], "Also check that the second balancer takes over.")


run(build)
