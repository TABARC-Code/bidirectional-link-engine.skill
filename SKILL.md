---
name: bidirectional-link-engine
version: 2.1.1
description: Builds, audits, and maintains structured bidirectional contracts between skills. If A links to B, B gets updated too. If A chains through B to C to D, all nodes get contracts. Reverse directions encoded where they exist.
author: TABARC-Code
tags: [meta-skill, skill-architecture, linking, audit, contracts]
---

# Bidirectional Link Engine v2.1.1

The skill that makes other skills talk to each other properly.

v1.0 had the theory: eight relationship types, a seven-step procedure, an audit gate that checked by inspection. It worked on paper. Then the plot-paradigms-engine build happened, touching 30+ files across 14 skills, and exposed every gap v1.0 left open. The contract format was undefined. Chain propagation wasn't addressed. The audit was manual. Block-presence checking (does the name appear?) passed files that link-matching (does the contract exist on both ends with correct fields?) failed.

v2.0 is what actually works. It captures the methodology that emerged from doing the work, not theorising about it.

## What this skill does

1. Analyses a skill and its ecosystem to find where links should exist
2. Defines the contract format for every link (not casual mentions, structured contracts)
3. Writes both ends of every link, including chain propagation
4. Encodes reverse directions where data flows back
5. Audits the result with grep-based link-matching, not inspection
6. Maintains a deletion/unwiring procedure (v1.0's known debt, now paid)

## Routing table

| Task | Primary sub-skill | Secondary |
|---|---|---|
| New skill integration | cross-link-mapper | contract-writer, chain-propagator |
| Audit existing links | audit-engine | cross-link-mapper |
| Fix broken links | contract-writer | chain-propagator, audit-engine |
| Remove a skill | unwiring-procedure | audit-engine |
| Classify a relationship | link-taxonomy | contract-writer |
| Build from scratch | All, in sequential order | |

## Sequential thinking procedure

Execute every invocation, no skipping.

1. **Scope the work.** Read the target skill's SKILL.md. Read every file it names as a dependency, consumer, or peer. If it references skills you haven't read, read them. You cannot write contracts for skills you haven't opened.
2. **Map relationships.** For every named connection, classify it using `link-taxonomy`. Record direction, weight, and data exchanged. Don't invent connections that aren't evidenced in the files.
3. **Identify missing contracts.** For every relationship found in step 2, check whether both ends have a structured contract block. A casual mention ("see also X") is not a contract. A `### <` or `### >` block with Receives/Sends/Action/Feedback fields is.
4. **Check chains.** If A > B > C exists, does C know about A? Does A know about C? If A > B > C > D > E, all five nodes need contracts. Map the full chain before writing anything.
5. **Check reverse flows.** Does data flow back? If B sends diagnostic results to A, that's a reverse direction. It gets its own contract block, not a note in the forward block.
6. **Write contracts.** Use `contract-writer` for the format. Write both ends of every link. Write chain propagation nodes. Write reverse directions. Full text, no placeholders.
7. **Audit.** Run `audit-engine`: `python3 scripts/link_audit.py SKILLS_DIR` does the link-matching deterministically; the grep recipes in the sub-skill are the fallback when Python is not to hand. Forward references must have backlinks. Backlinks must have forward references. Contract fields must be populated. If any check fails, return to step 6.

## Sub-skills

| Sub-skill | Purpose |
|---|---|
| `link-taxonomy` | Classifies relationships by type and weight |
| `contract-writer` | Defines and writes the contract format |
| `cross-link-mapper` | Maps the full connection graph for a skill or ecosystem |
| `chain-propagator` | Handles A > B > C > D chain updates |
| `audit-engine` | Grep-based verification, not inspection |
| `unwiring-procedure` | Safe removal of a skill from the network |

## Skill relationships

Inbound first, then outbound, each alphabetical. The four external skills are mirrored in
`references/ecosystem-mirrors.md`, ready to paste into their files.

### < kaizen

**Receives:** an improvement trigger naming the skill pass under review and the link files it touched
**Action here:** re-run steps 3 to 7 of the sequential procedure on only those files, then report the audit result
**Feedback loop:** none

### < procrustean-auditor

**Receives:** framework-fit warnings listing links that look forced, each with the claim it fails
**Action here:** re-check each flagged link for evidence in the linked files; keep a link only if data demonstrably moves
**Feedback loop:** if a flagged link has no named data on either end, return it to procrustean-auditor as an unsupported link

### < skill-builder

**Receives:** the structure of a new skill, its file list and the skills it names as peers
**Action here:** run the full sequential procedure for the new skill and write both ends of every contract
**Feedback loop:** if a named peer cannot be opened, return the missing skill name to skill-builder before any contract is written

### < skill-validation-and-repair

**Receives:** a skill path where link integrity is in question and the validator's failing checks
**Action here:** run `scripts/link_audit.py` on that skill and its named peers, then repair with contract-writer
**Feedback loop:** none

### > bidirectional-link-engine/audit-engine

**Sends:** the set of skills and files changed in this pass
**Action for target:** run link-matching over them and return the severity-ranked failure list
**Feedback loop:** if failures remain after three audit-rewrite cycles, stop and hand the unresolved list to the human

### > bidirectional-link-engine/chain-propagator

**Sends:** every chain of three or more nodes found by cross-link-mapper, with direct or transformative boundaries marked
**Action for target:** write contracts or annotations for each node and decide direct versus transformative per hop
**Feedback loop:** none

### > bidirectional-link-engine/contract-writer

**Sends:** classified relationships with direction, weight and the named data that moves
**Action for target:** write the inbound and outbound blocks on both ends in the same pass
**Feedback loop:** if a relationship has no nameable data, return it to cross-link-mapper as not a relationship

### > bidirectional-link-engine/cross-link-mapper

**Sends:** the target skill, its ecosystem scope and the files read in the scoping step
**Action for target:** build the connection table, chain list, reverse-direction list and broken-link list
**Feedback loop:** if audit-engine surfaces a connection the table lacks, add it and re-run the mapping for that skill

### > bidirectional-link-engine/link-taxonomy

**Sends:** each connection the mapper found, with the data exchanged
**Action for target:** classify it as one of the eight types and return the weight
**Feedback loop:** if three or more user-defined entries share a pattern, propose a ninth type to the human

### > bidirectional-link-engine/unwiring-procedure

**Sends:** the name of the skill being removed, merged or replaced, and the replacement if any
**Action for target:** map the blast radius, choose a disposition per file and update in dependency order
**Feedback loop:** none

### > kaizen

**Sends:** link-health metrics: contracts checked, passed, failed, orphan skills and findings by severity
**Action for target:** log the metrics against the pass and open an improvement item for any critical finding
**Feedback loop:** none

### > procrustean-auditor

**Sends:** structural evidence for each link: the named data on both ends and the field text that shows it
**Action for target:** separate links backed by moving data from links asserted by analogy
**Feedback loop:** none

### > skill-builder

**Sends:** linking requirements for a new skill: peers needing contracts, fields still blank, chains to propagate
**Action for target:** add the requirements to the build checklist and hold the skill's release until the audit passes
**Feedback loop:** if the audit fails after three cycles, return the unresolved list to the builder

## Feedback loops

1. **Audit-rewrite loop:** audit-engine fails > return to contract-writer > rewrite failed contracts > re-audit. Max 3 cycles before escalating to human.
2. **Chain discovery loop:** cross-link-mapper finds chain > chain-propagator writes nodes > audit-engine verifies > if new connections surface during audit, return to cross-link-mapper.
3. **Taxonomy refinement loop:** If a relationship doesn't fit any of the eight types cleanly, record it in the user-defined category and flag for review. If three or more user-defined entries share a pattern, propose a new type.

## Operating rules

- UK English throughout
- No emoji
- A one-way influence still gets a reciprocal contract. The target needs to know who depends on it.
- Never claim a link exists without showing both ends in full
- Never write "see also X" as a substitute for a structured contract
- Diagnose before prescribing. Read the files before writing contracts.
- A wrong contract is three times worse than no contract. If uncertain, leave it blank and say so.
