# bidirectional-link-engine.skill

Makes skills link both ways. If A knows about B, B gets to hear about A.

## Why it's here

One-way links rot quietly. You add "see also: that other skill", feel organised, and six weeks later the other skill has no idea you exist. Nothing errors. It just drifts.

So this one treats a link as a contract with two ends. Each end says what gets sent or received, what to do with it, and what comes back if it goes wrong. Then a script checks that both ends are really there, because reading 30 files by eye stops working somewhere around file seventeen.

## Install

```bash
git clone https://github.com/TABARC-Code/bidirectional-link-engine.skill bidirectional-link-engine
```

Keep that folder name; the audit goes by it. Then put the folder in your skills directory, or zip it and upload it wherever you add skills. `SKILL.md` is the way in.

The audit script needs Python 3 and nothing else.

## Running the audit

```bash
python3 scripts/link_audit.py /path/to/your/skills
```

Useful flags:

| Flag | What it does |
|---|---|
| `--json` | Machine-readable output |
| `--mentions` | Also lists skills named in passing with no contract |
| `--external a,b` | Treats skills outside the folder as unchecked, not broken |
| `--blast NAME` | Shows what you'd disturb by removing a skill |

It exits 0 when clean, 1 when something above low severity fails, and 2 if you've typed the command wrong.

## What a contract looks like

```markdown
### > target-skill
**Sends:** draft outline and open questions
**Action for target:** check the outline against its structure rules
**Feedback loop:** send back anything that fails, with the reason
```

The other end uses `### < source-skill`, with `Receives` and `Action here`. Write both in the same sitting. "I'll do the other half tomorrow" is how this starts.

## One thing to do first

The engine links to four skills that aren't in this repo: `kaizen`, `procrustean-auditor`, `skill-builder` and `skill-validation-and-repair`. Their halves of the contracts are in `references/ecosystem-mirrors.md`, ready to paste. Until then, audit this skill on its own, from inside its folder:

```bash
python3 scripts/link_audit.py . --external kaizen,procrustean-auditor,skill-builder,skill-validation-and-repair
```

## What's inside

- `SKILL.md`, the procedure
- `subskills/`, six of them: link types, contract writing, mapping, chains, auditing, removal
- `scripts/link_audit.py`, the check as code
- `tests/`, run with `python3 -m unittest discover -s tests`
- `references/`, a worked example, the patterns that look like linking and aren't, and the mirror contracts

## Limits

It checks structure, not sense. A field can be filled in, long enough to pass, and still say nothing much. Read the line.

## Licence

MIT. Author: TABARC-Code.
