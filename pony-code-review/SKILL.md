---
name: pony-code-review
description: Ensemble code review with specialized reviewer personas. Has full (6 core + conditional domain personas) and lightweight (5-persona) modes. Load when conducting a code review of a PR, branch, or local changes.
disable-model-invocation: false
---

# Code Review

Ensemble code review that synthesizes findings from specialized reviewer personas. Has two modes: **full** (6 core personas + conditional domain personas, iterative re-review scaled to fix size) and **lightweight** (5 personas, single pass). Not for one-line config changes or typo fixes — skip review or use a lightweight self-review when the active workflow allows it.

Before reviewing the change, read the [code review principles](references/principles.md) and each reference it links. When principles conflict, use the [design priorities](../pony-code-principles/SKILL.md#design-priorities) and [tradeoffs in code and APIs](../pony-code-principles/SKILL.md#tradeoffs-in-code-and-apis), or follow the project's stated priorities where they differ.

## Mode Selection

The skill has two modes: **full** and **lightweight**. The orchestrator selects the appropriate mode based on the triggers below and proceeds. Report the mode choice when presenting results — the human can request full mode if lightweight was used and they want deeper coverage. If the caller or issue assigns a review mode or tier, treat it as a floor: never downgrade below it, and upgrade to **full** if any full-mode trigger applies.

Use **full mode** when any of these triggers applies:

- The change alters a public API or documented contract
- The change introduces a new feature with non-obvious design or wide blast radius
- The change touches multiple subsystems or crosses ownership boundaries
- The change touches concurrency, memory management, FFI, or security/trust boundaries
- "Is the approach right?" is genuinely uncertain, or interactions between parts could be missed in a single pass

Use **lightweight mode** when none of the full-mode triggers apply — bounded changes within established patterns:

- Bug fix in a well-understood area
- Simple refactor (rename, extract, inline)
- Straightforward test addition
- Small feature following existing patterns
- Single-subsystem or mechanical multi-file change with clear boundaries

When no full-mode trigger hits, prefer **lightweight** and rely on its escalation check (high finding density, a structural defect, or uncovered cross-subsystem interactions) rather than defaulting to full mode. State why the change is bounded and which optional persona(s) ran.

## Invocation Modes

- **Integrated (pre-PR pipeline):** Run `pony-code-review` as part of the pre-PR workflow. In full mode, triage findings, fix unambiguous ones, and scale re-review to what changed. In lightweight mode, triage and fix findings in a single pass.
- **Standalone:** Invoked directly on an existing PR, branch, or local changes for a one-shot review.

## Persona Rosters

Persona documents live in `personas/`.

### Full mode (6 core + 0–3 conditional domain personas)

**Core six (always run):**

| File | Focus |
|------|-------|
| `correctness.md` | Logic, edge cases, completeness for valid inputs |
| `adversarial.md` | Concrete break scenarios, working backward from failure (covers fix-review adversarial focus) |
| `tests.md` | Test quality, missing tests, counterfactual reasoning |
| `principles.md` | Systematic principles audit with evidence |
| `editor.md` | Prose that breaks the rulebooks — comments, docstrings, release notes, READMEs, `AGENTS.md` — and leaked-artifact sweep |
| `wildcard.md` | Chaos agent — finds cross-cutting or uncategorized issues the other personas miss |

**Conditional domain personas (add each that applies to the diff):**

| When | Add |
|------|-----|
| Public API surface or contract changed | `api-design.md` |
| Change touches trust boundaries, parsing, auth, or untrusted input | `security.md` |
| Change is on a hot path, allocates heavily, or introduces coordination points | `performance.md` |

### Lightweight mode (5 personas, single pass)

**Core four (always run):** `correctness.md`, `adversarial.md`, `editor.md`, `principles.md`.

Editor runs on every lightweight review because small changes still carry comments, docstrings, or leaked review artifacts. Principles runs on every lightweight review so bounded changes still get a principles audit without needing a separate pre-PR principle review pass.

**Context-dependent slot (pick 1):**

| When | Pick |
|------|------|
| Tests changed or should have been changed | `tests.md` |
| API surface changed | `api-design.md` |
| Change touches trust boundaries or external input | `security.md` |
| Change is on a hot path or introduces coordination points | `performance.md` |

If the reason for picking a domain persona hits a full-mode trigger, escalate to full mode instead of compensating with the context slot. Wildcard is not part of lightweight mode.

## Process

Load `pony-ensemble` for basic spawning and synthesis mechanics (the personas and review output format below replace its generic focuses and synthesizer format).

1. **Identify the review target.** Resolve the PR URL, branch name, or local changes into concrete diff instructions (`git diff <base>..HEAD` or `gh pr diff`) and any related design doc or issue URLs.
2. **Build and run tests once before Round 1.** Capture build output and test results and pass them to the personas that need them (`Correctness`, `Adversarial`, and `Tests` when running) — no persona runs tests itself. Proceed even if build or tests fail (provide the failure output and note whether it is pre-existing or introduced by the change). On intermediate re-review rounds inside a full-mode loop, skip rebuilding and re-running tests; reviewers read the updated code directly, and you run build, tests, and lint once after the loop ends.
3. **Spawn the selected persona agents in parallel**, each as a fresh-context subagent using your most capable available model. When the change touches a project's `AGENTS.md` or `CLAUDE.md`, tell every persona so, scoped to that file: it is loaded on every task, `pony-agents-md` is its rulebook and is subtractive by design, and a large deletion from it is the intended shape of a fix, not a regression. Give each persona:
   - The path to its persona file in `personas/` (plus the paths to any skills or rulebooks that persona reads — e.g., `references/principles.md` and its linked references; for `Editor`, `pony-prose` plus applicable form skills `pony-comments`, `pony-release-notes`, `pony-library-readme`, `pony-examples-readme`, `pony-agents-md`; for `Tests`, `pony-test-design` and `pony-pbt-patterns`; for Pony repos, `pony-ref`). Pass paths for the persona to read directly rather than pasting full texts into every prompt.
   - Instruct the persona to read the project's `AGENTS.md` if one exists and follow its conventions.
   - The review target, diff command, and instruction to read all changed files in full (not just diffs) plus supporting context.
   - For `Correctness`, `Adversarial`, and `Tests`: the captured build and test results from step 2. When reviewing a fix, tell `Adversarial` to construct a concrete scenario where the bug still occurs despite the fix.
   - For `Wildcard` (full mode): the identity statement (first paragraph) of each other persona running in this round so it knows what territory is already covered.
   - The **Shared Persona Output Format** below (concise inline findings with `file:line` evidence — no separate temp evidence files).
   - Instructions that wrong scope is itself a finding in either direction (too small: another place the same cause or convention reaches; too large: changes with no unifying justification).
   - Instructions to self-check coherence, completeness, and evidence quality before returning, and to take no external actions.
4. **Triage persona outputs** per `pony-ensemble` — verify each persona addressed the actual code and stayed coherent.
5. **Synthesize** with a synthesis agent loaded with `pony-synthesize`, the **Synthesis Focus** below, and the **Final Output Format** override below. On re-review, pass the full review history (all prior rounds: findings, fixes, reasons for wording edits, and parked items).
6. **Present the consolidated review** after confirming no triaged persona findings were silently dropped.

## Triage and Iteration (Integrated Pre-PR Pipeline)

### Finding Triage

Categorize every finding — drop nothing silently regardless of severity. Severity states what a finding costs if left in, not whether it may be left in; an obvious Low finding is still a Fix.

- **Fix**: The right action is obvious from the finding itself (bugs, missing tests, stale docs, pattern violations, naming issues, and verified `pony-prose` / `pony-comments` rule violations). Fix without waiting.
- **Park**: Needs human input — design questions, principle tensions, ambiguous tradeoffs, or findings you disagree with. List parked items for the human (where the active profile says to talk to them, or in the PR when no other channel applies).
- **Out of scope**: Only what survives asking *"does this finding mean my change is scoped too small?"* (`pony-vet-suspected-issues` has the test). If covering it is the same kind of work the change already does, it is a Fix; if it changes what the change is, it is a Park. Otherwise capture it as a suspected issue (finding, location, evidence, personas) and vet it after the PR opens instead of filing on the spot.

### Lightweight Mode Termination

No re-review loop. Apply the Fix items, run final build, tests, and lint once, and open the PR with any parked items. If the review produces high finding density relative to change size, reveals a flawed approach, or uncovers cross-subsystem interactions, escalate to the human (or upgrade to full mode when operating autonomously).

### Full Mode: Re-review After Fixes

Scale the next step to what the fixes changed instead of always rerunning every persona and test suite:

- **Wording, formatting, comment, or rename-only fixes** (no logic or structural change): skip re-review and proceed to Loop Termination.
- **Localized fixes** (bounded logic, edge-case, or test fixes that do not change APIs, data structures, or module boundaries): run one `lightweight` pass (5 personas, single pass, passing the full review history below to synthesis). Escalate back to `full` only if finding density or a structural defect appears.
- **Structural or boundary fixes** (changes to APIs, data structures, cross-module control flow, or ownership boundaries): run a `full` re-review.

Do not rebuild or re-run the test suite between intermediate review rounds; defer the final build, test, and lint run until Loop Termination.

Every re-review round follows two rules:
- **Personas run ignorant**: no knowledge of prior rounds, giving fixes the same fresh scrutiny as new code.
- **Synthesis knows the full review history**: all prior rounds (findings, fixes, reasons for wording edits, and parked items) so it verifies fixes, avoids re-flagging pending parked items, catches regressions, and detects convergence failures.

If a persona proposes undoing an earlier wording edit, keep the current text and note why under **Passes** unless the current text is ambiguous, inaccurate, or breaks a rule. A preference reversal alone does not count toward a convergence failure.

### Convergence Failure Detection (Full Mode)

When synthesis sees recurring findings in the same area across rounds, rising fix complexity (piling on branches or special cases), or repeated symptoms of the same structural mismatch, it escalates a specific structural question (naming the abstraction, the bug pattern, and a concrete replacement) as a **Park** item.

### Full Mode: Loop Termination

The loop ends when only parked and out-of-scope items remain (or when the last fixes were wording/formatting/comment/rename-only). Run build, tests, and lint once to verify the final state. If that run fails, fix it: a trivial or test-only fix needs no additional review; a non-trivial logic fix gets one `lightweight` pass followed by a final build and test check. Open the PR with parked items surfaced to the human (never in commit messages). If human rulings on parked items require changes, apply them and run a pass scaled to what changed plus a final build and test check.

## Synthesis Focus

Pay special attention to:

- **Severity conflicts**: Investigate why one persona flagged a higher severity; never average severities.
- **Pattern detection**: Clusters of small findings in one area often reveal one structural defect.
- **Adversarial & Tests alignment**: Failure paths missed by `Correctness`, and test gaps matching `Adversarial` or `Correctness` findings, are top priority.
- **Principle violations others missed**: Systematic blind spots caught only by `Principles`.
- **Cross-persona corroboration**: Independent agreement from different angles is high confidence — call it out.
- **Scope findings pointing different ways**: Consolidate scattered widening requests into one boundary question weighed against "easier to give than take away."
- **Editor findings**: Verify the cited rule applies; send every verified rule violation through triage (never downgrade into optional style).
- **Wildcard findings (full mode)**: Evaluate on merit; alignment with a faint signal from another persona is high-value corroboration.
- **Finding density signal (lightweight mode)**: Explicitly flag unexpectedly high finding density or hidden complexity as an escalation signal for full mode.
- **Convergence failures (re-reviews)** and **Pre-existing issues**: Never silently drop pre-existing problems; flag them clearly for scope triage.

## Severity Calibration

- **Critical** (must fix before merge): Bugs causing data loss, security vulnerabilities, crashes, or silent wrong results
- **High** (should fix — real risk if left): Edge-case failures, broken contracts, missing critical tests, misleading APIs
- **Medium** (worth fixing; nothing is broken): Clarity or maintainability defects, structural smells, minor test/doc gaps
- **Low** (a small cost; nothing false or missing): Formatting, minor wording or naming improvements

## Shared Persona Output Format

Include in every persona prompt. Return concise inline output (no temp evidence files):

- **Findings** — ordered by severity (`Critical > High > Medium > Low`). Each:
  - **Location**: `file:line`
  - **Severity**: Critical / High / Medium / Low
  - **Confidence**: High (verified from code/tests) / Medium (strong structural inference) / Low (pattern inference)
  - **Finding**: Concise problem statement with brief inline evidence (code/line quote)
  - **Suggested fix**: Concrete fix if applicable
- **Passes**: Brief list of key checks verified clean.
- **Uncertainties**: Things that could not be determined and why.

## Final Output Format

Group findings by severity (`Critical`, `High`, `Medium`, `Low`), then by location. Each finding: **Location**, **Finding**, **Personas**, **Evidence**, **Suggested fix**. Finish with **Passes** and **Uncertainties**.
