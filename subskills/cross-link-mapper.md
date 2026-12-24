---
name: cross-link-mapper
parent: bidirectional-link-engine
version: 2.1.1
---

# Cross-Link Mapper

Maps the full connection graph for a skill or an ecosystem of skills.

This is the reconnaissance phase. You can't write contracts for relationships you haven't found, and you can't find relationships by reading one file. The plot-paradigms-engine build touched 14 external skills because the connections weren't visible until someone read every file in the ecosystem and asked "who else uses this data?"

## Mapping procedure

### For a single skill integration

1. Read the target skill's SKILL.md end to end. Note every skill name mentioned.
2. Read every sub-skill and reference file. Note additional skill names.
3. For each named skill, read that skill's SKILL.md. Note whether it references the target back.
4. For each named skill, read its sub-skills for implicit connections (data that the target produces and the named skill consumes, even if nobody wrote the link yet).
5. Check the router and any orchestrator skills. These often have routing tables that reveal connections nobody bothered to encode.
6. Output: a connection table.

### For an ecosystem-wide audit

1. List every skill file in the ecosystem. All of them. Miss one and you'll miss its connections.
2. For each skill, extract all outbound references (names of other skills it mentions).
3. Build an adjacency matrix: rows are source skills, columns are target skills, cells are "forward reference exists / backlink exists / both / neither."
4. Identify all asymmetric cells (forward without backlink, or backlink without forward). These are broken links.
5. Identify chains: if A > B and B > C, does A know about C? Does C know about A?
6. Output: the full adjacency matrix plus a list of broken links and untraced chains.

## Connection table format

| Source skill | Target skill | Direction | Type | Weight | Data exchanged | Forward ref? | Backlink? | Contract? |
|---|---|---|---|---|---|---|---|---|
| plot-paradigms-engine/paradigm-selector | novel-writing-plan/04-story-arc-map | < (inbound) | Supporting workflow | 8 | Arc type, complexity level | Yes | Yes | Yes |
| plot-paradigms-engine/genre-voice-lens | dark-craft | Bidirectional | Shared domain | 6 | Genre structural profiles, voice register | Yes | Yes | Partial (forward only) |

The last three columns are the ones that matter for audit:

- **Forward ref?** Does the source file mention the target?
- **Backlink?** Does the target file mention the source?
- **Contract?** Does a structured `### <` / `### >` block exist on both sides with populated fields?

A "yes" to Forward ref and Backlink but "no" to Contract means the skills know about each other but the relationship is undefined. This is the most common failure mode. It looks fine on inspection. It fails under link-matching.

## Chain detection

Chains are where this gets interesting. If A feeds B and B feeds C, there are three relationships to encode:

1. A > B (the original link)
2. B > C (the second link)
3. A ...> C (the chain effect)

The chain effect isn't always a direct link. Sometimes it's just awareness: C should know that its input from B was originally derived from A's output. Sometimes it's a real dependency: if A changes, C's output changes even though B is in between.

### Chain detection algorithm

1. For every A > B relationship, check: does B feed anything else?
2. If B > C exists, check: does A's output materially affect C through B?
3. If yes, record the chain: A > B > C. Decide whether A ...> C needs its own contract or just an annotation in B's contract.
4. Repeat recursively. A > B > C > D > E is not unusual in a 20+ skill ecosystem.

### Decision: direct contract vs annotation

**Direct contract** (A gets `### > C`, C gets `### < A`):
- When A's output format directly constrains C's processing
- When a change in A would require C to change, regardless of B

**Annotation** (note in B's contracts that the data originated from A):
- When B transforms A's output sufficiently that C never sees A's format
- When B would absorb any change in A without passing it through

The plot-paradigms-engine build found both patterns. `novel-writing-plan/04-story-arc-map` > `paradigm-selector` > `paradigm-overlay` was a chain where the arc type went straight through. `character-psychology-engine` > `arc-alignment-audit` > `structural-diagnostics` was a chain where the psychology engine's output was transformed into severity ratings before diagnostics saw it.

## Reverse direction detection

A > B is the forward direction. But does B ever send data back to A?

This isn't the same as a feedback loop within a single relationship. A reverse direction is a separate relationship where the data flows the other way.

**Example:** `novel-writing-plan/06-plot-scaffold` sends the structural skeleton to `plot-paradigms-engine/scene-beat-mapper` (forward). But `scene-beat-mapper` sends pacing diagnostics back to `06-plot-scaffold` when beats are too compressed (reverse). Two contracts, two directions, two sets of fields.

### Reverse detection procedure

1. For every A > B relationship, ask: does B produce anything that A consumes?
2. Check B's output specification. Does any of it name A as a consumer?
3. Check A's input specification. Does any of it name B as a source?
4. If yes to either, encode the reverse as its own contract pair.

## Output

The mapper produces:
1. A connection table (format above)
2. A chain list (all chains of length 3+)
3. A reverse direction list (all bidirectional pairs)
4. A broken link list (asymmetric references, missing contracts)
5. A recommended action list (what needs writing, what needs auditing)

## Skill relationships

### < bidirectional-link-engine

**Receives:** the target skill, its ecosystem scope and the files read in the scoping step
**Action here:** build the connection table, chain list, reverse-direction list and broken-link list
**Feedback loop:** if audit-engine surfaces a connection the table lacks, add it and re-run the mapping for that skill
