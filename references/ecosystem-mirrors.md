# Ecosystem mirrors

The four skills this one talks to need the other half of each contract, or the audit fails on their side.
Paste each section into the named skill's `## Skill relationships` section. Inbound blocks go first, then
outbound, each alphabetical. Run `python3 scripts/link_audit.py SKILLS_DIR` afterwards; it should report
no findings for these pairs.

The wording below is the mirror of what `SKILL.md` already declares. If you change one end, change the other.


## kaizen

```markdown
### < bidirectional-link-engine

**Receives:** link-health metrics: contracts checked, passed, failed, orphan skills and findings by severity
**Action here:** log the metrics against the pass and open an improvement item for any critical finding
**Feedback loop:** none

### > bidirectional-link-engine

**Sends:** an improvement trigger naming the skill pass under review and the link files it touched
**Action for target:** re-run steps 3 to 7 of the sequential procedure on only those files, then report the audit result
**Feedback loop:** none
```

## procrustean-auditor

```markdown
### < bidirectional-link-engine

**Receives:** structural evidence for each link: the named data on both ends and the field text that shows it
**Action here:** separate links backed by moving data from links asserted by analogy
**Feedback loop:** none

### > bidirectional-link-engine

**Sends:** framework-fit warnings listing links that look forced, each with the claim it fails
**Action for target:** re-check each flagged link for evidence in the linked files; keep a link only if data demonstrably moves
**Feedback loop:** if a flagged link has no named data on either end, return it to procrustean-auditor as an unsupported link
```

## skill-builder

```markdown
### < bidirectional-link-engine

**Receives:** linking requirements for a new skill: peers needing contracts, fields still blank, chains to propagate
**Action here:** add the requirements to the build checklist and hold the skill's release until the audit passes
**Feedback loop:** if the audit fails after three cycles, return the unresolved list to the builder

### > bidirectional-link-engine

**Sends:** the structure of a new skill, its file list and the skills it names as peers
**Action for target:** run the full sequential procedure for the new skill and write both ends of every contract
**Feedback loop:** if a named peer cannot be opened, return the missing skill name to skill-builder before any contract is written
```

## skill-validation-and-repair

```markdown
### > bidirectional-link-engine

**Sends:** a skill path where link integrity is in question and the validator's failing checks
**Action for target:** run `scripts/link_audit.py` on that skill and its named peers, then repair with contract-writer
**Feedback loop:** none

(Inbound side: none. The link is one-way into the engine.)
```
