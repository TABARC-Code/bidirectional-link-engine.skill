---
name: link-taxonomy
parent: bidirectional-link-engine
version: 2.1.1
---

# Link Taxonomy

Eight relationship types, weighted for conflict resolution. When two skills disagree about how data should flow, the higher-weighted relationship wins.

This taxonomy comes from v1.0 and survived the plot-paradigms-engine stress test intact. The types are correct. What v1.0 got wrong was treating classification as sufficient. Knowing the type doesn't mean you've written the contract.

## The eight types

### 1. Technical dependency (weight: 10)

Skill A cannot function without Skill B's output. Hard dependency. If B breaks, A breaks.

**Example:** `plot-paradigms-engine/scene-beat-mapper` depends on `novel-writing-plan/06-plot-scaffold` for the structural skeleton it maps scenes onto. No scaffold, no scene map.

**Direction pattern:** Usually one-way with a reverse diagnostic channel. A depends on B. B doesn't depend on A, but B should know A consumes its output so changes don't silently break downstream.

### 2. Supporting workflow (weight: 8)

Skill A feeds into Skill B as part of a larger workflow. Not a hard dependency but a designed sequence.

**Example:** `novel-writing-plan/04-story-arc-map` feeds into `plot-paradigms-engine/paradigm-selector`. The arc map informs which paradigm fits. You could pick a paradigm without it, but the selection would be worse.

**Direction pattern:** Usually one-way forward with an optional feedback return. A sends data to B. B might send diagnostic results back to A if the data was insufficient.

### 3. Quality control (weight: 8)

Skill A audits, validates, or constrains Skill B's output.

**Example:** `plot-paradigms-engine/arc-alignment-audit` validates that structural beats serve the character arc. It doesn't generate content; it checks content.

**Direction pattern:** One-way audit with a repair channel back. A audits B. If faults are found, the repair instruction flows back to B (or to B's upstream).

### 4. Shared domain (weight: 6)

Skills A and B operate on the same material from different angles.

**Example:** `character-psychology-engine` and `novel-writing-plan/02-character-forge` both handle character construction. The psychology engine goes deeper on wound/lie/flaw chains. The character forge covers three dimensions of character. They share the domain but don't duplicate each other.

**Direction pattern:** Bidirectional. Both skills enrich each other. The contract needs to specify exactly what each side provides that the other doesn't.

### 5. Output style (weight: 6)

Skill A controls how Skill B's content is expressed.

**Example:** `prose-style-voice-engine` controls the voice register that `scene-writing-engine` writes in. The scene engine generates content; the voice engine shapes how it sounds.

**Direction pattern:** Usually one-way (style constrains content) with a feedback channel. If the content resists the style (e.g., action scenes fighting ornate prose), the content skill reports back.

### 6. Similar function (weight: 4)

Skills A and B do roughly the same thing for different contexts. Disambiguation, not integration.

**Example:** `fiction-structure-engine` (scene-sequel architecture) and `plot-paradigms-engine/structural-diagnostics` (paradigm-based structural analysis). Both diagnose structure. The first works at scene level, the second at act level.

**Direction pattern:** Routing rather than data flow. The connection is "use A for X, use B for Y" rather than "A sends data to B."

### 7. Creative influence (weight: 3)

Skill A provides stylistic, tonal, or thematic input that colours Skill B's output without controlling it.

**Example:** `source-annotations-reference` provides tonal samples from uploaded texts. These might influence `dark-craft` or `suspense-horror-engine` without being a dependency.

**Direction pattern:** One-way, advisory. A offers material. B may or may not use it. The contract should still exist so B knows the resource is available.

### 8. User-defined (weight: variable)

Anything that doesn't fit the above. The user assigns the weight.

**Direction pattern:** Whatever the user specifies. The contract format is the same regardless.

## Classification procedure

1. Read both skills fully. Not the SKILL.md alone. The subskills, references, all of it.
2. Identify what data moves between them. If no data moves, there might not be a real relationship. "They're both about writing" isn't a relationship. "A produces character sheets that B consumes for arc design" is.
3. Match to the type that describes the actual data flow, not the one that sounds most important.
4. If genuinely ambiguous between two types, pick the higher-weighted one. It's safer to over-specify than under-specify.
5. Record: type, weight, direction, specific data exchanged, and which files on each side hold the connection.

## What doesn't count as a relationship

- Shared topic without data exchange
- Both being fiction skills
- One mentioning the other's domain in passing
- The user wanting them linked for tidiness
- Theoretical future integration that hasn't been designed

If you can't state what specific data moves from A to B, there is no relationship to encode. Say so. A blank is better than a fabricated link.

## Skill relationships

### < bidirectional-link-engine

**Receives:** each connection the mapper found, with the data exchanged
**Action here:** classify it as one of the eight types and return the weight
**Feedback loop:** if three or more user-defined entries share a pattern, propose a ninth type to the human
