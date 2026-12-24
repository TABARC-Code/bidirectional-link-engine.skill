---
name: worked-example
parent: bidirectional-link-engine
version: 2.0.0
---

# Worked Example: plot-paradigms-engine Integration

This reference documents what actually happened when a new skill (plot-paradigms-engine) was integrated into a 20+ skill fiction-writing ecosystem. Every decision, every mistake, every fix. This isn't a theoretical example. It's a post-mortem.

## The scope

**New skill:** plot-paradigms-engine (7 files: SKILL.md, 5 sub-skills, 1 compendium reference, 1 crosswalk reference, 1 genre profiles reference)

**Ecosystem:** novel-writing-plan (17 sub-skills + master + cross-reference map), dark-craft v4, character-psychology-engine, fiction-structure-engine, suspense-horror-engine, pacing-time-engine, thematic-engine, dialogue-subtext-engine, prose-style-voice-engine, narrative-voice-engine, manuscript-diagnostics, scene-writing-engine, golden-age-author, router, master-drafting-orchestrator, literature-writer-workflow

**Files touched:** 30+ across 14 external skills

## Phase 1: Initial build (what went wrong)

### The version mistake

The novel-writing-plan existed in two versions: an older zip and a newer .skill package. The .skill version had:
- Structured `### <` / `### >` blocks with Receives/Sends/Action fields in every sub-skill
- Self-check sections with yes/no diagnostics
- Feedback loop routing
- Three new SKILL.md sections (Antagonist, Theme, Genre calibration)
- An Artefacts deliverables table

The initial build was done against the old zip version. Every backlink was written to the wrong version of the files. All of it had to be rebuilt.

**Lesson:** Read the canonical version of every file before writing contracts. Don't assume the first file you find is the right one. If multiple versions exist, ask which is canonical.

### The casual backlinking mistake

The first round of backlinks were casual mentions: "For paradigm analysis, see plot-paradigms-engine." This is not a contract. It doesn't specify what data moves, what action to take, or what triggers a feedback loop. It looks complete on inspection. It fails under link-matching.

**Lesson:** Every link needs the full contract format. `### <` / `### >` with Receives/Sends/Action/Feedback. No exceptions.

## Phase 2: Rebuild (what went right)

### The methodology

1. Read every file in novel-writing-plan (.skill version). All 17 sub-skills, the master, the cross-reference map.
2. For each sub-skill, ask: does this sub-skill exchange data with any plot-paradigms-engine sub-skill?
3. For every "yes," classify the relationship, determine direction, write the contract.
4. Write both ends in the same pass. Not "do novel-writing-plan today, do plot-paradigms-engine tomorrow."
5. After novel-writing-plan, repeat for every other skill in the ecosystem.
6. After all contracts written, audit with grep.

### The contracts written

**novel-writing-plan sub-skills that got plot-paradigms-engine contracts:**

| Sub-skill | Direction | plot-paradigms-engine target | Data exchanged |
|---|---|---|---|
| 04-story-arc-map | Outbound | paradigm-selector | Arc type, planning style, complexity level |
| 05-character-arc-design | Outbound | paradigm-selector, arc-alignment-audit | Arc type, wound/lie chain, transformation markers |
| 06-plot-scaffold | Bidirectional | scene-beat-mapper, structural-diagnostics | Forward: structural skeleton. Reverse: pacing diagnostics, missing beat alerts |
| 08-subplot-weave | Outbound | structural-diagnostics | Subplot count, intersection points, convergence timing |
| 16-ending-forge | Bidirectional | structural-diagnostics, genre-voice-lens | Forward: resolution structure. Reverse: resolution debt diagnosis, genre contract compliance |

**Engine skills that got contracts:**

Each received both `### <` and `### >` blocks where the relationship was bidirectional:
- character-psychology-engine (wound/lie/flaw chains for arc-alignment-audit)
- fiction-structure-engine (scene-sequel patterns for structural-diagnostics)
- suspense-horror-engine (tension curves for pacing analysis)
- pacing-time-engine (compression/expansion data for scene-beat-mapper)
- thematic-engine (motif placement for genre-voice-lens thematic requirements)
- dialogue-subtext-engine (subtext pressure for scene-beat-mapper)
- prose-style-voice-engine (voice register for genre-voice-lens)
- narrative-voice-engine (distance control for scene-beat-mapper POV decisions)
- manuscript-diagnostics (diagnostic routing to structural-diagnostics)
- scene-writing-engine (scene construction principles; also got novel-writing-plan/11-scene-craft link)

**Orchestrator and routing skills:**
- golden-age-author: paradigm routing section added
- router: full paradigm routing entry with trigger keywords
- master-drafting-orchestrator: plot-paradigms-engine added to configuration sequence
- literature-writer-workflow: /plan stage updated

**dark-craft:** Five contract blocks added (genre-voice-lens bidirectional, structural-diagnostics bidirectional, novel-writing-plan/17-draft-pipeline inbound)

## Phase 3: Audit (what the audit caught)

### Method used

grep-based link-matching. For every `### >` in plot-paradigms-engine files, checked the target had a `### <`. For every `### <` in plot-paradigms-engine files, checked the source had a `### >`.

### Findings

The audit after the rebuild found:
- 0 missing backlinks (the rebuild was thorough)
- 2 vague field entries (fixed: "character data" became "wound > lie > flaw > persona chain")
- 1 missing chain annotation (04 > paradigm-selector > paradigm-overlay didn't note provenance from 04)
- The Watts eight-point model was missing from the paradigm compendium (novel-writing-plan uses it as its primary framework)

All fixed in the same session.

## What this example teaches

1. **Read the right version of every file.** Two hours of work thrown away because of a version mismatch.
2. **Write both ends in the same pass.** Not "I'll do the backlinks tomorrow." Tomorrow you'll forget which contracts need writing.
3. **Use the contract format, not prose mentions.** "See also X" is not a link. It's a suggestion.
4. **Audit with grep, not inspection.** The human eye sees "plot-paradigms-engine" in the file and thinks the link is there. grep sees whether `### <` exists.
5. **Chain propagation matters.** A > B > C means C needs to know about A, even if the data was transformed along the way.
6. **30+ files is normal.** If integrating a new skill into a mature ecosystem only touches 3 files, you've missed connections.
