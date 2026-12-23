"""Note 0.0.1 What Is a Network? (Concept, Brain-First 22 steps, Rule 105)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import alex_xu_diagrams as ax  # noqa: E402

TITLE = "0.0.1 What Is a Network?"
SUBTITLE = "Networking, Beginner level. Devices, paths and rules, from zero."
FILE = "0.0.1 What Is a Network.docx"


# ---------------- diagram helpers ----------------
ICONS = {
    "laptop": '<rect x="-15" y="-13" width="30" height="20" rx="2"/><path d="M-21 13H21"/>',
    "phone": '<rect x="-9" y="-17" width="18" height="34" rx="3"/><path d="M-3 12H3"/>',
    "router": '<rect x="-18" y="0" width="36" height="14" rx="3"/><path d="M-10 0L-15 -15M10 0L15 -15M-10 7h1M0 7h1"/>',
    "switch": '<rect x="-19" y="-10" width="38" height="20" rx="3"/><path d="M-12 2h4M-2 2h4M8 2h4"/>',
    "server": '<rect x="-13" y="-17" width="26" height="34" rx="3"/><path d="M-13 -5H13M-13 6H13M-7 -11h1M-7 0h1M-7 11h1"/>',
    "printer": '<path d="M-11 -6V-16H11V-6M-11 8H-18V-6H18V8H11M-11 3H11V16H-11Z"/>',
    "person": '<circle cx="0" cy="-9" r="7"/><path d="M-14 16Q-14 1 0 1Q14 1 14 16"/>',
    "cloud": '<path d="M-13 11H13C22 11 22 -3 11 -3C10 -17 -11 -17 -11 -3C-22 -3 -22 11 -13 11Z"/>',
    "card": '<rect x="-17" y="-11" width="34" height="20" rx="2"/><rect x="-9" y="-5" width="10" height="8"/><path d="M-10 9v6M-3 9v6M4 9v6"/>',
    "code": '<path d="M-8 -10L-18 0L-8 10M8 -10L18 0L8 10M4 -14L-4 14"/>',
}
KEYWORDS = (("Printer", "printer"), ("phone", "phone"), ("Phone", "phone"), ("Laptop", "laptop"), ("laptop", "laptop"),
            ("Computer", "laptop"), ("Desktop", "laptop"), ("card", "card"), ("Switch", "switch"), ("router", "router"),
            ("Router", "router"), ("server", "server"), ("Server", "server"), ("person", "person"), ("You", "person"),
            ("Friend", "person"), ("Users", "person"), ("rovider", "cloud"), ("Program", "code"), (".py", "code"))


def _wrap(text, width, size):
    limit, lines, cur = max(5, int(width / (size * 0.53))), [], ""
    for word in text.split():
        if cur and len(cur) + len(word) + 1 > limit:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def box(cx, cy, text, w=190, h=62, color="#0D9488", fill="#FFFFFF"):
    h = max(h, 74)
    icon = next((ICONS[v] for k, v in KEYWORDS if k in text), None)
    if icon and w < 170:  # narrow box: icon on top, label under it
        h = max(h, 104)
    top = icon is not None and h >= 100
    size = 21
    lines = _wrap(text, w - (64 if icon and not top else 14), size)
    out = f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{color}" stroke-width="3"/>'
    tx, ty = cx, cy - (len(lines) - 1) * 12 + 7
    if icon:
        ix, iy = (cx, cy - h / 2 + 30) if top else (cx - w / 2 + 29, cy)
        out += (f'<g transform="translate({ix},{iy})" fill="none" stroke="{color}" stroke-width="2.4" '
                f'stroke-linecap="round" stroke-linejoin="round">{icon}</g>')
        if top:
            ty += 22
        else:
            tx = cx + 23
    for i, line in enumerate(lines):
        out += note(tx, ty + i * 24, line, size, "#1E293B", 700)
    return out


def note(x, y, text, size=20, color="#475569", weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" paint-order="stroke" stroke="#FFFFFF" stroke-width="3">{text}</text>')


def arr(x1, y1, x2, y2, label="", step=None, **kw):
    dx, dy = kw.pop("label_dx", 0), kw.pop("label_dy", None)
    out = ax.arrow(x1, y1, x2, y2, step=step, **kw)
    if label:
        upright = abs(x2 - x1) < 5
        x = (x1 + x2) / 2 + dx + (60 if upright else 0)
        y = (y1 + y2) / 2 + (dy if dy is not None else (6 if upright else (-24 if step else -12)))
        out += note(x, y, label, 19, kw.get("color", "#334155"), 700)
    return out


RED, GREEN, BLUE, PURPLE = "#DC2626", "#16A34A", "#2563EB", "#7C3AED"

D = {}

D["d01_home"] = (
    ax.tier_box(30, 90, 640, 420, "Your home") +
    box(130, 160, "Laptop", 170) + box(130, 270, "Phone", 170) +
    box(130, 420, "Printer", 170) +
    box(470, 300, "Home router", 200, 90, PURPLE, "#FAF5FF") +
    arr(218, 160, 366, 272, "Wi-Fi radio", bidirectional=True, label_dx=30) +
    arr(218, 270, 366, 298, "Wi-Fi", bidirectional=True, label_dy=24) +
    arr(215, 420, 365, 330, "cable", bidirectional=True, label_dy=28) +
    box(850, 300, "Internet provider", 220, 90, BLUE, "#EFF6FF") +
    arr(575, 300, 735, 300, "fibre or phone line", bidirectional=True),
    "A home network as you can see and touch it",
    "Start at the left side, where your own devices are. Follow each line to the router in the middle, then follow the last line out of the house to the provider.",
    "The dashed box is your home. The laptop and phone are devices that people use, and the printer is a device that only does printing. "
    "The home router (a small plastic box with antennas and network sockets) joins them. The provider (the company you pay for Internet) is outside the house. "
    "First, the radio line shows Wi-Fi, which carries data through the air. Second, the cable line carries data as electrical signals through copper. "
    "Third, the line leaving the house carries everything to the provider. Without it: if the router is switched off, the devices cannot reach each other or the Internet. "
    "Takeaway: a network is real equipment joined by real paths.")

D["d02_problem"] = (
    note(250, 100, "Without a network", 24, RED, 700) +
    box(100, 260, "Computer A", 150) + box(400, 260, "Computer B", 150) +
    box(250, 450, "A person with a USB stick", 290, 62, RED) +
    arr(100, 318, 185, 408, "copy", 1, label_dx=-45) + arr(315, 408, 400, 318, "walk and copy", 2, label_dx=85) +
    '<line x1="500" y1="90" x2="500" y2="510" stroke="#CBD5E1" stroke-width="3"/>' +
    note(750, 100, "With a network", 24, GREEN, 700) +
    box(600, 260, "Computer A", 150) + box(900, 260, "Computer B", 150) +
    arr(678, 260, 822, 260, "send", 1, color=GREEN) +
    note(750, 420, "Seconds, any distance, any hour", 21, GREEN, 700),
    "Moving a file before and after a network",
    "Read the left half first, then the right half. Count the numbered steps on each side and notice who does the work.",
    "On the left, Computer A and Computer B have no path between them, so a person with a USB stick (a small memory device you plug in) must be the path. "
    "First, the person copies the file from A. Second, the person walks to B and copies it again. On the right, one arrow carries the file directly. "
    "Without it: every share costs a person's time, and two cities apart it costs days. Takeaway: a network replaces carrying with sending.")

D["d03_analogy"] = (
    note(500, 90, "Postal service", 22, PURPLE, 700) +
    box(110, 160, "You", 150, 62, PURPLE) + box(370, 160, "Post office", 180, 62, PURPLE) +
    box(640, 160, "Sorting centre", 200, 62, PURPLE) + box(890, 160, "Friend", 150, 62, PURPLE) +
    arr(187, 160, 278, 160, "letter") + arr(462, 160, 538, 160, "van") + arr(742, 160, 813, 160, "bag") +
    note(500, 320, "Computer network", 22, BLUE, 700) +
    box(110, 400, "Your laptop", 160, 62, BLUE) + box(370, 400, "Home router", 180, 62, BLUE) +
    box(640, 400, "Provider routers", 200, 62, BLUE) + box(890, 400, "Server", 150, 62, BLUE) +
    arr(192, 400, 278, 400, "packet") + arr(462, 400, 538, 400, "fibre") + arr(742, 400, 813, 400, "packet") +
    note(500, 490, "Same shape: address it, hand it over, let others pass it on", 20, "#1E293B", 700),
    "Sending a letter and sending data",
    "Read the top row from left to right, then the bottom row. Each box on top stands for the box directly below it.",
    "You match your laptop, the post office matches your home router, the sorting centre matches the provider's routers (machines that choose the next path), "
    "and your friend matches the server. First, you hand the letter or the packet (a small piece of data with an address on it) to the nearest point. "
    "Second, it travels to a place that only sorts and forwards. Third, it reaches the address. Without it: with no middle points, you would need a private road to every friend. "
    "Takeaway: you only need a path to the nearest helper, and the helpers do the rest.")

D["d04_concept"] = (
    ax.tier_box(30, 90, 940, 420, "A network") +
    box(150, 230, "Devices", 210, 90, BLUE, "#EFF6FF") + note(150, 320, "phones, servers, printers") +
    box(500, 230, "Paths", 210, 90, GREEN, "#F0FDF4") + note(500, 320, "copper, glass, radio") +
    box(850, 230, "Rules", 210, 90, PURPLE, "#FAF5FF") + note(850, 320, "who speaks, how, to whom") +
    arr(258, 230, 392, 230, "joined by", bidirectional=True) + arr(608, 230, 742, 230, "governed by", bidirectional=True) +
    note(500, 420, "Remove any one of the three and nothing is communicated", 22, RED, 700),
    "The three ingredients of every network",
    "Look at the three boxes from left to right. The words under each box are examples of that ingredient.",
    "Devices are the things that send and receive. Paths are the physical media (the stuff a signal travels through). Rules, called protocols, are agreements about the order and shape of messages. "
    "First, the arrow between devices and paths says that devices are joined by paths. Second, the arrow between paths and rules says that what travels on a path follows rules. "
    "Without it: devices with no path are isolated, a path with no devices is an unused cable, and devices with no shared rules hear noise. "
    "Takeaway: network means devices plus paths plus rules.")

D["d05_two"] = (
    box(200, 200, "Computer A", 200, 80, BLUE, "#EFF6FF") + box(800, 200, "Computer B", 200, 80, BLUE, "#EFF6FF") +
    arr(302, 200, 698, 200, "one cable", bidirectional=True) +
    note(500, 330, "Stage 1: two devices, one link", 22, "#1E293B", 700) +
    note(500, 380, "Problem: a third computer has nowhere to plug in"),
    "Stage 1, two computers and one cable",
    "Read left to right: one computer, one cable, one computer.",
    "Computer A and Computer B each have one network socket. The single cable is the only path. First, data can travel from A to B. Second, it can travel back from B to A. "
    "Without it: the two computers are two separate islands. The weakness is that the design stops at two, because both sockets are now used. "
    "Takeaway: one link connects exactly two ends.")

D["d06_switch"] = (
    box(500, 280, "Switch", 180, 90, PURPLE, "#FAF5FF") +
    box(150, 150, "Laptop", 160) + box(850, 150, "Desktop", 160) + box(150, 420, "Printer", 160) + box(850, 420, "File server", 160) +
    arr(232, 165, 408, 255, "", bidirectional=True) + arr(768, 165, 592, 255, "", bidirectional=True) +
    arr(232, 405, 408, 305, "", bidirectional=True) + arr(768, 405, 592, 305, "", bidirectional=True) +
    note(500, 500, "Stage 2: each device needs only one cable, to the switch", 22, "#1E293B", 700),
    "Stage 2, a local network around a switch",
    "Start at the switch in the centre. Each of the four lines goes to one device.",
    "The switch (a box with many sockets that passes data only to the socket that needs it) sits in the middle. The laptop, desktop, printer and file server each use one cable. "
    "First, a device sends data up its own cable. Second, the switch reads the destination and forwards the data down one other cable. "
    "Without it: four devices would need six separate cables. If the switch fails, all four are cut off. Takeaway: a shared middle point makes growth cheap.")

D["d07_internet"] = (
    ax.tier_box(20, 100, 270, 320, "Home LAN") + ax.tier_box(710, 100, 270, 320, "Company LAN") +
    box(155, 190, "Your laptop", 170) + box(155, 330, "Home router", 170, 62, PURPLE) +
    box(845, 190, "Web server", 170) + box(845, 330, "Company router", 190, 62, PURPLE) +
    box(500, 330, "Provider networks", 230, 90, BLUE, "#EFF6FF") +
    arr(155, 224, 155, 296, "", bidirectional=True) + arr(845, 224, 845, 296, "", bidirectional=True) +
    arr(244, 330, 382, 330, "WAN link", bidirectional=True) + arr(618, 330, 746, 330, "WAN link", bidirectional=True) +
    note(500, 480, "Stage 3: networks joined to networks = an internetwork", 22, "#1E293B", 700),
    "Stage 3, two local networks joined through providers",
    "Start at your laptop, go down to your router, move right through the provider networks, and go up to the web server.",
    "Each dashed box is a LAN (local area network, one home or office). The routers are the doors of those boxes. The provider networks in the middle carry data over long distance, called a WAN (wide area network). "
    "First, your laptop hands data to its own router. Second, the router sends it to the provider. Third, the providers pass it to the company router, which delivers it to the server. "
    "Without it: your home and the company would be two sealed rooms. Takeaway: the Internet is many networks that agreed to forward for each other.")

D["d08_cooperate"] = (
    "".join(box(x, 260, t, 165, 80, c, "#FFFFFF") for x, t, c in
            ((100, "Program", BLUE), (300, "Network card", GREEN), (500, "Cable or radio", "#B45309"), (700, "Network card", GREEN), (900, "Program", BLUE))) +
    arr(183, 260, 217, 260, "", 1) + arr(383, 260, 417, 260, "", 2) + arr(583, 260, 617, 260, "", 3) + arr(783, 260, 817, 260, "", 4) +
    note(200, 170, "Sending computer", 21, "#1E293B", 700) + note(800, 170, "Receiving computer", 21, "#1E293B", 700) +
    note(500, 400, "Data goes down on one side, across the path, and up on the other", 21),
    "How the parts cooperate to move one message",
    "Follow the numbered circles from 1 to 4, from left to right.",
    "A program is software that wants to send something. The network card (the hardware that turns data into signals) does the physical sending. The middle box is the path. "
    "Step 1: the program hands data to its card. Step 2: the card puts signals on the path. Step 3: the receiving card reads the signals. Step 4: the card hands the data up to the waiting program. "
    "Without it: a missing card means the program's data never leaves the machine. Takeaway: software asks, hardware carries.")

D["d09_realworld"] = (
    box(90, 260, "Your phone", 150, 72, BLUE) + box(310, 260, "Wi-Fi router", 170, 72, PURPLE) +
    box(540, 260, "Provider", 160, 72) + box(770, 260, "Chat server", 180, 72, GREEN) + box(770, 450, "Friend's phone", 190, 62, BLUE) +
    arr(167, 260, 222, 260, "", 1) + arr(397, 260, 458, 260, "", 2) + arr(622, 260, 678, 260, "", 3) + arr(770, 298, 770, 417, "deliver", 4) +
    note(400, 150, "You tap Send on the message: See you at 6", 22, "#1E293B", 700),
    "One chat message from your phone to your friend",
    "Start at your phone and follow the numbers 1 to 4.",
    "Your phone runs the chat app. The Wi-Fi router is your door to the outside. The provider carries data across the city. The chat server (a company computer that receives and passes on messages) knows where your friend is. "
    "Step 1: the message goes by radio to the router. Step 2: the router sends it to the provider. Step 3: the provider delivers it to the chat server. Step 4: the server passes it to your friend's phone. "
    "Without it: your phone would have to know where your friend is at every moment. Takeaway: a network lets two people talk without a direct line between them.")

D["d10_inside"] = (
    "".join(box(500, y, t, 520, 60, c, f) for y, t, c, f in
            ((120, "Program: sends bytes", BLUE, "#EFF6FF"), (225, "Socket: the door to the network", BLUE, "#FFFFFF"),
             (330, "Operating system: makes packets", PURPLE, "#FAF5FF"), (435, "Driver and card: make signals", GREEN, "#F0FDF4"))) +
    arr(500, 152, 500, 193, "", 1) + arr(500, 257, 500, 298, "", 2) + arr(500, 362, 500, 403, "", 3),
    "What happens inside one computer when it sends",
    "Read from the top box to the bottom box.",
    "Your program is the software you wrote. A socket (a software object that stands for one end of a conversation) is its door. The operating system (the software that runs the machine, such as Windows or Linux) does the packet work. "
    "The driver (software that controls one piece of hardware) and the network card do the last step. Step 1: the program writes into the socket. Step 2: the operating system takes the bytes. Step 3: it hands finished packets to the card. "
    "Without it: every program would have to drive the hardware by itself. Takeaway: you write to a socket, and the layers below do the hard part.")

D["d11_code"] = (
    box(220, 120, "client.py", 200, 62, BLUE, "#EFF6FF") + box(780, 120, "server.py", 200, 62, GREEN, "#F0FDF4") +
    '<line x1="220" y1="152" x2="220" y2="500" stroke="#CBD5E1" stroke-width="3" stroke-dasharray="7 7"/>'
    '<line x1="780" y1="152" x2="780" y2="500" stroke="#CBD5E1" stroke-width="3" stroke-dasharray="7 7"/>' +
    arr(230, 210, 770, 210, "connect", 1, color=BLUE) + arr(230, 290, 770, 290, "send: hello", 2, color=BLUE) +
    arr(770, 370, 230, 370, "reply: HELLO", 3, color=GREEN) + arr(230, 450, 770, 450, "close", 4),
    "The conversation between the two small programs",
    "Time runs from top to bottom. Arrows pointing right come from the client, and the arrow pointing left is the server's answer.",
    "client.py is the program that asks. server.py is the program that waits and answers. The dashed lines show each program staying alive over time. "
    "Step 1: the client connects. Step 2: it sends the word hello. Step 3: the server sends back the word in capital letters. Step 4: the client closes the connection. "
    "Without it: with no server waiting, step 1 fails at once. Takeaway: every network program is some form of connect, send, receive and close.")

D["d12_test"] = (
    box(500, 110, "Cannot reach the other machine?", 420, 60, RED, "#FEF2F2") +
    "".join(box(x, 300, t, 200, 80, c) for x, t, c in
            ((130, "1. Is my link up?", BLUE), (380, "2. Can I reach my router?", PURPLE), (630, "3. Can I reach the Internet?", "#B45309"), (875, "4. Does the program answer?", GREEN))) +
    arr(232, 300, 278, 300) + arr(482, 300, 528, 300) + arr(732, 300, 773, 300) +
    arr(500, 142, 150, 256, "start here") +
    note(130, 390, "ipconfig") + note(380, 390, "ping the router") + note(630, 390, "ping 1.1.1.1") + note(875, 390, "Test-NetConnection") +
    note(500, 470, "The first step that fails tells you where the fault is", 21, "#1E293B", 700),
    "Testing a network from the nearest point outward",
    "Start at the red box, then check the four boxes from left to right. The command under each box is what you type on Windows.",
    "Box 1 asks whether your own network card has an address. Box 2 asks whether the router replies. Box 3 asks whether a machine far away replies. Box 4 asks whether the program on the other side is listening. "
    "First, the arrow from the red box sends you to box 1. Second, you move right only when the current check passes. "
    "Without it: people restart things at random and learn nothing. Takeaway: test the closest link first.")

_graph = [(n, n * (n - 1) // 2) for n in range(2, 11)]
_pts = " ".join(f"{120 + (n - 2) * 95},{450 - v * 7.5:.0f}" for n, v in _graph)
_star = " ".join(f"{120 + (n - 2) * 95},{450 - n * 7.5:.0f}" for n, _ in _graph)
D["d13_graph"] = (
    '<line x1="120" y1="450" x2="920" y2="450" stroke="#1E293B" stroke-width="3"/>'
    '<line x1="120" y1="90" x2="120" y2="450" stroke="#1E293B" stroke-width="3"/>' +
    "".join(note(120 + (n - 2) * 95, 478, str(n), 18) for n, _ in _graph) +
    "".join(f'<line x1="120" y1="{450 - v * 7.5}" x2="920" y2="{450 - v * 7.5}" stroke="#E2E8F0"/>' + note(92, 456 - v * 7.5, str(v), 18) for v in (10, 20, 30, 40)) +
    f'<polyline points="{_pts}" fill="none" stroke="{RED}" stroke-width="5"/>'
    f'<polyline points="{_star}" fill="none" stroke="{GREEN}" stroke-width="5"/>' +
    note(700, 130, "Every pair wired: 45 cables at 10", 21, RED, 700) + note(770, 355, "One switch: 10 cables", 21, GREEN, 700) +
    note(520, 515, "Number of devices", 19) + note(60, 70, "Cables", 19),
    "Cables needed as devices are added",
    "The bottom line counts devices and the left line counts cables. Compare how fast the red line and the green line climb.",
    "The red line is a full mesh (every device wired directly to every other device). The green line is a star (every device wired to one switch). "
    "First, at 2 devices the two designs are almost the same. Second, at 10 devices the mesh needs 45 cables and the star needs 10. "
    "Without it: without a switch in the middle, the cable count and the sockets per device grow out of control. Takeaway: a middle point turns explosive growth into straight growth.")

D["d14_scale"] = (
    "".join(box(x, 280, t, w, 90, c, f) for x, t, w, c, f in
            ((90, "PAN", 130, BLUE, "#EFF6FF"), (290, "LAN", 160, GREEN, "#F0FDF4"), (520, "MAN", 180, "#B45309", "#FFFBEB"), (800, "WAN and Internet", 260, PURPLE, "#FAF5FF"))) +
    arr(157, 280, 208, 280) + arr(372, 280, 428, 280) + arr(612, 280, 668, 280) +
    note(90, 370, "metres") + note(290, 370, "a building") + note(520, 370, "a city") + note(800, 370, "continents") +
    note(500, 150, "Farther means more owners and more delay", 24, "#1E293B", 700) +
    note(500, 460, "Light in glass fibre covers about 200 km in one millisecond", 21),
    "Network sizes from the smallest to the largest",
    "Read from left to right. Each step covers more distance than the one before.",
    "PAN means personal area network, LAN local area network, MAN metropolitan (city) area network and WAN wide area network. "
    "First, each arrow means the next type spans more ground. Second, more ground means cables that belong to other companies. Third, it means more delay, because signals need time to travel. "
    "Without it: without these names, you cannot say which part of a system is slow. Takeaway: distance decides the delay and the owner.")

D["d15_fail"] = (
    box(100, 270, "Users", 140, 72, BLUE) + box(330, 270, "Router A", 160, 72, RED, "#FEF2F2") +
    box(330, 440, "Router B (spare)", 210, 62, GREEN, "#F0FDF4") + box(620, 270, "Switch", 150, 72, PURPLE) + box(880, 270, "Server", 150, 72, GREEN) +
    arr(172, 270, 248, 270, "", error_x=True, color=RED) + arr(412, 270, 543, 270, "dead", color=RED, dashed=True) +
    arr(120, 328, 222, 430, "new path", 1, color=GREEN, label_dx=-75) + arr(430, 420, 570, 308, "", 2, color=GREEN) + arr(697, 270, 803, 270, "", 3, color=GREEN) +
    note(330, 180, "Router A fails at 3 AM", 22, RED, 700),
    "A broken router and the spare path around it",
    "First find the red router. Then follow the green numbered arrows, which go around it.",
    "Users want the server. Router A is the normal door and it has failed. Router B is a spare that waits for this moment. The switch and server are unchanged. "
    "Step 1: traffic moves to router B. Step 2: router B reaches the switch. Step 3: the switch delivers to the server. "
    "Without it: with only one router, this single failure (called a single point of failure) takes every user offline. Takeaway: anything important needs a second path.")

DIAGRAMS = {k: D[k] for k in D}

from note_0_0_1_text import STEPS  # noqa: E402,F401


# Real photos (Rule 111), placed right after the matching drawing.
import json as _json  # noqa: E402
from note_md import PHOTOS, photo as _photo  # noqa: E402

_CREDITS = _json.loads((PHOTOS / "credits.json").read_text(encoding="utf-8"))


def _add(after, key, name, title, how, desc):
    DIAGRAMS[key] = (_photo([name]), title, how, desc, _CREDITS[name])
    for _, blocks in STEPS:
        for i, b in enumerate(blocks):
            if not isinstance(b, str) and b[0] in ("fig", "graph") and b[1].startswith(after):
                blocks.insert(i + 1, ("fig", key))
                return
    raise KeyError(after)


_add("d01", "p_router", "router", "A real home router",
     "Look at the two antennas, then at the row of small lights on the front.",
     "This is the home router from the drawing. The antennas send and receive Wi-Fi (radio networking), and the lights show which "
     "links are active. First, your phone talks to it through the antennas. Second, it passes the data to your provider through a "
     "cable at the back. Without it: the devices in the house could not share one Internet line. Takeaway: the router is a real box "
     "you can find on a shelf.")
_add("d06", "p_switch", "switch", "A real five-port network switch",
     "Count the sockets on the front and notice the cables plugged into two of them.",
     "This is a switch, the box in the middle of Stage 2. Each socket takes one cable from one device. First, a device sends data up "
     "its cable. Second, the switch passes it only to the socket where the receiver is. Without it: every pair of devices would need "
     "its own cable. Takeaway: a local network is often just this box and some cables.")
