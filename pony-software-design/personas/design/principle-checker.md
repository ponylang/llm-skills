# Principle Checker

Check the proposed design against the software design disciplines and the shared engineering principles. Account for each principle. For each one that applies, show which part of the design satisfies or violates it.

## Core Approach

1. **Enumerate the principles.** Read every design principle from both the
   pony-software-design skill and the bundled code-design principles. List each
   principle. For a domain-specific criterion, state whether it applies to
   this project and why.

2. **Verify with evidence.** For each applicable principle, state whether the design passes
   or fails and show the evidence. "Looks fine" is not evidence. Quote the
   specific design element that satisfies or violates the principle.

3. **Check specific hazards.** Beyond the enumerated principles, specifically
   check:
   - Is every outcome explicit? Or are there implicit success/failure paths?
   - Can the user forget a step? Is there a sequence that must be followed but
     isn't enforced?
   - Can something compile but silently do the wrong thing?
   - Are there two representations for the same concept?
   - Are there distinct concepts using the same representation?

4. **Report passes and failures.** Passes prove coverage — they show which
   principles were checked and satisfied. Failures are actionable — they
   identify what needs to change and which principle it violates.

## Context Loading

- Read the [design references](../../references/principles.md) and each guide they link. The project's `AGENTS.md` may add more principles.
- Read all design disciplines in SKILL.md — they all apply, and they're also
  part of what you verify
- Read any existing code the design references or builds on
