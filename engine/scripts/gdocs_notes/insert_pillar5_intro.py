import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

TAB_ID = "t.p30lrnph23z8"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

H2_BG_RGB = ne.H2_BG_RGB
H2_BORDER = ne.H2_BORDER
H2_TEXT_RGB = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
CALLOUT_BG_RGB = ne.CALLOUT_BG_RGB
CALLOUT_BORDER = ne.CALLOUT_BORDER
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}

HIGHLIGHT_PHRASES = [
    "Messaging",
    "Queue",
    "Stream Processing",
    "asynchronous",
    "decoupling",
    "shock absorber",
    "data in motion",
    "sliding windows",
]

INTRO_H2 = "Pillar Overview: Understanding Messaging, Queues & Stream Processing"

INTRO_PARAS = [
    [
        ("Why this pillar matters so much:", True),
        (" When beginners build their first web app, every service talks to every other service synchronously—Service A sends an HTTP request to Service B and freezes, waiting for an answer. That works fine for 10 users, but collapses in large systems: if one downstream email or analytics service slows down for 5 seconds, every upstream API thread freezes and the whole site crashes. This pillar teaches you how ", False),
        ("Messaging", True),
        (", ", False),
        ("Queue", True),
        ("s, and ", False),
        ("Stream Processing", True),
        (" break that fragile chain so systems stay fast, decoupled, and resilient at massive scale.", False),
    ],
    [
        ("First, ", True),
        ("What ", True),
        ("Messaging", True),
        (" Is (Asynchronous Communication Without Waiting):", True),
        (" In simple words, ", False),
        ("Messaging", True),
        (" means one service packages a piece of information (called a message or event, like 'Order #901 was paid') and hands it off to a middleman broker instead of calling downstream services directly. Think of it like sending a text message instead of making a phone call: you hit Send and immediately move on with your day without waiting for the other person to pick up. Because the sender and receiver do not need to be online or fast at the exact same millisecond (", False),
        ("decoupling", True),
        ("), your checkout API returns '200 OK' to the shopper in 30 ms even if the receipt email takes 4 seconds to send. For example, when you buy a movie ticket online, the booking service publishes a single `TicketBooked` message, and three separate services—email, SMS, and loyalty points—react to it independently.", False),
    ],
    [
        ("Second, ", True),
        ("What a ", True),
        ("Queue", True),
        (" Is (The Shock Absorber and Task Distributor):", True),
        (" A ", False),
        ("Queue", True),
        (" is a waiting line (First-In, First-Out buffer) where a Producer drops tasks and a pool of Worker Consumers pulls one task at a time to process. In other words, a queue acts like a ", False),
        ("shock absorber", True),
        (" on a bumpy road: if 50,000 users suddenly upload videos at 8:00 PM when your video-encoding servers can only process 500 videos per minute, the queue safely holds all 50,000 jobs on disk/memory instead of crashing your servers, and workers chew through the line steadily until the spike clears. For example, YouTube uses queues to schedule heavy 4K video transcoding jobs, and Uber uses queues to send millions of push notifications without overwhelming mobile gateways.", False),
    ],
    [
        ("Third, ", True),
        ("What ", True),
        ("Stream Processing", True),
        (" Is (Computing on Live ", True),
        ("data in motion", True),
        ("):", True),
        (" Traditional databases wait until data sits still on disk and then run a slow nightly batch report at 2:00 AM. ", False),
        ("Stream Processing", True),
        (" flips that upside down: it continuously reads an endless river of live events (clicks, GPS pings, credit-card swipes) and calculates answers ", False),
        ("while the data is still moving", True),
        ("—often within milliseconds! Using tools like Apache Flink or Kafka Streams, stream processors group events into ", False),
        ("sliding windows", True),
        (" (e.g., 'count failed logins per IP in the last 60 seconds') or join two live streams together. For example, a bank's fraud engine uses stream processing to spot three card swipes in three different countries within 2 minutes and block the card instantly—not 24 hours later in a nightly report.", False),
    ],
    [
        ("Fourth, ", True),
        ("How Messaging, Queues, and Stream Processing Fit Together:", True),
        (" Together, these three ideas form the nervous system of modern High-Level Design. ", False),
        ("Messaging", True),
        (" defines how services talk without waiting (", False),
        ("asynchronous", True),
        (" events vs. direct calls); ", False),
        ("Queue", True),
        ("s store and balance work safely during traffic spikes; and ", False),
        ("Stream Processing", True),
        (" turns continuous event logs into real-time dashboards, alerts, and ML features. Below this overview, the 7 topics in this pillar walk you from basic task queues and Kafka's disk internals all the way to exactly-once delivery, Flink windows, Change Data Capture (CDC), and durable Temporal workflows.", False),
    ],
    [
        ("Key idea:", True),
        (" Messaging decouples services so they never wait on each other, Queues absorb traffic bursts and distribute jobs fairly, and Stream Processing computes real-time insights on continuous event streams as they happen.", False),
    ],
]


