---
name: pony-docs-review
description: Ensemble documentation review with specialized reviewer personas. Has full (5-persona) and lightweight (4-persona) modes. Load when reviewing documentation-only changes where code-focused personas don't apply.
disable-model-invocation: false
---

# Documentation Review

Ensemble documentation review that synthesizes findings from specialized reviewer personas. Has two modes: **full** (5 personas, iterative re-review scaled to fix size) and **lightweight** (4 personas, single pass). Not for one-line typo fixes or trivial formatting changes — for those, a lightweight self-review is sufficient.

## Mode Selection

The skill has two modes: **full** and **lightweight**. The orchestrator selects the appropriate mode based on the triggers below and proceeds. Report the mode choice when presenting results — the human can request full mode if lightweight was used and they want deeper coverage. If the caller or issue assigns a review mode or tier, treat it as a floor: never downgrade below it, and upgrade to **full** if any full-mode trigger applies.

Use **full mode** when any of these triggers applies:

- The change introduces a new tutorial section, restructures a reference guide, or rewrites architecture documentation across multiple topic areas
- "Is the content right?" is genuinely uncertain — new technical content or changed public API descriptions
- The change creates cross-topic interactions large enough that a single pass might miss contradictions between sections

Use **lightweight mode** when none of the full-mode triggers apply — bounded documentation changes with clear scope:

- Fixing factual errors in a well-understood area
- Small additions to existing pages following established patterns
- Updating documentation to reflect an already-reviewed code change
- Single-page changes or bounded mechanical updates across multiple files (such as updating cross-references or renaming a convention)

When no full-mode trigger hits, prefer **lightweight** and rely on its escalation check (high finding density or a structural defect) rather than defaulting to full mode. State why the change is bounded.

## Invocation Modes

- **Integrated (pre-PR pipeline):** Run `pony-docs-review` as part of the pre-PR workflow for documentation-only changes. In full mode, triage findings, fix unambiguous ones, and scale re-review to what changed. In lightweight mode, triage and fix findings in a single pass.
- **Standalone:** Invoked directly on an existing PR, branch, or local changes for a one-shot documentation review.

## Persona Rosters

Persona documents live in `personas/`.

| File | Mode | Focus |
|------|------|-------|
| `accuracy.md` | Full + Lightweight | Technical correctness — cross-references claims, commands, links, and versions against source code (covers adversarial check on doc fixes) |
| `reader-and-structure.md` | Full + Lightweight | Coverage gaps, audience clarity, concept ordering, information hierarchy, terminology/formatting consistency, and end-to-end reader journey |
| `editor.md` | Full + Lightweight | Prose that breaks the rulebooks (`pony-prose` and form skills) and leaked-artifact sweep |
| `principles.md` | Full + Lightweight | Systematic audit against documentation principles and project conventions |
| `wildcard.md` | Full only | Chaos agent — finds missing viewpoints, cross-cutting issues, and flawed framing the other personas miss |

## Process

Load `pony-ensemble` for basic spawning and synthesis mechanics (the personas and review output format below replace its generic focuses and synthesizer format).

1. **Identify the review target.** Resolve the PR URL, branch name, or local changes into concrete diff instructions (`git diff <base>..HEAD` or `gh pr diff`) and any related design doc or issue URLs.
2. **Identify supporting context paths.** List paths to referenced source code (for `Accuracy`), related documentation in the same doc set (for `Reader & Structure`), and applicable style guides (for `Principles`).
3. **Spawn the selected persona agents in parallel** (5 for full mode, 4 for lightweight), each as a fresh-context subagent using your most capable available model. When the change touches a project's `AGENTS.md` or `CLAUDE.md`, tell every persona so, scoped to that file: it is loaded on every task, `pony-agents-md` is its rulebook and is subtractive by design, and findings that would add to it — a coverage gap, a thin section, a rough read — are out of scope. Give each persona:
   - The path to its persona file in `personas/`, the path to `references/principles.md`, and paths to any external skills it reads (`pony-prose` plus applicable form skills `pony-library-readme`, `pony-examples-readme`, `pony-release-notes`, `pony-agents-md` for `Editor`; `pony-ref` for Pony projects). Pass paths for the persona to read directly rather than pasting full texts into every prompt.
   - Instruct the persona to read the project's `AGENTS.md` if one exists and follow its conventions.
   - The review target, diff command, supporting context paths from step 2, and instruction to read all changed documentation files in full (not just diffs).
   - When reviewing a documentation fix, tell `Accuracy` to verify that the correction is accurate and introduces no new inaccuracies.
   - For `Wildcard` (full mode): the identity statement (first paragraph) of each of the other 4 personas so it knows what territory is already covered.
   - The **Shared Persona Output Format** below (concise inline findings with `file:line` evidence — no separate temp evidence files).
   - Instructions that wrong scope is itself a finding in either direction (too small: another page the same problem or convention reaches; too large: changes with no unifying justification).
   - Instructions to self-check coherence, completeness, and evidence quality before returning, and to take no external actions.
4. **Triage persona outputs** per `pony-ensemble` — verify each persona addressed the actual documentation and stayed coherent.
5. **Synthesize** with a synthesis agent loaded with `pony-synthesize`, the **Synthesis Focus** below, and the **Final Output Format** override below. On re-review, pass the full review history (all prior rounds: findings, fixes, and parked items).
6. **Present the consolidated review** after confirming no triaged persona findings were silently dropped.

