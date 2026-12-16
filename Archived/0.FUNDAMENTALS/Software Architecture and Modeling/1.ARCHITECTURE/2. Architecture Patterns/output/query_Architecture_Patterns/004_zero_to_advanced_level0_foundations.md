# Level 0: Foundations

You need no earlier knowledge. Read the topics in order, because each one uses the words from the ones before it. Answer each Check yourself question before reading on.

## 0.1 What is system design?

The problem: an app that works for 10 people can break when 1 million people use it.

Analogy: cooking for your family needs one stove. Feeding a stadium needs many kitchens, a supply plan and a backup.

How it works: 1. Decide what the app must do. 2. Decide how many people will use it. 3. Choose the parts and how they talk. 4. Decide what happens when a part fails.

![0.1 What is system design? Architecture Diagram](images/01-01-what-is-system-design.svg)

---

Use it: before building anything many people depend on. Skip heavy design for a weekend experiment.

Trade-off and tools: planning costs time but avoids rewrites. Tools: a whiteboard, draw.io, Excalidraw.

Check yourself: why can a working app still be badly designed?

## 0.2 Client and server

The problem: your phone cannot store everyone's data.

Analogy: in a restaurant you (the client) ask, and the kitchen (the server) prepares and sends back.

How it works: 1. The client, such as a browser or phone app, sends a request. 2. The server, a computer that waits for requests, does the work. 3. It sends back a response.

![0.2 Client and server Architecture Diagram](images/02-02-client-and-server.svg)

---

Use it: when many users share data. Skip it for an offline calculator.

Trade-off and tools: central control is easy, but if the server stops, everyone is affected. Tools: Nginx, Node.js, Spring Boot.

Check yourself: in a food app, which side is your phone?

## 0.3 IP address, DNS and HTTP

The problem: the client must find the server and speak a language it understands.

Analogy: an IP address is a house number, DNS is your contact list that turns a name into a number, and HTTP is the agreed way of writing the letter.

How it works: 1. You type a name such as example.com. 2. DNS returns its IP address. 3. The browser sends an HTTP request there. GET reads and POST creates. 4. The reply has a status code: 200 means success, 404 not found, 500 server error. HTTPS is HTTP with encryption.

![0.3 IP address, DNS and HTTP Architecture Diagram](images/03-03-ip-address-dns-and-http.svg)

---

Use it: every website works this way. Other protocols suit special needs such as live games.

Trade-off and tools: DNS answers are cached, so a change can take time to reach everyone. Tools: curl, browser developer tools, Cloudflare DNS.

Check yourself: what does DNS give back?

## 0.4 API

The problem: programs need a clear way to ask each other for things.

Analogy: a restaurant menu lists what you may order without showing how the kitchen works.

How it works: 1. The server publishes endpoints, such as GET /orders/25. 2. The client calls one. 3. The server returns data, often as JSON, a simple text format.

![0.4 API Architecture Diagram](images/04-04-api.svg)

---

Use it: whenever another program needs your features. Inside one small program, a normal function call is enough.

Trade-off and tools: others depend on your API, so changing it can break them. Tools: REST, gRPC, GraphQL, Postman.

Check yourself: why is a menu a good picture of an API?

## 0.5 Database

The problem: data in a program's memory disappears when the program stops.

Analogy: a well organised filing cabinet.

How it works: 1. The server sends a query. 2. The database finds or changes the data. 3. It stores it safely on disk. SQL databases use tables with fixed columns. NoSQL databases use other shapes, such as documents or key and value pairs. An index is like a book's index: it finds rows faster.

![0.5 Database Architecture Diagram](images/05-05-database.svg)

---

Use it: for data that must survive. Skip it for temporary values.

Trade-off and tools: indexes speed up reads but slow down writes. Tools: PostgreSQL, MySQL, MongoDB.

Check yourself: why not keep all orders only in memory?

## 0.6 Cache

The problem: asking the database for the same thing again and again is slow.

Analogy: a sticky note on your desk instead of a walk to the filing cabinet.

How it works: 1. Look in the cache first. 2. If found (a hit), return it. 3. If not (a miss), read the database and save a copy in the cache.

![0.6 Cache Architecture Diagram](images/06-06-cache.svg)

---

Use it: for data read often and changed rarely. Avoid it where old data is dangerous, such as a bank balance used to approve a payment.

Trade-off and tools: speed against freshness. Tools: Redis, Memcached.

Check yourself: what is a cache miss?

## 0.7 Message queue

The problem: some work is slow, such as sending email, and the user should not wait.

Analogy: a restaurant order rail. The waiter clips the ticket and leaves, and the cook takes it when free.