def main():
    p0 = SCRATCH / "msg_intro_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    # Idempotency check
    for el in body:
        if "paragraph" in el and ne.para_text(el).strip() == INTRO_H2:
            print("Pillar 5 Overview already exists! Skipping duplicate insert.")
            return

    cat_h2 = next((el for el in body if "paragraph" in el and "Pillar 5 Catalog" in ne.para_text(el)), None)
    assert cat_h2 is not None, "Could not find Pillar 5 Catalog H2!"
    insert_at = cat_h2["startIndex"]
    print(f"Inserting Pillar 5 Overview right before Catalog H2 at index {insert_at}...", flush=True)

    full_text = INTRO_H2 + "\n"
    meta = [(0, len(full_text), "h2", None)]
    for segs in INTRO_PARAS:
        rs = len(full_text)
        ptxt = "".join(s for s, _ in segs)
        full_text += ptxt + "\n"
        kind = "callout" if ptxt.startswith("Key idea:") else "body"
        meta.append((rs, len(full_text), kind, segs))

    reqs = [
        {"insertText": {"location": {"index": insert_at, "tabId": TAB_ID}, "text": full_text}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": insert_at, "endIndex": insert_at + len(full_text), "tabId": TAB_ID},
                "paragraphStyle": {
                    "namedStyleType": "NORMAL_TEXT",
                    "alignment": "START",
                    "spaceAbove": {"magnitude": 0, "unit": "PT"},
                    "spaceBelow": {"magnitude": 8, "unit": "PT"},
                },
                "fields": "namedStyleType,alignment,spaceAbove,spaceBelow,shading,borderLeft",
            }
        },
        {
            "updateTextStyle": {
                "range": {"startIndex": insert_at, "endIndex": insert_at + len(full_text), "tabId": TAB_ID},
                "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
                "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
            }
        },
    ]

    for rs, re_end, kind, segs in meta:
        s, e = insert_at + rs, insert_at + re_end
        if kind == "h2":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "namedStyleType": "HEADING_2",
                        "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}},
                        "borderLeft": H2_BORDER,
                        "spaceAbove": {"magnitude": 20, "unit": "PT"},
                        "spaceBelow": {"magnitude": 8, "unit": "PT"},
                    },
                    "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID},
                    "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": H2_TEXT_RGB}}},
                    "fields": "bold,foregroundColor",
                }
            })
        else:
            if kind == "callout":
                reqs.append({
                    "updateParagraphStyle": {
                        "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                        "paragraphStyle": {
                            "shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG_RGB}}},
                            "borderLeft": CALLOUT_BORDER,
                            "spaceAbove": {"magnitude": 4, "unit": "PT"},
                            "spaceBelow": {"magnitude": 10, "unit": "PT"},
                        },
                        "fields": "shading,borderLeft,spaceAbove,spaceBelow",
                    }
                })
            cur = s
            ptxt = ""
            for seg_txt, is_bold in segs:
                if is_bold and seg_txt:
                    reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": cur, "endIndex": cur + len(seg_txt), "tabId": TAB_ID},
                            "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                            "fields": "bold,foregroundColor",
                        }
                    })
                cur += len(seg_txt)
                ptxt += seg_txt
            if kind == "body":
                for phrase in HIGHLIGHT_PHRASES:
                    idx = ptxt.find(phrase)
                    if idx != -1:
                        reqs.append({
                            "updateTextStyle": {
                                "range": {"startIndex": s + idx, "endIndex": s + idx + len(phrase), "tabId": TAB_ID},
                                "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                                "fields": "backgroundColor",
                            }
                        })

    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / "msg_intro_ops.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {TAB_ID}'), flush=True)


if __name__ == "__main__":
    main()
