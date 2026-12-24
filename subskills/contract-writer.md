---
name: contract-writer
parent: bidirectional-link-engine
version: 2.1.1
---

# Contract Writer

Defines and writes the structured contract format for every skill-to-skill link.

This is the core contribution of v2.0. The v1.0 had a seven-part output format for the overall brief but never defined what an individual link looks like inside a skill file. That meant every implementation invented its own format, and auditing was guesswork.

The format below emerged from the plot-paradigms-engine integration, where 30+ files across 14 skills needed consistent, auditable, grep-matchable link contracts.

## The contract format

Every link is encoded as a Markdown heading block inside the skill file, using directional markers:

### Outbound (this skill sends data to another)

```markdown
### > target-skill-name/optional-subskill

**Sends:** [specific data this skill produces for the target]
**Action for target:** [what the target should do with this data]
**Feedback loop:** [condition that triggers a return cycle, or "none"]
```

### Inbound (this skill receives data from another)

```markdown
### < source-skill-name/optional-subskill

**Receives:** [specific data this skill gets from the source]
**Action here:** [what this skill does with the received data]
**Feedback loop:** [condition that triggers a return cycle, or "none"]
```

## Field definitions

### Sends / Receives

The specific, nameable data that moves. Not "character information" but "wound/lie/flaw chain, ensemble friction map, arc outcome projection." If you can't name it concretely, you haven't defined the relationship.

Bad: "Receives character data"
Good: "Receives wound > lie > flaw > persona chain and ensemble friction pairings"

Bad: "Sends structural analysis"
Good: "Sends beat-by-beat severity ratings (Critical/High/Medium/Low/Cosmetic) with specific repair routing"

### Action here / Action for target

What the receiving skill actually does with the data. This is the operational instruction. It tells the LLM what to do when the data arrives.

Bad: "Use this to inform the analysis"
Good: "Cross-reference received beat positions against the character arc stage map. Flag any beat that serves the wrong arc stage as a Medium misalignment."

### Feedback loop

The specific condition under which data flows back. Not "feedback as needed" but a named trigger.

Bad: "Return feedback if issues found"
Good: "If arc-alignment score drops below 70%, return the three lowest-scoring beats with repair suggestions to `novel-writing-plan/05-character-arc-design`"

"None" is a valid value. Not every link has a feedback loop. Saying "none" is better than inventing one.

## Placement rules

1. Contract blocks go in a `## Skill relationships` or `## External skill connections` section of the file. If no such section exists, create one.
2. Group by direction: all `### <` (inbound) blocks first, then all `### >` (outbound) blocks.
3. Within each group, order alphabetically by skill name.
4. If a skill has both inbound and outbound with the same target (bidirectional), write both blocks. Don't merge them into one "bidirectional" block. Each direction gets its own contract because each direction has different data, different actions, and potentially different feedback conditions.

## What a contract is NOT

- A "see also" reference. That's a pointer, not a contract.
- A bullet point in a list of related skills. That's an inventory, not a specification.
- A section that says "integrates with X" without specifying what data moves. That's marketing copy.
- A forward reference with no corresponding backlink. That's a broken promise.

## Writing procedure

1. Identify the relationship type (from `link-taxonomy`).
2. Identify the direction(s) of data flow.
3. For each direction, identify the specific data that moves.
4. For each direction, write the action instruction.
5. For each direction, determine whether a feedback loop exists and what triggers it.
6. Write the outbound block in the source skill file.
7. Write the inbound block in the target skill file.
8. Steps 6 and 7 are not optional. They are not "do one now and the other later." Both ends are written in the same pass. If you write one end and not the other, you have created a broken link.

## The reciprocity principle

Every link, even a one-way influence, gets contracts on both sides.

If A sends data to B but B never sends data back:
- A gets: `### > B` with Sends, Action for target, Feedback loop: none
- B gets: `### < A` with Receives, Action here, Feedback loop: none

Why? Because B needs to know who depends on it. If B changes its output format, it needs to know that A will break. The inbound contract is B's awareness that it has a consumer.

If this feels like overhead, consider what happens without it: B gets refactored, A silently breaks, nobody knows why until the output is wrong, and the debugging session costs more than the five minutes the contract would have taken.

## Skill relationships

### < bidirectional-link-engine

**Receives:** classified relationships with direction, weight and the named data that moves
**Action here:** write the inbound and outbound blocks on both ends in the same pass
**Feedback loop:** if a relationship has no nameable data, return it to cross-link-mapper as not a relationship