How it works: 1. A producer puts a message in the queue. 2. The queue holds it. 3. A consumer, also called a worker, takes it and does the job.

![0.7 Message queue Architecture Diagram](images/07-07-message-queue.svg)

---

Use it: for work that can happen later. Avoid it when the user needs the answer now.

Trade-off and tools: the system absorbs busy periods, but results arrive later and a message may arrive twice. Tools: RabbitMQ, Amazon SQS, Apache Kafka.

Check yourself: name one job in a shopping app that can wait.

## 0.8 Latency and throughput

The problem: "the app is slow" is too vague to fix.

Analogy: on a road, latency is how long one car takes. Throughput is how many cars pass each minute.

How it works: 1. Latency is the time for one request, for example 200 milliseconds. 2. Throughput is requests per second. 3. p99 latency is the time within which 99 of every 100 requests finish.

![0.8 Latency and throughput Architecture Diagram](images/08-08-latency-and-throughput.svg)

---

Use it: to set goals and compare designs. Do not rely on the average alone, because it hides slow users.

Trade-off and tools: batching raises throughput but can add latency. Tools: Prometheus, Grafana, k6.

Check yourself: which one is "500 requests per second"?

## 0.9 Scaling up and scaling out

The problem: one server can no longer handle the traffic.

Analogy: buy a bigger truck, or buy more trucks.

How it works: 1. Scaling up (vertical) gives one machine more CPU and memory. 2. Scaling out (horizontal) adds more machines. 3. A load balancer shares requests among them.

![0.9 Scaling up and scaling out Architecture Diagram](images/09-09-scaling-up-and-scaling-out.svg)

---

Use it: scale up first for simplicity. Scale out when one machine is not enough or must not be your only one.

Trade-off and tools: scaling up has a ceiling. Scaling out is more complex, and servers should not keep user data only in their own memory. Tools: Nginx, HAProxy, Kubernetes.

Check yourself: which kind has a hard limit?

## 0.10 Availability

The problem: machines fail.

Analogy: a car with a spare tyre.

How it works: 1. Availability is the share of time the system works. 2. 99 percent allows about 3.7 days of downtime a year, and 99.9 percent about 8.8 hours. 3. You improve it with redundancy, which means a spare that can take over.

![0.10 Availability Architecture Diagram](images/10-010-availability.svg)

---

Use it: according to what downtime costs you. A hobby blog does not need what a hospital system needs.

Trade-off and tools: each extra nine costs much more. Tools: health checks, multiple availability zones.

Check yourself: what is a single point of failure?

## 0.11 Consistency and the CAP theorem

The problem: when data is copied to several machines, the copies can disagree.

Analogy: two shop branches share one stock list by phone. If the line is cut, they either stop selling or risk selling the same item twice.

How it works: 1. Strong consistency means every read sees the latest write. 2. Eventual consistency means copies catch up later. 3. A network partition is a broken link between machines. 4. CAP says that during a partition you must choose between consistency (C) and availability (A).

![0.11 Consistency and the CAP theorem Architecture Diagram](images/11-011-consistency-and-the-cap-theorem.svg)

---

Use it: choose consistency for money and seat booking, and availability for likes and view counts.

Trade-off and tools: correctness against being always reachable. Tools differ by setting: PostgreSQL, Cassandra, DynamoDB.

Check yourself: should a like counter be strongly consistent?

## Put it together

You open a food app. DNS finds the server. Your phone (client) calls an API over HTTPS. A load balancer picks a server. The server checks the cache, then the database. It puts "send receipt email" in a queue and answers you. If you can retell this story, you are ready for Level 1.

![Put it together Architecture Diagram](images/12-put-it-together.svg)

---

## Answers

0.1 It may fail with more users or when a part breaks. 0.2 The client. 0.3 An IP address. 0.4 It shows what you can ask for and hides how it is done. 0.5 They vanish when the program stops. 0.6 The data was not in the cache. 0.7 Sending the receipt email. 0.8 Throughput. 0.9 Scaling up. 0.10 One part whose failure stops everything. 0.11 No, a slightly old count is acceptable.

## Sources

Written in the agent's own words from general knowledge. No skill text was copied. Good further reading: Martin Kleppmann, Designing Data-Intensive Applications (chapter 1 on reliability and scalability, chapter 9 on consistency), and the HTTP specification, RFC 9110.

| Topics | Further reading |
|---|---|
| 0.1, 0.8, 0.9, 0.10 | Kleppmann, chapter 1 |
| 0.3 | RFC 9110 |
| 0.11 | Kleppmann, chapter 9 |
