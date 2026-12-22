def P(a, b):
    return ("p", a, b)


def F(kind, args, cap, how):
    return ("fig", kind, args, cap, how)


def T(head, rows):
    return ("table", head, rows)


NOTES = [
{
    "num": "0.0.2", "title": "Signals and Media: How Bits Travel", "level": "Beginner",
    "intro": ["This note explains what actually moves along a cable or through the air, and the words used to measure how well it moves."],
    "history": [
        ["1844", "Telegraph sends letters as electrical pulses", "Samuel Morse"],
        ["1924 to 1928", "Limits on how fast a channel can signal were worked out", "Harry Nyquist, Ralph Hartley"],
        ["1948", "Information theory defined the bit as a unit and the maximum rate of a noisy channel", "Claude Shannon, A Mathematical Theory of Communication"],
        ["1966", "Glass fibre was shown to be able to carry light over long distances if purified", "Charles Kao and George Hockham"],
        ["1970", "First low-loss optical fibre", "Corning Glass Works"],
        ["1997", "First IEEE 802.11 wireless LAN standard", "IEEE"],
    ],
    "before": [P("Early links could only carry slow on and off pulses typed by hand.", "That is, the problem was never only connecting two places, but pushing more information through the same wire without it being garbled.")],
    "name": [
        ["Signal", "From Latin signum, a mark or sign", "A change in voltage that means 1"],
        ["Medium", "Latin for the middle, the thing in between", "Copper, glass or air"],
        ["Bit", "Short for binary digit, popularised by Shannon and credited by him to John Tukey", "0 or 1"],
        ["Bandwidth", "Originally the width of a band of radio frequencies", "Now also means data capacity"],
    ],
    "sections": [
        ("Bits and bytes", [
            P("A bit is a single 0 or 1. A byte is 8 bits.", "That is, a text letter such as A takes one byte, and a photo takes a few million bytes."),
            T(["Unit", "Size", "Used for"], [["bit (b)", "one 0 or 1", "Link speed: 100 Mbps"], ["Byte (B)", "8 bits", "File size: 5 MB"], ["Kb, Mb, Gb", "thousand, million, billion bits", "Network speed"], ["KB, MB, GB", "thousand, million, billion bytes", "Storage and downloads"]]),
            ("key", "Network speed is in bits, file size is in bytes. A 80 Mbps link moves at most 10 MB each second."),
        ], "Units of data"),
        ("The three media", [
            P("A medium is whatever carries the signal.", "By this I mean: data has to be turned into something physical, either electricity, light or radio waves."),
            F("compare", ("Copper, fibre and radio", [("Copper cable", ["Carries electricity", "Cheap and easy", "About 100 m per run for Ethernet", "Picks up electrical noise"]), ("Optical fibre", ["Carries light", "Very high capacity", "Many kilometres per run", "Immune to electrical noise"]), ("Radio (wireless)", ["Carries radio waves", "No cable to lay", "Weakens through walls", "Shared air, so interference"])]),
              "The three media compared", "Read each column downwards, then compare across: what it carries, its strength, its reach and its weakness."),
            T(["Cable or link", "Typical use", "Note"], [["Twisted pair (Cat5e, Cat6)", "Homes and offices", "Wires are twisted to cancel noise"], ["Coaxial", "Cable television and Internet", "One core with a shield"], ["Single-mode fibre", "Long distance and undersea", "Very thin core, one light path"], ["Multi-mode fibre", "Inside data centres", "Wider core, shorter distance"], ["Wi-Fi, cellular, satellite", "Mobile devices and remote places", "No wire"]]),
        ], "Copper, fibre, radio"),
        ("Turning bits into a signal", [
            P("The sender changes something physical in a pattern both sides agree on, and the receiver reads the pattern back. This is called encoding or modulation.", "That is, a voltage level, a flash of light or a shift in a radio wave stands for one or more bits."),
            F("chain", ("From data to signal and back", [("Data", "01001000"), ("Transmitter", "encodes into signal"), ("Medium", "noise and weakening"), ("Receiver", "decodes"), ("Data", "01001000")], [], 5),
              "The path of bits", "Follow left to right. The only risky step is the medium, where noise can flip a bit, so later layers check for errors."),
            P("Half duplex means only one side can send at a time; full duplex means both can send together.", "For example, a walkie-talkie is half duplex and a telephone call is full duplex. Wi-Fi shares the air and behaves as half duplex, while a switched Ethernet cable is full duplex."),
        ], "Encoding and duplex"),
        ("How good is a link?", [
            P("Four numbers describe a link: bandwidth, latency, jitter and loss.", "That is, how much fits at once, how long it takes, how uneven that time is, and how much never arrives."),
            T(["Measure", "Meaning", "Everyday picture", "Matters most for"], [["Bandwidth", "Maximum bits per second", "Number of lanes on a road", "Downloads and video quality"], ["Throughput", "Bits per second you really get", "Cars that actually pass", "Real performance"], ["Latency", "Time for data to get there", "Length of the journey", "Games, calls, web pages"], ["Jitter", "Variation in latency", "Buses arriving unevenly", "Voice and video calls"], ["Packet loss", "Share of packets that vanish", "Letters lost in the post", "Everything"]]),
            F("chain", ("Where latency comes from", [("Processing", "device reads the packet"), ("Queuing", "waits behind others"), ("Transmission", "pushes bits onto the link"), ("Propagation", "travels the distance")], [], 4),
              "The four parts of delay", "Add the four boxes to get the delay of one hop. Only queuing changes a lot with traffic."),
            P("Propagation is limited by physics: light in fibre covers about 200,000 kilometres a second.", "By this I mean: 6,000 km of fibre costs about 30 milliseconds one way, and no amount of bandwidth removes it."),
        ], "Bandwidth, latency, jitter, loss"),
    ],
    "example": [P("A video call stutters even though the plan says 50 Mbps.", "That is, the call needs only a few Mbps, so bandwidth is not the cause. Jitter or packet loss on the Wi-Fi link usually is, which is why moving closer to the router or using a cable helps.")],
    "commands": [["ping -n 20 example.com (Windows) or ping -c 20 example.com", "Round-trip time, its variation and loss"], ["netsh wlan show interfaces (Windows)", "Wi-Fi signal strength and link rate"]],
    "mistakes": [["100 Mbps means 100 megabytes a second", "It means about 12.5 megabytes a second at best"], ["More bandwidth fixes slow pages", "Pages with many small requests are limited by latency"], ["Wireless is as steady as cable", "Radio is shared and affected by walls and neighbours"]],
    "questions": [["Which medium carries light?", "Optical fibre"], ["What is jitter?", "Variation in latency"], ["How long does a 10 MB file take at 80 Mbps at best?", "About 1 second"]],
    "refs": ["C. E. Shannon, A Mathematical Theory of Communication, 1948", "J. Kurose and K. Ross, Computer Networking: A Top-Down Approach, chapter 1", "K. Kao and G. Hockham, Dielectric-fibre surface waveguides for optical frequencies, 1966"],
},
{
    "num": "0.0.3", "title": "Protocols and Standards", "level": "Beginner",
    "intro": ["A cable only moves bits. This note explains the agreed rules that give those bits meaning, and who writes the rules."],
    "history": [
        ["1961 to 1964", "Packet switching was studied as an alternative to circuits", "Leonard Kleinrock; Paul Baran"],
        ["1965", "The word packet was chosen for a small block of data", "Donald Davies, National Physical Laboratory"],
        ["1969", "The first Request for Comments was published", "Steve Crocker, RFC 1"],
        ["1970", "NCP became the first ARPANET host protocol", "Network Working Group"],
        ["1974", "The design that became TCP/IP was published", "Vint Cerf and Bob Kahn"],
        ["1986", "The Internet Engineering Task Force held its first meeting", "IETF"],
    ],
    "before": [P("Each computer maker had its own private way of connecting its own machines.", "That is, an IBM machine and a machine from another maker could be joined by a cable and still not understand a single byte from each other.")],
    "name": [
        ["Protocol", "Greek protokollon, the first sheet glued to a roll; later the rules of diplomatic behaviour", "Rules both sides follow"],
        ["Standard", "A flag used as a fixed rallying point, later a fixed measure", "Everyone builds to the same text"],
        ["Request for Comments", "Early authors wanted to invite discussion, not give orders", "RFC 791 defines IP"],
    ],
    "sections": [
        ("What a protocol is", [
            P("A protocol is an agreement about how two sides communicate.", "By this I mean: it fixes what the messages look like, what each one means and when it may be sent."),
            T(["Part", "Question it answers", "Example"], [["Syntax", "What does a message look like?", "First the address, then the length, then the data"], ["Semantics", "What does it mean?", "Code 404 means the page was not found"], ["Timing", "When is it sent, and how long to wait?", "Resend if no answer in time"]]),
            F("seq", ("A tiny protocol: ordering tea", ["Customer", "Seller"], [(0, 1, "Hello"), (1, 0, "Hello, what would you like?"), (0, 1, "One tea"), (1, 0, "That is 20 taka"), (0, 1, "Here is the money"), (1, 0, "Here is your tea")]),
              "A conversation as a protocol", "Read downwards. Each message is expected only at its own point. Saying the money line first would confuse the seller, which is what breaking a protocol means."),
        ], "Syntax, meaning, timing"),
        ("Circuit switching and packet switching", [
            P("Circuit switching reserves a path for the whole conversation. Packet switching cuts data into packets that share the links with everyone else's packets.", "That is, a circuit is a road closed for your car only, while packet switching is ordinary traffic where many cars use the same road."),
            F("compare", ("Two ways to share a network", [("Circuit switching", ["Path reserved first", "Capacity guaranteed", "Idle time is wasted", "Old telephone network"]), ("Packet switching", ["No reservation", "Capacity is shared", "Packets may queue or be lost", "The Internet"])]),
              "Circuit and packet switching", "Compare row by row. The Internet accepts some waiting and loss in exchange for using links far more efficiently."),
            F("chain", ("Cutting a message into packets", [("Photo", "3 MB"), ("Packets", "about 2,100 pieces"), ("Network", "may take different paths"), ("Receiver", "puts them in order")], [], 4),
              "A file sent as packets", "Follow left to right. Each packet carries its own address, so the network can handle it on its own."),
        ], "Circuit and packet switching"),
        ("Who writes the rules", [
            T(["Body", "What it standardises", "Example"], [["IETF", "Internet protocols, published as RFCs", "IP, TCP, HTTP"], ["IEEE", "Local network hardware", "802.3 Ethernet, 802.11 Wi-Fi"], ["ITU", "Telecommunication", "Telephone and fibre standards"], ["W3C", "Web formats", "HTML, CSS"], ["ICANN and IANA", "Names and numbers", "Domain names, port numbers"]]),
            F("chain", ("How an Internet standard is born", [("Idea", "a problem is written down"), ("Internet-Draft", "public working text"), ("Working group", "review and testing"), ("RFC", "published, never edited")], [], 4),
              "From idea to RFC", "Left to right. An RFC is not changed after publication; a newer RFC replaces it."),
            P("An open standard can be read and built by anyone.", "That is why a phone from one maker can talk to a router from another."),
        ], "IETF, IEEE, RFC"),
    ],
    "example": [P("When a browser shows 404 Not Found, both sides followed the protocol correctly.", "That is, the request was well formed and the server used the agreed code to say it has no such page. An error message is part of the protocol, not a break in it.")],
    "commands": [["curl -v https://example.com", "The actual request and response lines of the HTTP protocol"], ["Read RFC 2549 on rfc-editor.org", "A joke RFC, IP over birds, that shows the writing style"]],
    "mistakes": [["A protocol is a program", "A protocol is the agreement; programs implement it"], ["One protocol does everything", "Several protocols work together, one job each"], ["RFCs are all standards", "Many are informational or experimental"]],
    "questions": [["What three things does a protocol define?", "Syntax, meaning and timing"], ["Which switching does the Internet use?", "Packet switching"], ["Who standardises Wi-Fi?", "IEEE"]],
    "refs": ["RFC 1, Host Software, S. Crocker, 1969", "V. Cerf and R. Kahn, A Protocol for Packet Network Intercommunication, 1974", "RFC 2026, The Internet Standards Process"],
},
{
    "num": "0.0.4", "title": "Layered Models: OSI and TCP/IP", "level": "Beginner",
    "intro": ["Networking is split into layers. This note explains why, what each layer does, and how data is wrapped on its way down."],
    "history": [
        ["1974", "Cerf and Kahn described one program doing both delivery and routing", "TCP paper"],
        ["1978", "That program was split into TCP and IP", "Internet working groups"],
        ["1977 to 1984", "A seven-layer reference model was designed and published", "ISO 7498, chaired work by Charles Bachman's committee"],
        ["1989", "The Internet's own layering was written down for implementers", "RFC 1122"],
    ],
    "before": [P("Early network software was one large block that mixed cable details with application logic.", "That is, changing the cable type could force you to rewrite the whole program. Layers were the cure.")],
    "name": [
        ["Layer", "Parts stacked so each rests on the one below", "Web on top of TCP on top of IP"],
        ["OSI", "Open Systems Interconnection: open to all makers", "ISO's seven-layer model"],
        ["TCP/IP", "Named after its two central protocols", "The model the Internet really uses"],
        ["Encapsulation", "Putting something inside a capsule", "A segment placed inside a packet"],
    ],
    "sections": [
        ("Why layers", [
            P("Each layer does one job and uses the layer below without knowing how it works.", "That is, your browser does not care whether you are on Wi-Fi or cable, and the cable does not care whether it carries a web page or a game."),
            F("chain", ("Like posting a parcel", [("You", "write the letter"), ("Post office", "adds the address"), ("Truck", "carries the sacks"), ("Road", "the physical way")], [], 4),
              "Each helper has one job", "Each box hands its work to the next and trusts it. You never drive the truck."),
        ], "One job per layer"),
        ("The OSI seven layers", [
            F("stack", ("OSI model, top to bottom", [("7 Application", [("HTTP, DNS, SMTP", "what the user's program says")]), ("6 Presentation", [("Encoding, encryption", "the format of the data")]), ("5 Session", [("Dialogue control", "keeping a conversation")]), ("4 Transport", [("TCP, UDP", "program to program, ports")]), ("3 Network", [("IP, routers", "across networks, IP addresses")]), ("2 Data link", [("Ethernet, Wi-Fi, switches", "one local hop, MAC addresses")]), ("1 Physical", [("Cables, radio", "bits as signals")])]),
              "The seven layers", "Read from the top when sending and from the bottom when receiving. Numbers are how engineers name them: a layer 2 problem is a local link problem."),
            P("Layers 5 and 6 rarely exist as separate pieces in real Internet software.", "By this I mean: applications and libraries such as TLS do that work, so the model is a map for thinking, not a description of code."),
        ], "Seven layers"),
        ("The TCP/IP model", [
            T(["TCP/IP layer", "Matching OSI layers", "Protocols", "Address used"], [["Application", "5, 6, 7", "HTTP, DNS, SSH", "Names and URLs"], ["Transport", "4", "TCP, UDP", "Port number"], ["Internet", "3", "IP, ICMP", "IP address"], ["Link", "1, 2", "Ethernet, Wi-Fi", "MAC address"]]),
        ], "Four layers"),
        ("Encapsulation", [
            P("Going down, each layer adds its own header in front of what it was given. A header is a small label with the information that layer needs.", "That is, it is like putting a letter in an envelope, then the envelope in a sack with its own label."),
            F("fields", ("What one Ethernet frame holds", [[("Ethernet header", "MAC addresses", 3), ("IP header", "IP addresses", 3), ("TCP header", "ports", 3), ("Data", "your page", 5), ("Check", "error test", 2)]]),
              "Headers around the data", "Read left to right, which is the order on the wire. The receiver removes them from left to right, one layer at a time."),
            T(["Layer", "Name of the unit", "Contains"], [["Application", "Data or message", "The request itself"], ["Transport", "Segment (TCP) or datagram (UDP)", "Ports plus data"], ["Network", "Packet", "IP addresses plus segment"], ["Data link", "Frame", "MAC addresses plus packet"], ["Physical", "Bits", "Signals"]]),
            F("seq", ("Down on one side, up on the other", ["Your app", "Your stack", "Server stack", "Server app"], [(0, 1, "data"), (1, 2, "frames on the wire"), (2, 3, "data again")]),
              "Wrap, send, unwrap", "Arrow 1 goes down the layers and wraps. Arrow 2 crosses the network. Arrow 3 goes up the layers and unwraps."),
        ], "Headers, segment, packet, frame"),
    ],
    "example": [P("A page will not load. Check from the bottom up.", "That is: is the cable or Wi-Fi connected (layers 1 and 2), do you have an IP address and can you ping the gateway (layer 3), is the port open (layer 4), does the application answer correctly (layer 7).")],
    "commands": [["ipconfig /all or ip addr", "Layer 2 and layer 3 addresses side by side"], ["ping 1.1.1.1 then ping example.com", "Separates an IP problem from a name problem"], ["Wireshark", "Each captured packet shown layer by layer"]],
    "mistakes": [["The Internet runs on the OSI protocols", "It runs on TCP/IP; OSI is mostly used as vocabulary"], ["A header is added once", "Every layer adds its own"], ["A router reads your web page", "A router only needs the IP header"]],
    "questions": [["Which layer uses ports?", "Transport, layer 4"], ["What is the unit at the network layer called?", "Packet"], ["What does encapsulation mean?", "Each layer wraps the data with its own header"]],
    "refs": ["ISO/IEC 7498-1, Open Systems Interconnection Basic Reference Model", "RFC 1122, Requirements for Internet Hosts", "J. Kurose and K. Ross, Computer Networking, chapter 1"],
},
]
