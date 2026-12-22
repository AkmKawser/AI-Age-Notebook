from notes_002 import F, P, T


def note(num, title, level, intro, history, before, name, sections, example, commands, mistakes, questions, refs):
    return dict(num=num, title=title, level=level, intro=[intro], history=history, before=before, name=name,
                sections=sections, example=example, commands=commands, mistakes=mistakes, questions=questions, refs=refs)


NOTES = [
note("0.0.8", "IPv4 Addressing and Subnetting", "Beginner",
    "Every device needs an address so data can find it. This note teaches IPv4 addresses from binary up to cutting a network into subnets.",
    [["1981", "IPv4 published with 32-bit addresses", "RFC 791, edited by Jon Postel"], ["1985", "Subnetting standardised", "RFC 950"], ["1993", "Classes replaced by CIDR", "RFC 1518 and RFC 1519"], ["2011", "The central pool of free IPv4 addresses ran out", "IANA"]],
    [P("Addresses first came in fixed sizes called classes: about 16 million, 65 thousand or 254 hosts.", "That is, an organisation with 2,000 computers was too big for one class and wasted most of the next one.")],
    [["IP", "Internet Protocol", "The addressing and delivery rules"], ["v4", "Version 4, the first widely deployed version", "IPv4"], ["Subnet", "A sub-network: a smaller piece of a network", "One floor of an office"], ["Mask", "It masks, or covers, the host bits", "255.255.255.0"], ["CIDR", "Classless Inter-Domain Routing", "/24"]],
    [
        ("Reading an address", [
            P("An IPv4 address is 32 bits, written as four numbers from 0 to 255 separated by dots.", "That is, each number is 8 bits, called an octet."),
            T(["Bit value", "128", "64", "32", "16", "8", "4", "2", "1"], [["192 =", "1", "1", "0", "0", "0", "0", "0", "0"], ["168 =", "1", "0", "1", "0", "1", "0", "0", "0"], ["10 =", "0", "0", "0", "0", "1", "0", "1", "0"], ["77 =", "0", "1", "0", "0", "1", "1", "0", "1"]]),
            P("To convert, add the bit values where there is a 1.", "For example, 192 is 128 plus 64."),
        ], "32 bits, binary"),
        ("Network part and host part", [
            P("An address has two parts: which network, and which host inside it. The mask says where the split is.", "By this I mean: it is like a phone number with an area code and a local number."),
            F("fields", ("192.168.10.77 with a /24 mask", [[("192", "network", 1), ("168", "network", 1), ("10", "network", 1), ("77", "host", 1)], [("255", "mask", 1), ("255", "mask", 1), ("255", "mask", 1), ("0", "mask", 1)]]),
              "Address above, mask below", "Wherever the mask is 255 the number belongs to the network. Wherever it is 0 it belongs to the host."),
            T(["Prefix", "Mask", "Addresses", "Usable hosts", "Typical use"], [["/8", "255.0.0.0", "16,777,216", "16,777,214", "Very large private network"], ["/16", "255.255.0.0", "65,536", "65,534", "A campus or cloud VPC"], ["/24", "255.255.255.0", "256", "254", "An office LAN"], ["/26", "255.255.255.192", "64", "62", "A small team"], ["/30", "255.255.255.252", "4", "2", "A link between routers"]]),
            ("key", "Usable hosts = 2 to the power of the host bits, minus 2. The two removed are the network address and the broadcast address."),
        ], "Mask and prefix"),
        ("Subnetting step by step", [
            P("Take 192.168.10.0/24 and cut it into four equal subnets.", "That is, borrow 2 bits from the host part, giving /26, because 2 bits make 4 combinations."),
            F("stack", ("192.168.10.0/24 split into four /26", [("Subnet 1", [("192.168.10.0/26", "hosts .1 to .62, broadcast .63")]), ("Subnet 2", [("192.168.10.64/26", "hosts .65 to .126, broadcast .127")]), ("Subnet 3", [("192.168.10.128/26", "hosts .129 to .190, broadcast .191")]), ("Subnet 4", [("192.168.10.192/26", "hosts .193 to .254, broadcast .255")])]),
              "Four subnets from one", "Each block starts 64 after the previous one. The first address names the subnet and the last is its broadcast."),
            F("chain", ("Which subnet is 192.168.10.77/26 in?", [("Block size", "256 - 192 = 64"), ("Multiples", "0, 64, 128, 192"), ("77 falls in", "64 to 127"), ("Answer", "network .64, broadcast .127")], [], 4),
              "The quick method", "Follow left to right: find the block size from the mask, list the starting points, then see where the address falls."),
        ], "Cutting a network into parts"),
        ("Special addresses", [
            T(["Range", "Meaning"], [["127.0.0.0/8", "This machine itself (loopback)"], ["10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16", "Private networks"], ["169.254.0.0/16", "Self-assigned when no DHCP server answers"], ["224.0.0.0/4", "Multicast"], ["255.255.255.255", "Broadcast on the local network"], ["0.0.0.0/0", "Any address: the default route"]]),
            T(["Old class", "First octet", "Default size"], [["A", "1 to 126", "/8"], ["B", "128 to 191", "/16"], ["C", "192 to 223", "/24"], ["D", "224 to 239", "Multicast"], ["E", "240 to 255", "Reserved"]]),
        ], "Loopback, private, classes"),
    ],
    [P("A company has 50 staff, 20 guest devices and 10 servers.", "That is, three subnets such as three /26 blocks give each group room and let a firewall rule separate guests from servers.")],
    [["ipconfig or ip addr", "Your address and mask"], ["python -c \"import ipaddress as i; print(list(i.ip_network('192.168.10.0/24').subnets(new_prefix=26)))\"", "The four subnets computed for you"]],
    [["A /24 has 256 usable hosts", "It has 254"], ["192.168 addresses are reachable from the Internet", "They are private"], ["A bigger prefix number means a bigger network", "/30 is far smaller than /8"]],
    [["How many usable hosts in a /26?", "62"], ["What is the network of 192.168.10.200/26?", "192.168.10.192"], ["What does 169.254.x.x tell you?", "DHCP failed"]],
    ["RFC 791, Internet Protocol", "RFC 950, Internet Standard Subnetting Procedure", "RFC 4632, Classless Inter-domain Routing"]),

note("0.0.9", "DHCP, ARP, ICMP, Ping and Traceroute", "Beginner",
    "IP alone is not enough. This note covers the helpers that give a device its address, find neighbours and report problems.",
    [["1981", "ICMP defined", "RFC 792, Jon Postel"], ["1982", "ARP defined", "RFC 826, David Plummer"], ["1983", "ping written", "Mike Muuss"], ["1987", "traceroute written", "Van Jacobson"], ["1997", "DHCP in its current form", "RFC 2131, Ralph Droms"]],
    [P("Administrators typed the address, mask and gateway into every computer by hand.", "That is, two machines often got the same address and both stopped working.")],
    [["DHCP", "Dynamic Host Configuration Protocol", "Hands out addresses"], ["ARP", "Address Resolution Protocol: resolves IP to MAC", "Who has 192.168.1.1?"], ["ICMP", "Internet Control Message Protocol", "Error and test messages"], ["ping", "The sound of a sonar echo", "Are you there?"], ["Gateway", "A door to other networks", "Your router"]],
    [
        ("DHCP: getting an address", [
            F("seq", ("DHCP, four steps (DORA)", ["New laptop", "DHCP server"], [(0, 1, "Discover: anyone there?"), (1, 0, "Offer: use 192.168.1.23"), (0, 1, "Request: I take it"), (1, 0, "Acknowledge: yours for 24 hours")]),
              "How a laptop gets its settings", "Read downwards. The first message is a broadcast because the laptop has no address yet."),
            T(["Setting given", "Purpose"], [["IP address and mask", "Your identity on the LAN"], ["Default gateway", "Where to send everything outside the LAN"], ["DNS server", "Who turns names into addresses"], ["Lease time", "How long you may keep the address"]]),
        ], "Discover, offer, request, acknowledge"),
        ("The default gateway", [
            P("A device compares the destination with its own mask. Same network: send directly. Different network: send to the gateway.", "That is, you do not need to know the route to the world, only the way to the door."),
            F("chain", ("The sending decision", [("Destination IP", "where to?"), ("Same subnet?", "compare using mask"), ("Yes", "deliver directly"), ("No", "hand to gateway")], [], 4),
              "Local or remote", "Both outcomes end with a frame on the local link; only the frame's destination differs."),
        ], "Local or remote"),
        ("ARP: finding the MAC address", [
            P("A frame needs a MAC address, but you only know the IP address. ARP asks everyone on the LAN who owns it.", "By this I mean: it is like calling a name in a room and the right person answering."),
            F("seq", ("ARP", ["PC 192.168.1.23", "Everyone on the LAN", "Router 192.168.1.1"], [(0, 1, "Who has 192.168.1.1?"), (1, 2, "Broadcast reaches the router"), (2, 0, "I do, my MAC is AA:BB:CC:00:11:22")]),
              "Question to all, answer to one", "Steps 1 and 2 are a broadcast. Step 3 is sent only to the asker, who stores it in the ARP cache."),
            P("ARP has no proof of identity, so a hostile device can claim to be the router. This is ARP spoofing.", "That is why encrypted protocols such as TLS matter even on your own LAN."),
        ], "IP to MAC"),
        ("ICMP, ping and traceroute", [
            T(["ICMP message", "Type", "Meaning"], [["Echo request", "8", "Are you there?"], ["Echo reply", "0", "Yes"], ["Destination unreachable", "3", "Cannot deliver"], ["Time exceeded", "11", "The TTL ran out"]]),
            P("Traceroute sends packets with TTL 1, then 2, then 3. TTL is a counter that each router lowers by one.", "That is, each router where the counter reaches zero replies, and so reveals itself."),
            F("seq", ("How traceroute maps the path", ["You", "Router 1", "Router 2"], [(0, 1, "TTL 1"), (1, 0, "Time exceeded: I am hop 1"), (0, 2, "TTL 2"), (2, 0, "Time exceeded: I am hop 2")]),
              "One more hop each time", "Each pair of arrows discovers one router. This repeats until the destination answers."),
            P("Some networks block ICMP.", "That is, a failed ping does not prove a server is down."),
        ], "Echo, TTL"),
    ],
    [P("A laptop shows address 169.254.14.2 and no Internet.", "That is, no DHCP server answered. Check the cable or Wi-Fi and the router, then renew the lease.")],
    [["ipconfig /release then ipconfig /renew", "Runs DHCP again"], ["arp -a", "The ARP cache"], ["ping 192.168.1.1", "Whether the gateway answers"], ["tracert 1.1.1.1", "The routers on the way"]],
    [["ARP works across the Internet", "It works only on the local link"], ["ping uses TCP", "ping uses ICMP, which has no ports"], ["Stars in traceroute mean the path is broken", "Often a router simply does not reply"]],
    [["What are the four DHCP steps?", "Discover, offer, request, acknowledge"], ["What does ARP find?", "The MAC address for an IP address"], ["What field does traceroute use?", "TTL"]],
    ["RFC 2131, DHCP", "RFC 826, ARP", "RFC 792, ICMP"]),

note("0.0.10", "Private Addresses, NAT and PAT", "Beginner",
    "Why your phone has an address starting with 192.168, and how millions of such devices still use the Internet.",
    [["1994", "Network Address Translation described as a short-term fix", "RFC 1631, Egevang and Francis"], ["1996", "Private address ranges reserved", "RFC 1918"], ["2001", "Traditional NAT and port translation documented", "RFC 3022"], ["2012", "A shared range for carrier-grade NAT", "RFC 6598"]],
    [P("Every device needed its own public address, and 32 bits give only about 4.3 billion.", "That is, the addresses could not stretch to every phone, laptop and sensor.")],
    [["Private", "Used inside only, not routed on the Internet", "192.168.1.10"], ["NAT", "Network Address Translation", "Rewrites addresses"], ["PAT", "Port Address Translation", "Many devices share one address using ports"], ["CGNAT", "Carrier-grade NAT", "NAT done by your provider"]],
    [
        ("Public and private addresses", [
            T(["Range", "Size", "Common use"], [["10.0.0.0/8", "16.7 million", "Companies and clouds"], ["172.16.0.0/12", "1 million", "Docker, companies"], ["192.168.0.0/16", "65 thousand", "Homes"], ["100.64.0.0/10", "4 million", "Provider-side shared space"]]),
            P("Anyone may reuse private addresses inside their own network.", "That is, your neighbour can also have 192.168.1.10 without any clash."),
        ], "RFC 1918 ranges"),
        ("How NAT with ports works", [
            F("chain", ("One public address for the whole home", [("Laptop", "192.168.1.10:51000"), ("Router with NAT", "rewrites the source"), ("Internet", "sees 203.0.113.5:40001"), ("Web server", "replies to that")], [], 4),
              "Outgoing translation", "Follow left to right. The server never sees the private address."),
            T(["Inside address and port", "Public address and port", "Talking to"], [["192.168.1.10:51000", "203.0.113.5:40001", "93.184.215.14:443"], ["192.168.1.11:51000", "203.0.113.5:40002", "93.184.215.14:443"]]),
            P("The router keeps this table and uses the public port to send each reply to the right device.", "By this I mean: two devices can even use the same inside port, because the outside ports differ."),
        ], "Translation table"),
        ("What NAT breaks, and the fixes", [
            F("compare", ("Outgoing and incoming", [("Outgoing", ["A table entry is created", "Replies find their way", "Works without setup"]), ("Incoming", ["No entry exists", "The router drops it", "Needs port forwarding"])]),
              "Why outside cannot simply call in", "Compare the columns. Only connections started from inside create an entry."),
            T(["Method", "What it does"], [["Port forwarding", "A fixed rule: public port 8080 goes to one inside device"], ["STUN", "A device learns its public address and port"], ["TURN", "Traffic is relayed by a server when direct contact fails"], ["Keepalive", "Small messages stop the table entry from expiring"]]),
            ("key", "NAT saves addresses. It is not a firewall, although it happens to block unrequested connections."),
        ], "Port forwarding, STUN, TURN"),
    ],
    [P("A video call between two homes must pass two NAT routers.", "That is, the apps use STUN to discover their public addresses and fall back to a TURN relay.")],
    [["ipconfig, then search the web for 'what is my IP'", "Your private and public addresses differ"], ["netstat -an", "Your open connections and their local ports"]],
    [["The public IP is my laptop's address", "It is usually the router's or the provider's"], ["NAT is security", "Use firewall rules for security"], ["Port forwarding always works", "Not behind carrier-grade NAT"]],
    [["What is PAT?", "Sharing one address by giving each connection its own port"], ["Name one private range", "10.0.0.0/8"], ["Why are keepalives sent?", "To keep the NAT entry alive"]],
    ["RFC 1918, Address Allocation for Private Internets", "RFC 3022, Traditional NAT", "RFC 8489, STUN"]),

note("0.0.11", "The IP Packet, TTL, Fragmentation and MTU", "Intermediate",
    "A close look at what an IPv4 packet carries and what happens when it is too big for a link.",
    [["1981", "IPv4 header defined", "RFC 791"], ["1990", "Path MTU Discovery", "RFC 1191"], ["1998", "DSCP redefined the service byte", "RFC 2474"], ["2001", "Explicit Congestion Notification", "RFC 3168"]],
    [P("Each network type had its own largest frame size.", "That is, a packet that fitted one network could be too large for the next, so IP needed a way to cope.")],
    [["Packet", "A small parcel of data", "One IP datagram"], ["Header", "What comes at the head", "Addresses and control fields"], ["TTL", "Time To Live", "Stops endless loops"], ["MTU", "Maximum Transmission Unit", "1500 bytes on Ethernet"], ["Fragment", "A broken-off piece", "Part of a large packet"]],
    [
        ("The header", [
            F("fields", ("IPv4 header, 32 bits per row", [[("Version", "4 bits", 4), ("IHL", "4 bits", 4), ("DSCP, ECN", "8 bits", 8), ("Total length", "16 bits", 16)], [("Identification", "16 bits", 16), ("Flags", "3 bits", 6), ("Fragment offset", "13 bits", 10)], [("TTL", "8 bits", 8), ("Protocol", "8 bits", 8), ("Header checksum", "16 bits", 16)], [("Source IP address", "32 bits", 32)], [("Destination IP address", "32 bits", 32)]]),
              "The 20-byte header", "Read row by row, left to right. Options may follow, up to 60 bytes in total, followed by the data."),
            T(["Field", "Why it exists"], [["IHL", "Header length, so the data's start is known"], ["Total length", "Whole packet size, at most 65,535 bytes"], ["TTL", "Lowered by each router; the packet dies at 0"], ["Protocol", "What is inside: 1 ICMP, 6 TCP, 17 UDP"], ["Checksum", "Detects a damaged header only"]]),
        ], "Every field"),
        ("Fragmentation", [
            P("If a packet is larger than the next link's MTU, a router may split it, unless the Don't Fragment flag is set.", "That is, the pieces travel separately and only the final receiver puts them together."),
            T(["Fragment", "Data bytes", "Offset field", "More fragments?"], [["1", "1480", "0", "Yes"], ["2", "1480", "185", "Yes"], ["3", "1020", "370", "No"]]),
            P("This is a 4000-byte packet crossing a 1500-byte link. The offset counts in units of 8 bytes.", "For example, 185 times 8 is 1480, where the second piece begins."),
            P("Losing one fragment loses the whole packet.", "That is why modern systems try hard not to fragment."),
        ], "Splitting and offsets"),
        ("Path MTU Discovery", [
            F("seq", ("Finding the smallest MTU on the path", ["Sender", "Router", "Receiver"], [(0, 1, "1500 bytes, do not fragment"), (1, 0, "ICMP: too big, MTU is 1400"), (0, 2, "1400 bytes")]),
              "Ask, learn, shrink", "The router refuses the large packet and reports its limit. The sender then uses the smaller size."),
            P("If a firewall blocks that ICMP message, large transfers hang while small ones work.", "This fault is called a PMTUD black hole."),
        ], "PMTUD"),
    ],
    [P("Over a VPN, login works but file downloads freeze.", "That is, the tunnel adds its own headers, so the usable MTU is below 1500. Lowering the MTU on the tunnel fixes it.")],
    [["ping -f -l 1472 example.com (Windows)", "1472 data + 8 ICMP + 20 IP = 1500, with fragmentation forbidden"], ["netsh interface ipv4 show subinterfaces", "The MTU of each interface"]],
    [["TTL is measured in seconds", "In practice it counts router hops"], ["The checksum protects the data", "It covers only the header"], ["MTU includes the Ethernet header", "MTU is the payload the frame can carry"]],
    [["What is the minimum IPv4 header size?", "20 bytes"], ["Who reassembles fragments?", "The final destination"], ["Which protocol number is UDP?", "17"]],
    ["RFC 791, Internet Protocol", "RFC 1191, Path MTU Discovery", "RFC 8900, IP Fragmentation Considered Fragile"]),

note("0.0.12", "IPv6", "Intermediate",
    "The successor to IPv4: longer addresses, how to read them, how devices configure themselves and how both versions live together.",
    [["1995", "First IPv6 specification", "RFC 1883, Deering and Hinden"], ["1998", "Revised specification", "RFC 2460"], ["2012", "World IPv6 Launch, 6 June", "Internet Society"], ["2017", "IPv6 became a full Internet Standard", "RFC 8200"]],
    [P("IPv4's 4.3 billion addresses were not enough, and NAT was only a patch.", "That is, the Internet needed far more addresses so that every device could have its own.")],
    [["v6", "Version 6; 5 had been used by an experimental protocol", "IPv6"], ["Hextet", "A group of 16 bits written in hex", "2001"], ["SLAAC", "Stateless Address Autoconfiguration", "A device makes its own address"], ["Dual stack", "Two protocol stacks side by side", "IPv4 and IPv6 together"]],
    [
        ("Writing an address", [
            P("An IPv6 address is 128 bits, written as eight groups of four hexadecimal digits.", "That is, hexadecimal uses 0 to 9 and a to f, and each digit stands for 4 bits."),
            F("chain", ("Shortening an address", [("Full", "2001:0db8:0000:0000:0000:ff00:0042:8329"), ("Drop leading zeros", "2001:db8:0:0:0:ff00:42:8329"), ("Join zero groups", "2001:db8::ff00:42:8329")], [], 3),
              "Two shortening rules", "Left to right. The double colon may appear only once, otherwise the length of each gap would be unknown."),
        ], "128 bits, shortening"),
        ("Address types", [
            T(["Type", "Starts with", "Use"], [["Global unicast", "2000::/3", "Public Internet"], ["Link-local", "fe80::/10", "This link only; every interface has one"], ["Unique local", "fc00::/7", "Private networks"], ["Multicast", "ff00::/8", "A group; replaces broadcast"], ["Loopback", "::1", "This machine"]]),
            F("fields", ("A typical global address", [[("Routing prefix", "48 bits, from the provider", 48), ("Subnet", "16 bits", 30), ("Interface ID", "64 bits, the device", 50)]]),
              "Three parts", "Read left to right: which organisation, which of its subnets, which device."),
        ], "Global, link-local, multicast"),
        ("Self-configuration", [
            F("seq", ("SLAAC with Neighbor Discovery", ["Device", "Router"], [(0, 1, "Router Solicitation: any router?"), (1, 0, "Router Advertisement: prefix 2001:db8:1::/64"), (0, 1, "Neighbor Solicitation: is my address in use?")]),
              "A device builds its own address", "The device joins the advertised prefix to its own interface ID, then checks that nobody else has it."),
            P("Neighbor Discovery uses ICMPv6 and takes over the job of ARP.", "That is, blocking all ICMPv6 breaks IPv6."),
        ], "NDP and SLAAC"),
        ("IPv4 compared, and moving over", [
            T(["", "IPv4", "IPv6"], [["Address size", "32 bits", "128 bits"], ["Header", "20 to 60 bytes", "40 bytes fixed"], ["Fragmentation", "Routers may", "Only the sender"], ["Broadcast", "Yes", "No"], ["NAT", "Common", "Not needed"]]),
            T(["Transition method", "Idea"], [["Dual stack", "Run both and prefer IPv6"], ["Tunnelling", "Carry IPv6 inside IPv4"], ["NAT64 with DNS64", "Let IPv6-only clients reach IPv4 servers"]]),
        ], "Dual stack, NAT64"),
    ],
    [P("A mobile operator gives phones only IPv6.", "That is, sites with no IPv6 address are reached through NAT64, so an app must use names and not fixed IPv4 addresses.")],
    [["ipconfig or ip -6 addr", "Your link-local and global addresses"], ["ping -6 google.com", "Whether IPv6 works end to end"]],
    [["IPv6 is automatically secure", "You still need firewall rules"], ["An interface has one address", "It normally has several"], ["IPv6 replaces DNS", "Names matter even more"]],
    [["How long is an IPv6 address?", "128 bits"], ["What does fe80:: indicate?", "A link-local address"], ["What replaced ARP?", "Neighbor Discovery"]],
    ["RFC 8200, IPv6 Specification", "RFC 4291, IPv6 Addressing Architecture", "RFC 4861 and RFC 4862, Neighbor Discovery and SLAAC"]),

note("0.0.13", "Routing: How Packets Find Their Way", "Intermediate",
    "How routers choose the next hop, how they learn routes, and how the whole Internet agrees on paths with BGP.",
    [["1956", "Shortest path algorithm devised, published 1959", "Edsger Dijkstra"], ["1988", "RIP documented", "RFC 1058"], ["1989", "First versions of OSPF and BGP", "RFC 1131 and RFC 1105"], ["1998", "OSPF version 2", "RFC 2328, John Moy"], ["2006", "BGP-4 current specification", "RFC 4271"]],
    [P("Routes were typed into routers by hand.", "That is, when a link failed, traffic was lost until a person noticed and changed the tables.")],
    [["Route", "A way to a destination", "10.2.0.0/16 via 10.0.0.2"], ["OSPF", "Open Shortest Path First", "Inside one organisation"], ["BGP", "Border Gateway Protocol", "Between organisations"], ["Autonomous system", "A network that governs itself", "AS15169 is Google"], ["Peering", "Two networks meeting as equals", "Exchange traffic directly"]],
    [
        ("The routing table", [
            T(["Destination", "Next hop", "Interface"], [["10.1.0.0/16", "directly connected", "eth0"], ["10.2.0.0/16", "10.0.0.2", "eth1"], ["10.2.5.0/24", "10.0.0.3", "eth2"], ["0.0.0.0/0", "203.0.113.1", "eth3"]]),
            P("When several routes match, the longest prefix wins.", "That is, a packet for 10.2.5.9 takes the /24 line, not the /16 line, because it is more specific."),
            F("chain", ("What a router does with each packet", [("Read", "destination IP"), ("Match", "longest prefix"), ("Lower TTL", "by one"), ("Send", "new frame to next hop")], [], 4),
              "Forwarding one packet", "Every router repeats these four steps. No router plans the whole journey."),
        ], "Longest prefix match"),
        ("Static and dynamic routing", [
            F("compare", ("Two ways to fill the table", [("Static", ["Typed by a person", "Predictable", "No automatic repair"]), ("Dynamic", ["Learned from neighbours", "Adapts to failures", "Needs a routing protocol"])]),
              "Static and dynamic", "Small networks often use static routes; anything with spare paths uses a protocol."),
            T(["Protocol", "Kind", "Chooses by", "Used where"], [["RIP", "Distance vector", "Fewest hops, at most 15", "Teaching, very small networks"], ["OSPF", "Link state", "Lowest cost, using Dijkstra", "Inside companies"], ["IS-IS", "Link state", "Lowest cost", "Large providers"], ["BGP", "Path vector", "Policy, then shorter AS path", "Between networks"]]),
        ], "RIP, OSPF, BGP"),
        ("The Internet: autonomous systems", [
            F("star", ("Networks meeting each other", ("Internet exchange", "shared meeting point"), [("Your ISP", "access"), ("Transit provider", "paid carriage"), ("Cloud company", "services"), ("Content network", "video"), ("University", "research"), ("Another ISP", "peer")]),
              "Peering at an exchange", "Each outer box is a separate autonomous system. They swap traffic at the centre and announce their routes with BGP."),
            F("seq", ("BGP announcement travels", ["AS 1: owns the prefix", "AS 2", "AS 3"], [(0, 1, "I can reach 198.51.100.0/24"), (1, 2, "Reach it via AS 2, AS 1")]),
              "The path grows at each step", "Each network adds its number. A network that sees its own number rejects the route, which prevents loops."),
            P("BGP largely trusts what neighbours announce.", "By this I mean: a wrong announcement can pull traffic to the wrong place. In February 2008 an announcement from Pakistan made YouTube unreachable for much of the world, and in October 2021 Facebook withdrew its own routes and disappeared for hours."),
        ], "AS, peering, incidents"),
    ],
    [P("A request from Dhaka to a server abroad crosses perhaps ten to twenty routers in several autonomous systems.", "That is, each picks only the next hop, using routes agreed by BGP between networks and by protocols such as OSPF within them.")],
    [["route print (Windows) or ip route", "Your own routing table"], ["tracert or traceroute", "The hops in practice"]],
    [["The router knows the whole path", "It knows the next hop"], ["BGP picks the fastest path", "It follows policy, not measured speed"], ["Traffic returns the same way", "Return paths often differ"]],
    [["Which route wins?", "The longest matching prefix"], ["What protocol runs between autonomous systems?", "BGP"], ["What does 0.0.0.0/0 mean?", "The default route"]],
    ["RFC 4271, BGP-4", "RFC 2328, OSPF Version 2", "E. W. Dijkstra, A note on two problems in connexion with graphs, 1959"]),
]
