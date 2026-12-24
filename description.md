# bidirectional-link-engine.skill

Makes skills link both ways. If A knows about B, B gets to hear about A.

## The shape of it

The unit is the contract block, not the mention. A mention proves somebody typed a name. A contract on both ends proves the relationship was thought about twice, which is roughly once more than usual.

That's why the audit matches pairs rather than looking for names. A name sitting in a paragraph would pass a presence check and still leave the other skill in the dark.

## Choices worth knowing

The contracts are plain Markdown headings. No database, no sidecar index to fall out of step. You can read them, diff them, and grep them.

Code fences are ignored by the audit. Otherwise every example in the docs counts as a real link and the report turns into noise.

Skills that live somewhere else can be declared external. The script lists them as unchecked instead of pretending they passed.

## Where it stands

Version 2.1.1. The script has 33 tests. The vagueness check is a word count wearing a hat, so it'll flag the odd good sentence and miss the odd empty one.

Removal is the least exercised part. The procedure and the blast radius flag exist; a skill with twenty dependents hasn't been through it.

## Changing it

If you change what a contract needs, change the audit and its tests in the same commit. The two drifting apart is the exact problem this thing was built to stop.
