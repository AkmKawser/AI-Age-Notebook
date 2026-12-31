# Animated Diagram Style Guide

This repository uses standalone, animated SVG diagrams. The reference diagram is [`Archived/animated_images/ui-api-backend-flow.svg`](../Archived/animated_images/ui-api-backend-flow.svg).

![UI to API to Backend flow](../Archived/animated_images/ui-api-backend-flow.svg)

---

### Why SVG

GitHub and GitBook markdown do not run HTML `<script>` tags, JavaScript, or external files, but they do display SVG images. CSS animations inside an SVG play seamlessly when the file is embedded as an image:

```markdown
![Description](relative/path/to/diagram.svg)
```

> **Warning**: The diagram will **not** animate if the SVG code is pasted directly inline into the markdown. Always embed it using image syntax or an `<img>` tag.

---

### Style Rules

#### 1. Format & Dimensions

| Rule | Specification |
| :--- | :--- |
| **File Type** | Standalone SVG with an embedded `<style>` block |
| **Prohibited** | HTML elements, JavaScript, external files, CSS variables |
| **Dimensions** | `width="680"`, `viewBox="0 0 680 H"`, 20px padding below the last element |
| **Accessibility** | `<title>` and `<desc>` as the first children, `role="img"` on the root `<svg>` element |

#### 2. Typography

| Rule | Specification |
| :--- | :--- |
| **Font Stack** | `-apple-system, "Segoe UI", Helvetica, Arial, sans-serif` |
| **Font Sizes** | `14px` (titles, font-weight 500) and `12px` (subtitles, labels) only |
| **Text Styling** | Sentence case; subtitles must be 5 words or fewer |
| **Alignment** | `text-anchor="middle"` and `dominant-baseline="central"` inside all boxes |

#### 3. Boxes, Color & Arrows

| Rule | Specification |
| :--- | :--- |
| **Primary Boxes** | Rounded rectangles: `rx="8"`, `120px` wide, `20px` gap between boxes, `0.5px` stroke |
| **Analogy Boxes** | Same rounded shape, dashed stroke (`stroke-dasharray="4 3"`), `36px` tall |
| **Color Palettes** | 2 or 3 cohesive color families (Gray, Teal, Purple). Light fill, darker border, darkest text of the same family |
| **Theme Adaptability** | `@media (prefers-color-scheme: dark)` block with dark fills, light borders, and light text for seamless Dark Mode support |
| **Arrows** | `1.5px` stroke with a small open arrowhead, `16px` long between boxes |
| **Traffic Lanes** | Dashed `1px` lines above (Request flow) and below (Response flow) the boxes |

#### 4. Animation Mechanics

| Rule | Specification |
| :--- | :--- |
| **Technique** | CSS `@keyframes`, animating strictly `opacity` and `transform` |
| **Loop Cycle** | Exactly one `12s` loop, `linear`, `infinite` |
| **Request Packet** | Amber circle moving along the top lane, pausing at each box |
| **Response Packet** | Green circle returning along the bottom lane |
| **Active Highlight** | `2.5px` amber outline that fades in on the currently active box |
| **Step Captions** | One dynamic caption line under the diagram that transitions at each step |
| **Accessibility** | Animations wrapped in `@media (prefers-reduced-motion: no-preference)`, static caption otherwise |

---

### Layout Math & Positioning Invariants

For `N` boxes, with box `i` starting at index 0:

- **Box X position**: `100 + 140 * i` (Width: 120, Gap: 20)
- **Box Center X**: `160 + 140 * i`
- **Packet `translateX` stops**: `0`, `140`, `280`, and so on, up to `140 * (N - 1)`
- **Keyframe Synchronization**: Update the keyframe percentages so the packet arrival and box highlight outline agree on timing.
- **Topology Changes**: Whenever a box is added, update the lane endpoints, highlight rectangles, and captions accordingly.

---

### Sequence Diagram Animation Rules

When creating or animating a **Sequence Diagram**, follow these rules:

