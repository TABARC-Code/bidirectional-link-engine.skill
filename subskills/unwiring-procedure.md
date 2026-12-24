---
name: unwiring-procedure
parent: bidirectional-link-engine
version: 2.1.1
---

# Unwiring Procedure

Safe removal of a skill from the network. v1.0's known debt: "no deletion/unwiring procedure yet." Paid here.

Removing a skill is harder than adding one. Adding means writing new contracts. Removing means finding every contract that references the departing skill, deciding what happens to the orphaned connections, and updating every affected file without breaking the chains those files participate in.

## When this runs

- A skill is being deprecated or retired
- A skill is being replaced by another
- A skill is being merged into another
- An audit reveals a skill has no real connections and exists in name only

## Removal procedure

### Step 1: Map the blast radius

Before touching anything, build the complete list of files that reference the departing skill.

```bash
# Find every file that mentions the skill name
grep -rl 'departing-skill-name' /path/to/ecosystem/

# Find every inbound contract referencing the skill
grep -rn '### < departing-skill-name' /path/to/ecosystem/

# Find every outbound contract referencing the skill
grep -rn '### > departing-skill-name' /path/to/ecosystem/

# Find chain references where the skill is mentioned in annotations
grep -rn 'departing-skill-name' /path/to/ecosystem/ | grep -v '### [<>]'
```

Output: a file list with line numbers, categorised as:
- Direct inbound contracts (these skills receive from the departing skill)
- Direct outbound contracts (these skills send to the departing skill)
- Chain annotations (these skills mention the departing skill in chain context)
- Prose mentions (these files mention the skill by name without a contract)

### Step 2: Decide the disposition for each connection

For each file in the blast radius, one of four things happens:

| Disposition | When | Action |
|---|---|---|
| **Redirect** | The departing skill is being replaced. | Rewrite the contract to point at the replacement skill. Update fields (the data may be different). |
| **Merge** | The departing skill is being absorbed into another. | Rewrite the contract to point at the absorbing skill, noting that the sub-skill or capability now lives there. |
| **Remove** | The connection was genuine but the capability is being dropped. | Delete the contract block. If the connection was part of a chain, re-evaluate the chain without this node. |
| **Clean** | The mention was cosmetic (prose, "see also," history). | Remove the mention. No structural change needed. |

### Step 3: Update in dependency order

Don't update randomly. Start with the skills that depend on the departing skill (they have `### < departing-skill`), because they need to know where their data is coming from now. Then update the skills that the departing skill depended on (they have `### > departing-skill`), because they need to know they've lost a consumer.

Order:
1. Skills with inbound contracts from the departing skill (redirect/merge/remove their `### <` blocks)
2. Skills with outbound contracts to the departing skill (redirect/merge/remove their `### >` blocks)
3. Chain annotations (update or remove)
4. Prose mentions (clean)
5. The departing skill itself (archive or delete, after everything else is updated)

### Step 4: Re-evaluate chains

If the departing skill was in the middle of a chain (A > departing > C), removing it may:
- Break the chain: A no longer feeds C. If C needs A's data, a new direct link is required.
- Shorten the chain: A now feeds C directly because the intermediate transformation was removed.
- Orphan the chain: C no longer receives anything. C's inbound contract is now dead.

For each affected chain, decide which case applies and update accordingly.

### Step 5: Audit the result

Run `audit-engine` on every file that was modified. The removal should not have created new broken links. If it has, there's a chain you missed in step 4.

## Replacement protocol

When skill-A is being replaced by skill-B:

1. Build skill-B's contracts first, using `contract-writer` and `chain-propagator`.
2. Run `audit-engine` on skill-B to verify it's fully wired.
3. Only then run the unwiring procedure on skill-A with disposition "redirect to skill-B."
4. Run `audit-engine` on the entire affected scope.

This order matters. If you unwire A before B is ready, you create a window where the ecosystem has broken links. Wire B first, verify, then unwire A.

## Archive, don't delete

Unless the user explicitly asks for deletion, archive the departing skill rather than deleting it. Move it to a `/retired/` or `/archive/` directory. Someone might need to reference what it did, how it was connected, or why it was removed. The archive costs nothing. The lost context costs debugging time.

## Skill relationships

### < bidirectional-link-engine

**Receives:** the name of the skill being removed, merged or replaced, and the replacement if any
**Action here:** map the blast radius, choose a disposition per file and update in dependency order
**Feedback loop:** none
