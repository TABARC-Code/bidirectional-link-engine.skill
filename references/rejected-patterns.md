---
name: rejected-patterns
parent: bidirectional-link-engine
version: 2.1.1
---

# Rejected Patterns

Things that look like linking but aren't. Each pattern has been tried, has failed, and is documented here so nobody repeats the mistake.

## 1. "See also" references

**Pattern:** A paragraph ending with "For more on X, see skill-name."

**Why it fails:** It tells the reader where to look but doesn't specify what data moves, what to do with it, or when to go there. It's a signpost, not a contract. When you audit with link-matching, the target skill has no corresponding inbound contract because nobody told the target it was being referenced.

**Replace with:** A structured `### >` outbound contract in the source, and a `### <` inbound contract in the target.

## 2. Bullet-point skill lists

**Pattern:**
```markdown
## Related skills
- character-psychology-engine
- fiction-structure-engine
- pacing-time-engine
```

**Why it fails:** An inventory of related names with no direction, no data specification, no action. You can't audit this. You can't tell whether the relationships are inbound, outbound, or bidirectional. You can't tell what data moves. It exists for the feeling of being thorough without the work of being precise.

**Replace with:** Individual contract blocks for each actual relationship. If a skill in the list doesn't actually exchange data with the host skill, remove it. Not every skill in the same domain is a genuine connection.

## 3. "Integrates with" prose

**Pattern:** "This skill integrates with the fiction-writing ecosystem, drawing on character-psychology-engine for wound analysis and prose-style-voice-engine for voice control."

**Why it fails:** Sounds authoritative. Contains zero operational content. What does "drawing on" mean? When? What specific data? What does the receiving skill do with it? This is marketing copy in a technical document.

**Replace with:** Specific contracts that say exactly what is drawn, when, and what happens to it.

## 4. One-sided forward references

**Pattern:** Skill A writes `### > skill-B` with full Sends/Action/Feedback fields. Skill B has no corresponding `### < skill-A`.

**Why it fails:** A thinks it's feeding B. B doesn't know. When B is refactored, nobody checks whether A's output format is still compatible because B has no record of the dependency. This is the most common failure mode in real ecosystems and the one that link-matching was designed to catch.

**Replace with:** Always write both ends. Step 6 and step 7 of `contract-writer` are not optional.

## 5. Block-presence as audit

**Pattern:** Running `grep -c 'skill-name' file.md` and treating a non-zero count as "link exists."

**Why it fails:** Counts mentions, not contracts. A skill name in a paragraph of prose, a changelog entry, a "see also" reference, or a commented-out section all register as "present." The plot-paradigms-engine audit found 26 broken links that block-presence checking reported as valid.

**Replace with:** Link-matching. Check for `### <` and `### >` patterns with populated fields. See `audit-engine`.

## 6. "Bidirectional" as a single merged block

**Pattern:**
```markdown
### <> skill-name (bidirectional)
**Exchanges:** character data and structural analysis
**Action:** mutual enrichment
```

**Why it fails:** Bidirectional means two directions, each with its own data, its own action, and its own feedback conditions. Merging them into one block hides the asymmetry. What A sends to B is rarely what B sends to A. The actions are different. The feedback triggers are different. "Mutual enrichment" is the linking equivalent of "synergy" in a business plan.

**Replace with:** Two separate contract blocks. One `### >` for what this skill sends, one `### <` for what it receives. Even when the target is the same skill.

## 7. Future-tense links

**Pattern:** "Will integrate with X in a future version" or "TODO: add link to Y."

**Why it fails:** It's not a link. It's a promise. Promises don't survive grep. If the integration hasn't been designed, don't encode it as a contract. Put it in a backlog, a TODO file, a known-debt section. Not in the contract blocks, where it looks like a real connection to anyone scanning the file.

**Replace with:** Nothing, until the integration is real. A blank is better than a fake.

## 8. Inherited links from deprecated skills

**Pattern:** Skill-A was absorbed into Skill-B. Skill-C still has `### < skill-A` in its contracts.

**Why it fails:** The reference is stale. Skill-A no longer exists. The data now comes from Skill-B, potentially in a different format or under a different sub-skill name. The contract needs updating, not just renaming.

**Replace with:** Run the `unwiring-procedure` for the deprecated skill with disposition "merge," which rewrites all references to point at the absorbing skill with updated fields.

## 9. A skill that documents the format and doesn't use it

**Pattern:** The engine's own SKILL.md ending in "Called by", "Calls" and "Bidirectional with" bullet lists, while teaching, three files away, that bullet lists are not contracts.

**Why it fails:** v2.0 shipped exactly this. Run the audit on it and you get zero contract blocks, nineteen real relationships and a clean bill of health, which is the block-presence failure again with better manners. A skill that can't pass its own audit hasn't earned the right to run it on yours.

**Replace with:** Real `###` blocks in the skill's own file, mirrored in the skills it names. v2.1 does this, and `references/ecosystem-mirrors.md` holds the other halves.

## 10. Example blocks counted as contracts

**Pattern:** `grep -rn '### >'` run over a tree that includes the documentation explaining the format. The README, the contract-writer and the worked example all contain sample blocks.

**Why it fails:** The grep hits the examples, reports forward references with no backlinks, and someone "fixes" them by inventing the other ends. That's how a fictional skill called `target-skill-name` ends up with a contract.

**Replace with:** An audit that skips code fences, which `scripts/link_audit.py` does. If you have to use grep, exclude the documentation files by hand and say so in the report.

## Contributing to this list

If you encounter a pattern that looks like linking but fails under audit, add it here. Format: pattern name, what it looks like, why it fails, what to do instead. The list grows through negative feedback. Every failed audit is a potential new entry.
