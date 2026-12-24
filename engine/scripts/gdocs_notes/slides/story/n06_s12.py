#!/usr/bin/env python3
"""Story animation for note 0.6, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("A bounded queue", [
        "queue = asyncio.Queue(maxsize=2)", "dropped = []", 'for text in ["one", "two", "three"]:',
        "    if queue.full():", "        dropped.append(queue.get_nowait())", "    queue.put_nowait(text)",
        "while not queue.empty():", '    print(f"data: {queue.get_nowait()}")'], [
        (0, 0, "You allow only two waiting messages."),
        (3, 4, "Full: drop the oldest."),
        (5, 5, "Then add the newest."),
        (6, 7, "It prints two and three as events.")])
    d.cols("Which to drop?", ("Data", "When full"), [
        ("Positions, prices", "Drop oldest", "Only the latest matters."),
        ("Chat", "Close and refetch", "Nothing may vanish.")])
    d.end("Run it", ["python bounded_stream.py", "It reports that one was dropped."],
          "Backpressure in a few lines.")


run(build)
