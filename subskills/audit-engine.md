---
name: audit-engine
parent: bidirectional-link-engine
version: 2.1.1
---

# Audit Engine

Grep-based verification that link contracts exist on both ends and have populated fields.

v1.0's audit gate checked by inspection: a human or LLM eyeballing the files and deciding whether links looked right. The plot-paradigms-engine build proved this doesn't work. Block-presence checking ("does the name appear in the file?") passed files where the name appeared in a paragraph but no contract block existed. Link-matching ("does a structured contract exist on both ends with correct fields?") caught 26 broken links that block-presence missed.

This audit engine uses grep. Not because grep is sophisticated, but because it's deterministic. Either the pattern matches or it doesn't. No judgment calls, no "close enough."

## The script

`scripts/link_audit.py` runs this whole method without grep. It reads every Markdown file under a skills
directory, finds contract blocks, ignores anything inside a code fence, and reports the findings below.

```bash
python3 scripts/link_audit.py SKILLS_DIR                  # text report, exit 1 on any failure above low
python3 scripts/link_audit.py SKILLS_DIR --json           # for piping
python3 scripts/link_audit.py SKILLS_DIR --mentions       # add low-severity "named in prose, no contract"
python3 scripts/link_audit.py SKILLS_DIR --external a,b   # skills that live outside this tree
python3 scripts/link_audit.py SKILLS_DIR --blast NAME     # blast radius for unwiring-procedure step 1
```

Point it at a single skill directory (one containing `SKILL.md`) and it audits that skill's blocks while
resolving targets against its sibling directories.

Why a script when grep is "deterministic": the grep recipes below have three holes that bit during the
second integration. They match example blocks inside code fences (every documentation file that teaches the
format trips them), they capture trailing text on the heading line as part of the target, and they cannot tell
`### > b` in file A from a `### > b` that sits under the wrong parent. The script closes all three. The recipes
stay because they work anywhere there is a shell and no Python.

What it checks, in order of severity:

| Kind | Severity | Meaning |
|---|---|---|
| `no-backlink` | critical | outbound block with no inbound block for this skill at the target |
| `no-forward` | critical | inbound block with no outbound block at the source |
| `dangling` | critical | target skill or subskill does not exist (renamed, deleted, misspelt) |
| `placeholder`, `missing-field` | high | field empty, TBD/TODO, a bare `[template]`, or absent |
| `vague`, `duplicate` | medium | field names no concrete data, no operational action or no feedback trigger; same block twice |
| `order`, `mention-only` | low | inbound-before-outbound and alphabetical rules; skill named in prose with no contract |

Vagueness is a heuristic. "Receives character data" fails because only one word carries meaning once the
filler is removed; "wound chain and friction pairings" passes. A feedback loop passes if it is `none` or
names a condition (if, when, below, after) in at least four words. Expect the odd false positive, and
read the line before rewriting it.

## Two audit methods

### Method 1: Link-matching (the correct method)

For every outbound reference (`### > target-name`) in file A, check whether a corresponding inbound reference (`### < source-name`) exists in the target file, and vice versa.

**Grep implementation:**

```bash
# Step 1: Find all outbound references in a skill directory
grep -rn '### >' /path/to/skill/ | sed 's/.*### > //' | sort -u

# Step 2: For each outbound target, check the target has an inbound reference
# Example: skill-a has "### > skill-b/subskill"
grep -rl '### < skill-a' /path/to/skill-b/

# Step 3: Find all inbound references
grep -rn '### <' /path/to/skill/ | sed 's/.*### < //' | sort -u

# Step 4: For each inbound source, check the source has an outbound reference
grep -rl '### > skill-name' /path/to/source-skill/
```

**What this catches:**
- Forward reference with no backlink (A says it feeds B, B doesn't know)
- Backlink with no forward reference (B says it receives from A, A doesn't know)
- Stale references (A references B, but B was renamed or deleted)

### Method 2: Block-presence checking (the wrong method, documented so you know to avoid it)

```bash
# This is what NOT to do
grep -c 'skill-name' /path/to/file.md
```

This counts mentions. A skill name in a paragraph of prose counts. A skill name in a "see also" list counts. A skill name in a comment about future plans counts. None of these are contracts. This method gives false confidence.

**When v1.0 used this method:** It reported all links as present. When the actual contract blocks were checked, 26 links were missing their reciprocal end. The name appeared in both files, but the structured contract only existed on one side.

## Audit procedure

### For a single skill

1. Extract all `### >` targets from the skill's files.
2. Extract all `### <` sources from the skill's files.
3. For each outbound target: check the target file has `### < [this skill]` with populated Receives and Action here fields.
4. For each inbound source: check the source file has `### > [this skill]` with populated Sends and Action for target fields.
5. For each contract block found: verify the fields are populated, not placeholder text ("TBD", "TODO", "[fill in]", empty).
6. Report: total contracts checked, passed, failed, with specific file and line numbers for failures.

### For an ecosystem

1. Run the single-skill audit on every skill in the ecosystem.
2. Cross-reference: build an adjacency matrix of all forward references and backlinks.
3. Identify asymmetries: forward without back, back without forward.
4. Identify orphans: skills with no inbound or outbound references at all.
5. Identify contract quality: blocks that exist but have empty or placeholder fields.
6. Report: summary table, then detail per failure.

## Field validation

A contract block passes field validation if and only if:

| Field | Pass condition |
|---|---|
| Sends / Receives | Names specific, concrete data. Not "information" or "data" or "output." |
| Action here / Action for target | Contains an operational instruction. Not "use as needed" or "integrate." |
| Feedback loop | Either "none" or a specific trigger condition with a named target. |

## Severity classification

| Finding | Severity |
|---|---|
| Forward reference with no backlink | Critical |
| Backlink with no forward reference | Critical |
| Contract block with empty/placeholder fields | High |
| Contract block with vague fields (fails field validation) | Medium |
| "See also" reference instead of contract block | Medium |
| Skill name in prose but no contract block | Low |
| Missing chain propagation annotation | Low |

## Audit report format

```
## Bidirectional Link Audit Report

Scope: [skills audited]
Method: Link-matching (grep-based)
Date: [date]

### Summary
- Total contracts checked: X
- Passed: Y
- Failed: Z
- Pass rate: Y/X%

### Critical failures
[file:line] A > B exists, but B has no < A contract
[file:line] B < A exists, but A has no > B contract

### High failures
[file:line] Contract block exists but Sends field is empty
[file:line] Contract block exists but Action here is "TBD"

### Medium failures
[file:line] Sends field says "character data" (too vague)

### Low findings
[file:line] skill-name mentioned in prose, no contract block
```

## Re-audit protocol

After failures are fixed, re-run the audit. Don't assume the fix worked. The fix might have:
- Written the contract in the wrong file
- Used `### >` when it should have been `### <`
- Populated one field but left another empty
- Fixed one end but broken the other

Three audit-rewrite cycles maximum. If failures persist after three rounds, escalate to the human. Something structural is wrong that grep can't diagnose.

## Skill relationships

### < bidirectional-link-engine

**Receives:** the set of skills and files changed in this pass
**Action here:** run link-matching over them and return the severity-ranked failure list
**Feedback loop:** if failures remain after three audit-rewrite cycles, stop and hand the unresolved list to the human