1. **Participants**:
   - Boxes across the top: `120px` wide, `20px` gaps, centers at `x = 160 + 140 * i` (with `i` starting at 0: `160`, `300`, `440`, `580`).
   - Each participant has a **dashed vertical lifeline** running down (`stroke-dasharray="4 4"`, `1px` stroke).
2. **Messages**:
   - Horizontal arrows between lifelines, spaced **40px apart vertically**, in chronological order from top to bottom (`y = 120, 160, 200, 240, 280, 320`).
   - Requests use **solid 1.5px arrows** (`marker-end="url(#arr-r-req)"`).
   - Responses use **dashed 1.5px arrows pointing back** (`stroke-dasharray="4 3"`, `marker-end="url(#arr-l-res)"`).
3. **Labels**:
   - `12px` text centered directly above each arrow line (`y - 10px`).
4. **Animation Mechanics**:
   - **One continuous amber dot** follows the full message path across the diagram.
   - Each arrow and its label fades in (`opacity: 1`) when the amber dot reaches it.
   - The dot drops vertically down lifelines to transition between messages.
5. **Captions**:
   - The caption at the bottom (`y = 380`) changes dynamically at each message step.
   - Keep the dot's keyframe `translate(x, y)` positions, the message fade-in times, and the caption times strictly consistent with each other.

Reference diagram: [`Archived/animated_images/checkout-sequence-diagram.svg`](../Archived/animated_images/checkout-sequence-diagram.svg)

![Animated Checkout Sequence Diagram](../Archived/animated_images/checkout-sequence-diagram.svg)

---

### Master Taxonomy: Supported Diagram Archetypes in Canonical Claude Animated Style

From now on, every visual diagram in this repository must be authored as a Canonical Claude animated SVG belonging to one of the following four archetypes:

| Archetype | Best Suited For | Visual Structure | Animation Pattern | Reference File |
| :--- | :--- | :--- | :--- | :--- |
| **1. Horizontal Pipeline & Flow** | Request-response cycles, compiler stages, data ingestion pipelines, protocol stacks | 4 boxes horizontally (`120px` wide, `20px` gaps), top request lane, bottom response lane, analogy badges below | Request dot moves along top lane stopping at each box; returning response dot along bottom lane; active box amber outline | [`ui-api-backend-flow.svg`](../Archived/animated_images/ui-api-backend-flow.svg) |
| **2. Interactive Sequence Diagram** | Multi-service orchestration, API protocols (OAuth, WebSockets, gRPC), database transactions, checkout sagas | Participant boxes across top, dashed vertical lifelines, horizontal messages spaced `40px` vertically | Single continuous amber dot traversing the message graph; arrows fade in upon arrival; dynamic step caption at bottom | [`checkout-sequence-diagram.svg`](../Archived/animated_images/checkout-sequence-diagram.svg) |
| **3. Hub-and-Spoke / Topology** | API Gateways, Service Meshes, Event Brokers (Kafka/RabbitMQ) with publishers and consumers | Central orchestrator or broker with directed links to peripheral service nodes | Packet dispatches from client to hub, fans out to workers/topics, aggregates, and returns | `animated_images/topology-flow.svg` |
| **4. State Machine & Lifecycle** | Connection states (TCP 3-way handshake, TLS handshake, WebSocket states, order states) | State nodes as rounded rectangles with transition arcs | Packet transitions from initial state to intermediate and terminal states, highlighting current active state | `animated_images/state-lifecycle.svg` |

---

### Generation Prompt Template for Sequence Diagrams

