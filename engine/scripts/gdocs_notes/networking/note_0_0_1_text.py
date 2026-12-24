"""Text of note 0.0.1. Block format is described in full_lib.py."""

CODE_SERVER = """
# server.py
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 5000))
    server.listen()
    conn, address = server.accept()
    with conn:
        data = conn.recv(1024)
        conn.sendall(data.upper())
"""

CODE_CLIENT = """
# client.py
import socket

with socket.create_connection(("127.0.0.1", 5000), timeout=3) as client:
    client.sendall(b"hello")
    print(client.recv(1024).decode())
"""

CODE_TEST = """
# test_network.py  (start server.py first)
import socket

def ask(port, message):
    with socket.create_connection(("127.0.0.1", port), timeout=3) as s:
        s.sendall(message)
        return s.recv(1024)

assert ask(5000, b"hello") == b"HELLO"          # the normal case

try:
    ask(5999, b"hello")                          # nobody listens here
except OSError as error:
    print("failed safely:", type(error).__name__)
"""

STEPS = [
("1. The problem it solves", [
    "In real life: most of what you meet in a network is physical things you can touch, plus software that uses them. This is a picture, not the definition; the official definition opens step 4. The things are phones, laptops, cables, Wi-Fi antennas and small boxes with blinking lights (hardware, which means physical equipment). The software is the set of programs running on that equipment (a program is a list of instructions a machine follows). By this I mean that when you look behind a home desk, the tangle of cables and the router with its lights are the network you are reading about [1].",
    ("fig", "d01_home"),
    "Now picture a world with none of those joins. You have a photo on one computer and your colleague needs it on another. That is, the photo is stuck inside the first machine, because nothing connects the two. Someone must copy it onto a stick, walk across the room and copy it again.",
    "That is tiresome for one photo, and it is impossible for a bank. In other words, a bank with branches in fifty towns cannot send a person on a bus every time a customer takes out money. The other branches would not know the new balance until the bus arrived, so a customer could spend the same money twice.",
    "Early computers had exactly this pain. They were very expensive, large and few, and people far away could not use them without travelling or posting stacks of cards [7]. By this I mean that the costly machine sat idle while its users were on the road.",
    "A network solves this by giving data its own way to travel. ==Data moves, and people stay where they are.== For example, the bank branch sends the new balance in under a second, and every other branch can see it.",
    'Think of the last photo you sent to a friend. For example, it arrived without either of you moving or copying anything by hand.',
    ("fig", "d02_problem"),
]),
("2. Real-life analogy", [
    "Think of the postal service. You do not build a private road to every friend. That is, you hand a letter to the nearest post office, and a chain of other people moves it forward.",
    "First, you write the address on the envelope. In a network, every piece of data also carries an address. For example, a photo you upload is cut into many small pieces, and each piece is addressed, just like many envelopes.",
    "Second, the post office does not deliver to another country by itself. It passes the letter to a sorting centre, which chooses the next leg. In other words, nobody along the way needs to know the whole journey; each one only needs to know the next step.",
    "Third, many letters share the same van. A network is the same: your message and your neighbour's video travel on the same cable, one small piece after another. By this I mean that you do not get your own private wire across the world.",
    'Fourth, the post office can lose a letter, and so can a network. That is, important data needs a way to notice the loss and send again.',
    ("fig", "d03_analogy"),
    "Where the analogy stops: a letter takes days, while data takes thousandths of a second. A post office also rarely copies your letter, but network equipment handles copies of your data at every hop (a hop is one step from one device to the next). That is, anyone who controls a middle point can see unprotected data, which is why encryption (scrambling data so only the right reader understands it) matters later in this series.",
]),
("3. Before you start: the basics", [
    "Learn these words first. Each one is used on almost every page that follows, so it is worth two minutes now [2]. That is, the rest of the note becomes easy once these are clear.",
    ("table", ["Word", "Plain meaning", "Everyday example"], [
        ["Data", "Information stored as bits (a bit is a single 0 or 1)", "The text of a message, a photo"],
        ["Byte", "A group of 8 bits", "One English letter"],
        ["Node", "Any device that is part of a network", "Phone, printer, router"],
        ["Host", "A node that runs programs and has its own address [3]", "Your laptop, a web server"],
        ["Link", "The direct path between two nodes", "One cable, or one Wi-Fi connection"],
        ["Packet", "A small piece of data with addresses attached", "One slice of a large photo"],
        ["Protocol", "An agreed set of rules for talking", "Say hello, wait, then ask"],
        ["Client", "The side that asks", "Your browser"],
        ["Server", "The side that answers", "The program that returns a web page"],
    ]),
    "Notice that client and server are roles, not kinds of machine. For example, your laptop is a client when it opens a website, and it becomes a server the moment another computer asks it for a file.",
    "Notice also that a host and a link are different kinds of thing. In other words, a host is a place where messages start or end, and a link is the road between two places.",
]),
("4. The concept in detail", [
    "Official definition of computer network (RFC 1983, glossary entry \"network\"): \"A computer network is a data communications system which interconnects computer systems at various different sites.\" [9]",
    "That is, a network is a whole system whose job is to carry data, and what it joins together are computers that sit in different places.",
    "In simple words: computers in different places, connected so that they can send data to each other.",
    "Official definition of host (RFC 1122, section 1.1.1): \"A host computer, or simply \"host,\" is the ultimate consumer of communication services.\" [10]",
    "That is, a host is where the data is finally used. The devices in the middle only pass it along.",
    "In simple words: a host is the machine at the end of the road, such as your phone or a web server.",
    "Official definition of client (RFC 1983, glossary entry \"client\"): \"A computer system or process that requests a service of another computer system or process.\" [9]",
    "That is, the word describes a role, and the one holding it is the side that asks. A single program can hold it, not only a whole machine.",
    "In simple words: the client is the one who asks.",
    "Official definition of server (RFC 1983, glossary entry \"server\"): \"A provider of resources (e.g. file servers and name servers).\" [9]",
    "That is, a server is the side that hands something out, such as files or names.",
    "In simple words: the server is the one who answers.",
    "Official definition of local area network (LAN) (RFC 1983, glossary entry \"Local Area Network (LAN)\"): \"A data network intended to serve an area of only a few square kilometers or less.\" [9]",
    "That is, what makes it local is the small area it is built to cover.",
    "In simple words: the network of one home, office or campus.",
    "Official definition of wide area network (WAN) (RFC 1983, glossary entry \"Wide Area Network (WAN)\"): \"A network, usually constructed with serial lines, which covers a large geographic area.\" [9]",
    "That is, what makes it wide is distance. Serial lines are links that send bits one after another between two far points.",
    "In simple words: a network that joins cities or countries.",
    "Definition of peer-to-peer (P2P) (Wikipedia, Peer-to-peer): \"Peer-to-peer (P2P) computing or networking is a distributed computing or networking architecture in which participants share part of their own resources, such as processing power, storage, or network capacity.\" [11]",
    "That is, the members of the network lend each other what they have. No single central machine owns all of it.",
    "In simple words: neighbours who share tools directly, without a rental shop.",
    "In real life: the equipment is hardware, and the rules are carried out by software. A network card (a chip with a socket or an antenna) is something you can hold. The protocol running on it is invisible, like the grammar of a language.",
    "Why this matters so much: almost every system you will ever design is more than one machine. The moment there are two machines, everything they do together crosses a network, so its limits become the limits of your system [2]. That is, if the network is slow, lossy or broken, the best code on either side cannot hide it.",
    "Put in the everyday words of this note, a network is ==two or more devices that exchange data over paths by following agreed rules==. By this I mean that three ingredients must all be present, and a missing one gives you no network at all.",
    "First, there are devices. A device that only starts or ends messages is called a host. A device that only passes messages along is a forwarding device, such as a switch or a router. That is, some machines are the people talking, and others are the helpers carrying the words.",
    "Second, there are paths, also called transmission media (the material a signal moves through). Copper cable carries electrical pulses, glass fibre carries flashes of light and radio carries waves through the air. In other words, the same bit becomes a voltage, a flash or a wave depending on the road it takes.",
    "Third, there are protocols (agreed rules). They settle who may speak and when, how a message is shaped, how the destination is named, and what to do if a piece goes missing [8]. For example, two radios that transmit at the same instant on the same channel garble each other, so Wi-Fi has a rule about listening before speaking.",
    "Fourth, data usually travels in packets rather than as one long stream. A large file is cut into small pieces, each piece is addressed and sent, and the receiver puts them back together. Why does that help? Because one huge file cannot then block everyone else, and a single damaged piece can be sent again without repeating the whole file [5].",
    "Fifth, a network has two basic numbers that describe its quality. Latency (the time one piece takes to arrive) is like the length of a road. Bandwidth (how much data the path can carry each second) is like the number of lanes. That is, a wide road can still be a long road, so a fast download speed does not promise a quick reply.",
    "What this is NOT: a network is not the Internet, because a single cable between two computers is already a network. It is not the Web, because the Web is one service that runs on top of the Internet. And it does not make communication safe or reliable by itself; those qualities are added by further rules.",
    ("fig", "d04_concept"),
    ("key", "A network is devices, paths and rules. Every later topic in this series explains one of these three."),
]),
("5. Concept Buildup: From Zero to Scale", [
    "We now grow a network one step at a time. At each stage something breaks, and that break is the reason the next part was invented. That is, you will see why the parts exist before you memorise their names.",
    "Stage 1 is the smallest possible network: two computers and one cable. It already has all three ingredients, because there are devices, a path and rules on both sides.",
    ("fig", "d05_two"),
    "A third computer arrives, and there is no free socket. We could add more cards and more cables, so that every pair has its own wire. For example, four computers would need six cables, and ten computers would need forty-five. That is why Stage 2 puts one shared box in the middle, called a switch.",
    ("fig", "d06_switch"),
    "Stage 2 works well for one home or one office. Now you want to reach a company in another town, and you cannot run your own cable across the country. In other words, you need a device at the edge of your network that hands traffic to someone else's network. That device is a router.",
    ("fig", "d07_internet"),
    "Stage 3 joins networks to networks. Each owner looks after its own part and agrees to carry traffic onward for others. By this I mean that the Internet grows without any single company building all of it [7].",
    "Each stage added exactly one new part to fix exactly one problem. First, the cable joined two machines. Second, the switch joined many machines. Third, the router joined many networks.",
]),
("6. Where it fits in system design", [
    "Networking sits underneath every other topic. That is, you meet it at all four levels of design, although what you care about changes at each level.",
    ("table", ["Design level", "What you decide about the network", "Example question"], [
        ["Requirements", "How fast, how available, how far the users are", "Must a reply arrive within 200 milliseconds?"],
        ["High-level design (current focus)", "Which machines talk, through which entry points", "Do users reach one region or three?"],
        ["Application architecture", "Which protocol each service uses", "Request and reply, or a live connection?"],
        ["Low-level design", "Sockets, timeouts, retries in the code", "What happens if the reply never comes?"],
    ]),
    "Your current level is the high-level picture. For example, when you draw a box for a user, a box for a server and an arrow between them, that arrow is a network. In other words, every arrow in a design diagram hides cables, routers, delay and the chance of failure.",
    "A beginner treats the arrow as instant and perfect. A senior designer asks how long it takes, how much it can carry and what happens when it breaks.",
]),
("7. The parts", [
    "Here are the building blocks. That is, almost any network you meet is assembled from this short list [1].",
    ("table", ["Part", "Hardware or software", "Its job", "If it fails"], [
        ["End host", "Hardware running software", "Starts or finishes a message", "That one user or service is gone"],
        ["Network card", "Hardware", "Turns data into signals and back", "The host is cut off"],
        ["Cable or radio", "Physical medium", "Carries the signals", "That link is silent"],
        ["Switch", "Hardware", "Joins devices inside one local network", "Every device on it loses contact"],
        ["Router", "Hardware or software", "Joins one network to another", "The local network loses the outside"],
        ["Protocol", "Software rules", "Makes both sides understand each other", "Signals arrive but mean nothing"],
    ]),
    "Read the last column carefully, because it is the designer's column. For example, a failed laptop hurts one person, while a failed router can stop a whole office.",
    "Why does the middle point matter so much? The graph below answers with numbers. A full mesh of n devices needs n × (n − 1) ÷ 2 cables, while a star needs only n.",
    ("graph", "d13_graph", [
        ("First,", "the X axis is the number of devices and the Y axis is the number of cables. At two devices there is hardly any difference."),
        ("Second,", "follow the red curve: it bends upward, because each new device must be wired to every device already there. The green line rises by exactly one cable per device."),
        ("Third,", "the senior lesson is that anything growing with the square of its size will not scale. So designers add a middle point, and then must protect it from failing."),
    ]),
]),
("8. How the parts cooperate", [
    "Now watch the parts work together to move one message. That is, we follow the data from the program that creates it to the program that reads it.",
    "Step 1: a program creates the data and hands it to the machine's networking software. The program does not know or care whether the path is copper, glass or radio.",
    "Step 2: the network card turns the data into signals. For example, a Wi-Fi card turns it into radio waves, and an Ethernet card turns it into electrical pulses.",
    "Step 3: the signals cross the path. On a longer journey, switches and routers read the address at each hop and send the data onward. In other words, step 3 may repeat many times.",
    "Step 4: the receiving card turns signals back into data, and the operating system (the software that runs the machine) gives it to the program that is waiting for it.",
    "Finally, a reply travels the same way in the opposite direction. By this I mean that most conversations are round trips, so the delay you feel is the journey there plus the journey back.",
    "Each part trusts the part below it and hides it from the part above. That is called layering (stacking jobs so that each one can change without breaking the others), and it has its own note later in this series.",
    ("fig", "d08_cooperate"),
]),
("9. Real-world example", [
    "Take a chat app that sends a message to a friend. You type See you at 6 and tap Send. That is, one tap is about to use every part you have just learned.",
    ("table", ["Word you need", "Meaning in this example"], [
        ["App", "The chat program on your phone, which is the client"],
        ["Chat server", "The company's computer that receives messages and passes them on"],
        ["Wi-Fi router", "The box at home that links your phone to the provider"],
        ["Delivered tick", "A small reply that proves the message arrived"],
    ]),
    "Step 1: your phone turns the words into data and sends it by radio to the Wi-Fi router. You see a clock icon, because nothing is confirmed yet.",
    "Step 2: the router passes the data to your provider. Step 3: routers along the way move it to the chat company's server. That is, several owners carry one short sentence.",
    "Step 4: the server finds where your friend's phone is connected and pushes the message there. A small reply comes back, and your screen shows a tick. This walk-through is a typical simplified design, not the inside of any particular company.",
    "Without it: with no network, the words stay on your phone, and your friend waits at the wrong time. With it: the message arrives in moments, wherever your friend happens to be.",
    "Real products doing these jobs include home routers from many vendors, fibre or mobile networks from providers, and chat services such as WhatsApp or Signal. Their inner designs differ and are not all public.",
    "What to notice: First, your phone never connects straight to your friend's phone here; that is, the server is the meeting point. Second, the delivered tick is itself a network message; in other words, confirmation costs a trip. Third, if the Wi-Fi drops, the app keeps the message and retries; by this I mean that good software expects the network to fail.",
    ("fig", "d09_realworld"),
]),
("10. Where you will use it", [
    "You use this idea whenever two programs are not in the same process (a process is one running program). That is, it is nearly every working day of a system designer.",
    ("table", ["Situation", "What the network is doing", "What you must think about"], [
        ["Website or mobile app", "Carries requests and replies", "Delay for users far away"],
        ["Service calling a database", "Carries queries inside a data centre", "Timeouts and connection limits"],
        ["Payments", "Carries money instructions", "Never charging twice after a retry"],
        ["Video call", "Carries a steady stream of small pieces", "Loss and delay matter more than perfection"],
        ["Office and home", "Shares printers, files and one Internet line", "Who may join the network"],
    ]),
    "You can recognise a networking problem by its words: slow, timed out, cannot connect, works on my machine. For example, a program that runs perfectly on one laptop and fails between two is usually meeting the network for the first time.",
    "It is not the main tool when everything happens inside one program. In other words, two functions calling each other need no network, and adding one would only make them slower and more fragile.",
]),
("11. What happens inside the tools", [
    "When your code sends something, several layers inside one computer do work you never see [2]. That is, one line of code starts a small production line.",
    "First, your program writes bytes into a socket (a software object that stands for one end of a conversation). To the program, it feels like writing into a file.",
    "Second, the operating system copies those bytes into its own memory and cuts them into pieces of a suitable size. On a typical Ethernet link, one frame carries about 1,500 bytes of data. For example, a photo of 3 megabytes becomes about two thousand pieces.",
    "Third, it attaches headers (labels in front of the data) holding the addresses and numbering. In other words, each piece is put into an envelope with a sender, a receiver and a position in the sequence.",
    "Fourth, the driver (software that controls one piece of hardware) hands the pieces to the network card, and the card sends the signals. On arrival the same steps run in reverse.",
    "Why should you care? Because each layer has limits. By this I mean that a server can run out of sockets, memory or bandwidth long before it runs out of processor power.",
    "Tools such as Wireshark (a free program that records and shows packets) let you watch these pieces yourself. Only capture traffic on a network you are allowed to inspect.",
    ("fig", "d10_inside"),
]),
("12. See it in code", [
    "Here is the smallest network conversation you can run. Both programs run on your own computer, using the address 127.0.0.1 (which always means this same machine).",
    ("code", CODE_SERVER),
    ("code", CODE_CLIENT),
    "Line 2: the server imports Python's socket module, the door to the operating system's networking. Line 4: AF_INET means Internet addresses, and SOCK_STREAM means a reliable stream (TCP).",
    "Line 5 to 6: bind claims port 5000 (a port is a number that picks one program on a machine), and listen says the server is ready. Line 7: accept waits until a client arrives.",
    "Line 9 to 10: the server receives up to 1,024 bytes, turns them into capital letters and sends them back. The client connects with a three second limit, sends hello and prints the reply.",
    "Using it: run python server.py in one terminal, then python client.py in a second terminal. The second terminal prints HELLO. That is, two separate programs have just exchanged data by following shared rules.",
    ("fig", "d11_code"),
]),
("13. Error handling and testing", [
    "A network fails in ordinary ways, and good code expects each one. That is, failure is normal behaviour that you design for.",
    ("table", ["What fails", "What the program sees", "Safe reaction"], [
        ["Nobody is listening", "Connection refused", "Report it clearly, retry later"],
        ["The other side is silent", "Timeout", "Stop waiting after a limit"],
        ["The path breaks mid-way", "Connection reset or short data", "Check how much arrived"],
        ["The network is very slow", "Replies arrive late", "Set a deadline and show the user"],
    ]),
    "==Always set a timeout on every network call.== Without one, a program can wait for ever, and all its workers slowly fill up with stuck calls. For example, one silent database can freeze a whole website in this way.",
    "Test the normal case and also the bad cases. The code below checks a correct reply, then deliberately calls a port where nothing listens. In other words, the second test passes only if the failure is handled.",
    ("code", CODE_TEST),
    "When a real network misbehaves, check from the nearest link outward. By this I mean: your own address first, then the router, then a far machine and finally the program itself.",
    'Write down each step and its result. That is, the next person can see where the path was healthy and where it stopped.',
    'Fix the nearest broken link first. In other words, a fault close to you can hide every fault further away.',
    ("fig", "d12_test"),
]),
("14. Going deeper", [
    "Networks are often described by the area they cover. That is, the name tells you roughly how far data travels and who owns the cables [1].",
    "Delay has a floor that money cannot remove. Light in glass fibre covers about 200 kilometres in one millisecond, so a place 8,000 kilometres away needs at least 40 milliseconds each way and 80 for a round trip. In other words, no faster computer can make a distant reply instant.",
    "That is why large services put copies of their content near users. For example, a CDN (content delivery network, a set of servers spread around the world) answers from a nearby city instead of from another continent.",
    "Bandwidth and latency also limit different things. A large backup cares about bandwidth, while a game or a payment screen cares about latency. By this I mean that buying a wider pipe does not help a program that makes a hundred small requests one after another.",
    "There is also a difference between circuit switching (reserving one path for the whole conversation, as old telephone calls did) and packet switching (sharing paths piece by piece). Computer networks chose packet switching because computer traffic comes in bursts, and a reserved path would sit idle between them [5].",
    "Finally, the designs you saw have names. Wiring everything to one middle box is a star topology (topology means the shape of the connections), and wiring every pair is a mesh. Real networks mix them, using stars at the edges and partial meshes between important routers.",
    ("fig", "d14_scale"),
]),
("15. Origin and why it has this name", [
    "Nobody invented networking in one day. That is, it grew from the telegraph and the telephone into computers talking to computers. The name network has stayed while the machines changed; the first ARPANET message was sent in 1969 [7]. Ethernet was published in 1976 [6], and the switch to TCP/IP followed a 1981 plan [4]. The word host is defined in RFC 1122 of 1989 [3].",
    ("table", ["Year", "What happened", "Who or which source"], [
        ["1844", "A long-distance telegraph message was sent from Washington to Baltimore", "Samuel Morse"],
        ["1876", "The telephone was patented", "Alexander Graham Bell"],
        ["1964", "Sending small blocks over many paths was described", "Paul Baran, RAND [5]"],
        ["1969", "The first ARPANET message travelled between two universities", "UCLA to Stanford Research Institute [7]"],
        ["1973 to 1976", "Ethernet was built and published for local networks", "Robert Metcalfe and David Boggs [6]"],
        ["1983", "ARPANET switched to TCP/IP on 1 January", "Plan published as RFC 801 [4]"],
        ["1989 to 1991", "The World Wide Web was proposed and released", "Tim Berners-Lee, CERN [7]"],
    ]),
    "The word network joins net and work. A net is many knots joined by threads; in a computer network, the knots are devices and the threads are links. The ending work means a structure that has been made, as in framework.",
    "The name fits the idea well, because it stresses many things joined together rather than one thing. Internet is short for internetwork, meaning a network between networks.",
    "Caution: network is also used for people, roads and television stations, and many people say Internet or Web when they mean network. The three words are different.",
    "Please verify: the word network was used for net-like fabric centuries before computers; check a historical dictionary for the exact first date.",
]),
("16. How it breaks at 3 AM", [
    "Networks rarely fail politely. That is, you usually learn about it from an alarm in the night, not from a tidy error message.",
    ("table", ["Failure", "Blast radius (how much it hurts)", "How you notice", "Recovery"], [
        ["A cable or port dies", "One machine", "Its health check fails", "Move to another port, replace the cable"],
        ["A switch dies", "Every machine plugged into it", "A whole rack goes silent", "Spare switch, two cards per server"],
        ["The only router dies", "The whole site loses the outside", "All external checks fail at once", "Second router that takes over"],
        ["The provider has an outage", "All users on that line", "Internal checks pass, external fail", "A second provider"],
        ["The network is slow, not down", "Everything feels stuck", "Response times climb, then timeouts", "Timeouts, shed load, find the full link"],
    ]),
    "First, find out how far the damage reaches: one machine, one rack or everything. Second, check what changed just before the alarm, because a new setting is a common cause. Third, restore service using the spare path, and only then study the cause.",
    "The deepest lesson is about the single point of failure (one part whose loss stops everything). For example, two servers behind one router are still only as safe as that router.",
    "A slow network is often worse than a dead one. In other words, a dead link is noticed quickly and replaced, while a slow one keeps every request waiting and can drag down healthy services with it.",
    ("fig", "d15_fail"),
]),
("17. Common beginner mistakes", [
    "These mistakes are easy to make because a network seems to work perfectly while you develop on one machine. That is, your laptop hides delay and failure from you.",
    ("table", ["Mistake", "Why it happens", "What is true"], [
        ["Network and Internet are the same thing", "Most people only meet the Internet", "Two joined computers are already a network"],
        ["The network is reliable", "It worked every time in testing", "Packets get lost and links break"],
        ["A call returns instantly", "On one machine it almost does", "Far calls take many milliseconds"],
        ["More bandwidth fixes slowness", "Speed adverts talk about megabits", "Delay is a separate limit"],
        ["A server is a special big computer", "Pictures show large racks", "Server is a role; a laptop can do it"],
        ["Wi-Fi and Internet mean the same", "Both stop together at home", "Wi-Fi is only the local radio link"],
    ]),
    "The second row is the most expensive one. For example, code that never expects a lost reply may charge a customer twice when it tries again.",
    "To avoid these mistakes, ask what happens if this arrow is slow, and what happens if it never answers. In other words, question every line you draw.",
]),
("18. Close relatives", [
    "These words are often mixed up with network. That is, each one is related but means something narrower or wider.",
    ("table", ["Term", "How it relates", "The difference"], [
        ["Internet", "A network of networks", "Global, and owned by many parties"],
        ["World Wide Web", "A service running on the Internet", "Pages and links, using HTTP"],
        ["Intranet", "A private network of one organisation", "Outsiders cannot enter"],
        ["Distributed system", "Programs on many machines working as one", "It is software that depends on a network"],
        ["Bus inside a computer", "Also moves data between parts", "Stays inside one machine"],
    ]),
    "The pair worth remembering is network and distributed system. In other words, the network is the road, and the distributed system is the business that uses the road to deliver something.",
    "A second useful pair is Internet and Web. For example, email travels over the Internet without being part of the Web.",
]),
("19. When to use it and trade-offs", [
    "Connecting machines gives you sharing, more capacity and survival when one machine dies. It also gives you delay, failure and attackers. That is, every new connection is a benefit that you pay for.",
    ("table", ["Choice", "Benefit", "Cost", "Pick it when"], [
        ["Keep it on one machine", "Simple, fast, little to break", "One machine's limits", "The load is small"],
        ["Split over a local network", "More capacity, spare machines", "Timeouts and retries to handle", "One machine is not enough"],
        ["Spread over distant regions", "Close to users, survives a site loss", "High delay between regions, harder data", "Users are worldwide"],
        ["Wired links", "Steady and fast", "Cables to run", "Servers and desks that stay put"],
        ["Wireless links", "Move freely, quick to set up", "Interference and shared air", "Phones and laptops"],
    ]),
    "Start with the simplest design that meets the need. For example, a small internal tool does not need servers on three continents.",
    "When you do add a network hop, ask three questions: how long may it take, what happens if it fails and who is allowed to use it. By this I mean that speed, failure and safety belong in the first drawing, not in a later repair.",
]),
("20. Questions an interviewer may ask", [
    "Interviewers begin with simple questions to see whether you understand the ground you build on. That is, a clear short answer matters more than long words.",
    ("table", ["Question", "Answer"], [
        ["What is a computer network?", "Devices joined by paths that exchange data using agreed rules"],
        ["Host or node: what is the difference?", "A node is any device on the network; a host is a node that starts or ends messages"],
        ["Switch or router?", "A switch joins devices inside one network; a router joins networks"],
        ["Latency or bandwidth?", "Latency is time to arrive; bandwidth is amount per second"],
        ["Why packets instead of one stream?", "Many users can share the path, and only lost pieces are sent again"],
        ["Why is a distant request slow on fast hardware?", "Signals need time to cover distance, and a reply needs a round trip"],
    ]),
    "A strong answer adds one example. For example, after defining latency, say that a server 8,000 kilometres away cannot answer in less than about 80 milliseconds.",
    "If you do not know an answer, say what you would check. For example, you might say that you would first find out which link the request is waiting on.",
]),
("21. Check yourself", [
    "Answer each question aloud before reading the answer. That is, saying it in your own words shows whether you understand it.",
    ("table", ["Question", "Answer"], [
        ["Name the three ingredients of a network.", "Devices, paths and rules"],
        ["Are two computers joined by one cable a network?", "Yes"],
        ["How many cables wire 6 devices to each other in a mesh?", "6 × 5 ÷ 2 = 15"],
        ["How many with a switch?", "6"],
        ["Is your browser a client or a server?", "A client, because it asks"],
        ["Which command shows your computer's own address on Windows?", "ipconfig"],
    ]),
    "If the mesh question was hard, look again at the graph in step 7. In other words, the picture of the two lines is worth more than the formula.",
    "A good final test is to explain this note to a friend using only your home router as the example. That is, if the friend can follow you, you have understood it.",
]),
("22. References", [
    "The numbers in square brackets point to these sources. That is, you can check any claim or read further.",
    ("list", [
        "[1] A. S. Tanenbaum and D. Wetherall, Computer Networks, 5th edition, Pearson, 2011, chapter 1 (uses, hardware, topologies).",
        "[2] J. Kurose and K. Ross, Computer Networking: A Top-Down Approach, 8th edition, Pearson, chapter 1 (hosts, links, packet switching, delay).",
        "[3] RFC 1122, Requirements for Internet Hosts: Communication Layers, 1989 (the meaning of host).",
        "[4] RFC 801, NCP/TCP Transition Plan, J. Postel, 1981 (the switch on 1 January 1983).",
        "[5] P. Baran, On Distributed Communications, RAND Corporation, 1964 (message blocks and many paths).",
        "[6] R. Metcalfe and D. Boggs, Ethernet: Distributed Packet Switching for Local Computer Networks, Communications of the ACM, 1976.",
        "[7] B. Leiner and others, A Brief History of the Internet, Internet Society (ARPANET and the Web).",
        "[8] RFC 9293, Transmission Control Protocol, 2022 (ordering, loss and retransmission).",
        "[9] RFC 1983, https://www.rfc-editor.org/rfc/rfc1983",
        "[10] RFC 1122, https://www.rfc-editor.org/rfc/rfc1122",
        "[11] Wikipedia, https://en.wikipedia.org/wiki/Peer-to-peer",
    ]),
]),
]
