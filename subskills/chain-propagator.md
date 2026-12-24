---
name: chain-propagator
parent: bidirectional-link-engine
version: 2.1.1
---

# Chain Propagator

Handles the update cascade when skills form chains longer than a single pair.

This sub-skill exists because v1.0 didn't, and the plot-paradigms-engine build proved it needed to. When you integrate a new skill into a 20+ skill ecosystem, the first round of contract-writing finds the direct connections. The second round finds the chains. The third round finds the chains you missed because you stopped at depth 2.

## The problem

If A links to B and B links to C, writing contracts for A > B and B > C is necessary but not sufficient. The chain A > B > C might mean:

1. C receives data that originated in A, transformed by B
2. A change in A's output format cascades through B to break C
3. C's diagnostic output is relevant to A but only routed to B

All three patterns exist in real skill ecosystems. All three need handling.

## Chain propagation rules

### Rule 1: Identify the chain first, write contracts second

Don't write A > B contracts and B > C contracts independently, then discover the chain later. Map the chain before writing anything. The chain may change what the individual contracts say.

### Rule 2: Every node in the chain gets updated

For A > B > C > D > E:
- A knows it feeds B, and that its output reaches C, D, E through the chain
- B knows it receives from A and feeds C, and that it's in a chain
- C knows it receives from B (originally from A) and feeds D
- D knows it receives from C and feeds E
- E knows it receives from D (originally from A through B, C, D)

This doesn't mean every node gets a direct contract with every other node. It means every node's contracts acknowledge the chain context.

### Rule 3: Direct contracts for direct influence

If A's output format directly constrains how E processes data (even though B, C, D are in between), A and E get direct contracts: A gets `### > E`, E gets `### < A`. The intermediate nodes are the transport, but the relationship is between A and E.

### Rule 4: Annotation for indirect influence

If B transforms A's output so thoroughly that C, D, E never see A's format, A doesn't need direct contracts with C, D, E. Instead, B's outbound contract notes: "Data originated from A, transformed here." This gives downstream nodes awareness without false precision.

### Rule 5: Reverse chains are real

If E sends diagnostic data back through D to C to B to A, that's a reverse chain. It needs its own propagation pass. Don't assume reverse chains mirror forward chains. The data, the actions, and the feedback conditions are all different.

## Propagation procedure

### Step 1: Map all chains of depth 3+

Using `cross-link-mapper`'s chain list as input.

### Step 2: For each chain, classify each link

Is it pass-through (data format preserved), transformative (data format changed), or generative (new data created from input)?

### Step 3: Determine contract depth

- **Pass-through chain** (A's format reaches E unchanged): Direct contracts between A and E. All intermediate nodes annotated.
- **Transformative chain** (each node changes the format): No direct contracts beyond adjacent pairs. Each node's contract notes the chain context.
- **Mixed chain** (some pass-through, some transformative): Direct contracts where the format is preserved. Annotations where it's transformed. This is the most common pattern.

### Step 4: Write the contracts

Using `contract-writer` format. Write all nodes in one pass, not one at a time. If you write A > B today and plan to do B > C tomorrow, you've created a window where the chain is half-encoded and the audit will flag it.

### Step 5: Verify chain integrity

After writing, trace the chain forward and backward:
- Forward: Starting from A, can you follow the contracts through every node to the end?
- Backward: Starting from E, can you trace back through every node to A?
- Reverse: If a reverse chain exists, does it trace cleanly in both directions?

If any trace breaks, you've missed a node. Fix it before the audit.

## Worked example

From the plot-paradigms-engine build:

**Chain:** `novel-writing-plan/04-story-arc-map` > `plot-paradigms-engine/paradigm-selector` > `plot-paradigms-engine/paradigm-overlay` > `plot-paradigms-engine/scene-beat-mapper` > `novel-writing-plan/06-plot-scaffold` (feeds back)

**Classification:**
- 04 > paradigm-selector: Pass-through (arc type, complexity level)
- paradigm-selector > paradigm-overlay: Pass-through (selected paradigms)
- paradigm-overlay > scene-beat-mapper: Transformative (hybrid beat sheet becomes scene briefs)
- scene-beat-mapper > 06: Generative (scene map is new data derived from the chain)

**Contracts written:**
- 04 got `### > paradigm-selector` (direct, format preserved)
- paradigm-selector got `### < 04` (direct) and `### > paradigm-overlay` (direct)
- paradigm-overlay got `### < paradigm-selector` (direct, notes chain from 04)
- scene-beat-mapper got `### < paradigm-overlay` (direct, transformative boundary)
- 06 got `### < scene-beat-mapper` (direct, notes full chain provenance)
- Reverse: 06 sends structural skeleton back to scene-beat-mapper. Separate contract pair.

**What didn't get direct contracts:**
- 04 and scene-beat-mapper: No direct contract. The data was transformed by paradigm-overlay. 04's format is gone by that point.
- 04 and 06: Already had a direct relationship outside this chain. That existing contract was left as-is; the chain added context, not a new relationship.

## Edge cases

### Circular chains
A > B > C > A. These exist. `novel-writing-plan/06-plot-scaffold` feeds `plot-paradigms-engine`, which feeds back into `06`. The chain is a loop. Handle it by documenting the loop explicitly and ensuring the feedback loop conditions prevent infinite cycling.

### Branching chains
A > B > C and A > B > D. B fans out. Each branch is a separate chain for propagation purposes. Don't conflate C and D's contracts just because they share A and B.

### Converging chains
A > C and B > C. C receives from two sources. Each inbound connection gets its own contract. If A and B's data interact within C, note that in C's Action here field.

## Skill relationships

### < bidirectional-link-engine

**Receives:** every chain of three or more nodes found by cross-link-mapper, with direct or transformative boundaries marked
**Action here:** write contracts or annotations for each node and decide direct versus transformative per hop
**Feedback loop:** none