```text
Use the attached checkout-sequence-diagram.svg as the style reference. Create a new standalone SVG sequence diagram for this workflow: [describe your sequence steps]. Follow these rules exactly:

Format:
- Pure SVG with embedded <style>. No HTML, JavaScript, external files, or CSS variables.
- width 680, viewBox "0 0 680 H", with 20px padding below the last element.
- Add <title> and <desc>, and role="img" on the root element.

Participants:
- Boxes across the top: 120px wide, 20px gaps, centers at x = 160 + 140 * i.
- Rounded rects (rx 8), 0.5px stroke, font-size 14px weight 500 for title, 12px for subtitle.
- Vertical dashed lifelines (stroke-dasharray="4 4", stroke-width="1") running down from each box center.

Messages:
- Horizontal arrows between lifelines spaced exactly 40px apart vertically in chronological order.
- Requests: solid 1.5px stroke with open arrowhead.
- Responses: dashed 1.5px stroke (stroke-dasharray="4 3") with open arrowhead pointing back.
- Centered 12px labels 10px above each arrow line.

Animation:
- Exactly one 12s linear infinite loop using CSS @keyframes only.
- ONE single amber dot (r=5.5) follows the full message path continuously, moving horizontally along arrows and vertically down lifelines.
- Each arrow and label fades in (opacity: 1) when the dot reaches it.
- Synchronized dynamic caption line at the bottom changing at each step.
- Wrapped in @media (prefers-reduced-motion: no-preference) with static caption fallback.
- @media (prefers-color-scheme: dark) block with dark fills and light text.
```

---

### Generation Prompt Template for AI Tools

Attach `Archived/animated_images/ui-api-backend-flow.svg` as the style reference and apply this prompt:

```text
Use the attached ui-api-backend-flow.svg as the style reference. Create a new standalone SVG for this flow: [describe your steps]. Follow these rules exactly:

Format:
- Pure SVG with embedded <style>. No HTML, JavaScript, external files or CSS variables. Must render in GitHub / GitBook README via ![Alt](file.svg).
- width 680, viewBox "0 0 680 H", with 20px padding below the last element.
- Add <title> and <desc>, and role="img" on the root element.

Typography:
- Font stack: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif.
- Only two sizes: 14px (weight 500 for titles) and 12px for subtitles and labels. Sentence case. Subtitles max 5 words.

Boxes and color:
- Rounded rects (rx 8), 0.5px strokes, 120px wide, 20px gaps, text centered with dominant-baseline="central".
- Use 2 or 3 color families that match the reference (gray, teal, purple). Light fill, darker border, darkest text of the same color. Add a prefers-color-scheme: dark block with dark fills and light text.
- Dashed rounded boxes for analogy items. Thin 1.5px arrows between boxes.

Animation:
- CSS keyframes only, animating opacity and transform. One 12s loop.
- A small circle (request) moves along a dashed lane above the boxes, stopping at each box. A second circle (response) returns along a lane below.
- The active box gets a 2.5px amber outline that fades in and out. A caption under the diagram changes at each step.
- Wrap animations in @media (prefers-reduced-motion: no-preference) and show a static caption otherwise.
- Keep all box positions, packet movement distances and keyframe percentages consistent with each other.

Output:
- Save as animated_images/<name>.svg. Do not change the style, only the text, the number of boxes and the step captions.
```

---

### Verification Checklist

- [ ] Opens in a web browser and the CSS animation loops smoothly.
- [ ] No text is cut off or overlapping inside the boxes.
- [ ] The packet stops exactly at the center of each box.
- [ ] The highlight outline matches the packet position at every step.
- [ ] Looks sharp and fully legible in both Light and Dark themes.
- [ ] Contains no `<script>`, no `<foreignObject>`, and no external links.
- [ ] Displays correctly when embedded via Markdown image syntax on GitHub and GitBook.

---

## `draw.io` (`app.diagrams.net`) / IEEE CS Systems Schematic Standard (Rule 171)

All technical and systems architecture diagrams MUST use our **draw.io / IEEE-style CS schematic** style — **never** rounded pastel postcard/infographic card grids.

- **Gold-Standard Reference Script:** [`engine/scripts/architecture_diagrams/agentic_20_architecture.py`](../engine/scripts/architecture_diagrams/agentic_20_architecture.py)
- **Gold-Standard Rendered Sample:** [`architecture/architecture image/agentic_20_architecture.png`](architecture%20image/agentic_20_architecture.png) (`3840×2280 px`)
- **Key Elements:** White drafting grid · dark top spec strip (`FIG X.Y | TITLE | REV`) · lower-right legend/title block · sharp `2px` rectilinear nodes with thin left status stripe · UML diamonds, fork/join bars & cylinder datastores · dashed trust/zone boundaries · orthogonal Manhattan-routed sync/async/fail arrows.