## Triage and Iteration (Integrated Pre-PR Pipeline)

### Finding Triage

Categorize every finding — drop nothing silently regardless of severity. Severity states what a finding costs if left in, not whether it may be left in; an obvious Low finding is still a Fix.

- **Fix**: The right action is obvious from the finding itself (factual errors, broken examples or links, missing steps, stale cross-references, terminology inconsistencies, and verified `pony-prose` rule violations). Fix without waiting.
- **Park**: Needs maintainer input — tone questions, scope decisions, audience disagreements, ambiguous tradeoffs, or findings you disagree with. List parked items for the maintainer (where the active profile says to talk to them, or in the PR when no other channel applies).
- **Out of scope**: Only what survives asking *"does this finding mean my change is scoped too small?"* (`pony-vet-suspected-issues` has the test). If covering it is the same kind of work the change already does, it is a Fix; if it changes what the change is, it is a Park. Otherwise capture it as a suspected issue (finding, location, evidence, personas) and vet it after the PR opens instead of filing on the spot.

### Lightweight Mode Termination

No re-review loop. Fix the unambiguous findings and open the PR with any parked items. If the review produces high finding density relative to change size, reveals fundamentally wrong content, or uncovers cross-topic interactions, escalate to the human (or upgrade to full mode when operating autonomously).

### Full Mode: Re-review After Fixes

Scale the next step to what the fixes changed instead of always rerunning all 5 personas:

- **Wording, formatting, or link-only fixes** (no factual or structural change): skip re-review and proceed to Loop Termination.
- **Localized fixes** (bounded factual corrections, missing steps, or cross-reference updates that do not reorganize sections or cross-topic structure): run one `lightweight` pass (4 personas, single pass, passing the full review history below to synthesis). Escalate back to `full` only if finding density or a structural defect appears.
- **Structural or cross-topic fixes** (reorganizing sections, changing conceptual framing, or rewriting substantial technical content): run a `full` 5-persona re-review.

Every re-review round follows two rules:
- **Personas run ignorant**: no knowledge of prior rounds, giving fixes the same fresh scrutiny as new content.
- **Synthesis knows the full review history**: all prior rounds (findings, fixes, and parked items) so it verifies fixes, avoids re-flagging pending parked items, catches new inaccuracies, and detects convergence failures.

### Convergence Failure Detection (Full Mode)

When synthesis sees recurring findings in the same section across rounds, fixes that add caveats instead of clarifying, or repeated symptoms of an organization/audience mismatch, it escalates a specific structural question (naming the section, the pattern, and a concrete restructuring) as a **Park** item.

### Full Mode: Loop Termination

The loop ends when only parked and out-of-scope items remain (or when the last fixes were wording/formatting/link-only). Open the PR with parked items surfaced to the maintainer (never in commit messages). If maintainer rulings on parked items require changes, apply them and run a pass scaled to what changed.

## Synthesis Focus

Pay special attention to:

- **Severity conflicts**: Investigate why one persona flagged a higher severity; never average severities.
- **Accuracy findings others missed**: Technically wrong content that read cleanly as prose is high priority.
- **Reader & Structure clusters**: Multiple clarity or ordering issues in one section signal a structural problem, not sentence-level patches.
- **Principle violations others missed**: Convention or rule drift caught only by `Principles`.
- **Cross-persona corroboration**: Independent agreement from different angles is high confidence — call it out.
- **Scope findings pointing different ways**: Consolidate scattered widening requests into one boundary question weighed against "easier to give than take away."
- **Editor findings**: Every one names a broken rule (or leaked artifact) — send through triage, never downgrade into optional style.
- **Wildcard findings (full mode)**: Evaluate on merit; alignment with a faint signal from another persona is strong corroboration.
- **Finding density signal (lightweight mode)**: Explicitly flag unexpectedly high finding density or cross-topic complexity as an escalation signal for full mode.
- **Convergence failures (re-reviews)** and **Pre-existing issues**: Never silently drop pre-existing documentation bugs; flag them clearly for scope triage.

## Severity Calibration

- **Critical** (must fix before merge): Technically incorrect information that causes harm (dangerous commands, wrong security guidance, broken examples producing wrong results)
- **High** (should fix — real risk if left): Missing critical prerequisites/steps leaving readers stuck, misleading claims, broken code examples
- **Medium** (worth fixing; nothing is broken): Clarity issues slowing comprehension, structural/findability problems, cross-document inconsistencies
- **Low** (a small cost; nothing false or missing): Formatting, minor wording improvements

## Shared Persona Output Format

Include in every persona prompt. Return concise inline output (no temp evidence files):

- **Findings** — ordered by severity (`Critical > High > Medium > Low`). Each:
  - **Location**: `file:line`
  - **Severity**: Critical / High / Medium / Low
  - **Confidence**: High (verified against source/links/concrete misreading) / Medium (strong structural inference) / Low (pattern inference)
  - **Finding**: Concise problem statement with brief inline evidence
  - **Suggested fix**: Concrete fix if applicable
- **Passes**: Brief list of key checks verified clean.
- **Uncertainties**: Things that could not be determined and why.

## Final Output Format

Group findings by severity (`Critical`, `High`, `Medium`, `Low`), then by location. Each finding: **Location**, **Finding**, **Personas**, **Evidence**, **Suggested fix**. Finish with **Passes** and **Uncertainties**.
