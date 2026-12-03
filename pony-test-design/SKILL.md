---
name: pony-test-design
description: Disciplines and lightweight ensemble for planning meaningful tests. Load when planning or writing tests, including regression tests, or reviewing test quality. Counters the tendency to write tests that exercise the stdlib instead of your code. Has direct (single-agent) and ensemble (4-persona) modes.
disable-model-invocation: false
---

# Test Design

This skill targets tests that pass and get merged while providing false confidence — tests that exercise the stdlib instead of your code, cannot fail when the code breaks, mirror internal constants instead of contracts, or depend on brittle OS/timer behavior.

For a Pony test suite, also read [Pony test conventions](../pony-ref/references/tests.md).

## Mode selection

Select **direct** or **ensemble** mode based on scope and report the choice:

- **Direct mode (single agent)** for bounded test work within established patterns:
  - Adding a regression test for a known bug
  - Extending an existing test pattern to a new variant
  - Testing a straightforward function or module with clear inputs and outputs
  - Apply the disciplines and portability checklist below directly without spawning an ensemble.
- **Ensemble mode (2 planning + 2 evaluation personas)** for complex test strategy:
  - Testing a new subsystem, protocol, or concurrency/actor interaction
  - Code under test has complex state, many paths, or crosses multiple boundaries
  - The right test approach (integration boundary, property invariants, failure injection) is genuinely uncertain

## Process: ensemble mode

Load `pony-ensemble` for basic spawning and synthesis mechanics; the personas and output format below replace its generic focuses.

### 1. Stage 1 — Planning (2 personas in parallel)

Spawn 2 fresh-context planners in parallel (from `personas/planning/`), using your most capable available model. Pass each planner the task description, paths to the code under test, paths to existing tests, and the path to this skill:

| File | Focus |
|------|-------|
| `contract-focused.md` | Outside-in from the public API, types, docstrings, and promises (without anchoring on implementation) |
| `boundary-and-failure.md` | Inside-out from implementation branches/state transitions plus backward from failure modes and misuse |

Each planner returns a concise inline test list where each proposed test specifies: **Test name**, **Coverage target**, **Input approach** (property-based or example-based with rationale), **Expected assertions**, and **Rationale** (what bug it catches).

Synthesize both plans into one deduplicated candidate test strategy, noting where inside-out and outside-in tests converge, where failure modes add missing cases, and resolving any scope or property-vs-example disagreements.

### 2. Stage 2 — Evaluation (2 personas in parallel, single pass)

Spawn 2 fresh-context evaluators in parallel with the candidate test strategy, paths to the code under test, and this skill:

- **`personas/evaluation/evaluator.md`**: Checks all five axes in one pass:
  1. **Specificity**: Does each test exercise the code written (not the stdlib) at the right integration boundary?
  2. **Counterfactual**: Is there a concrete code mutation that breaks each test, without mirroring internal layout?
  3. **Coverage**: Are branches, boundaries, state transitions, and sibling variants covered with consistent rigor?
  4. **Property opportunities**: Should repeated examples be replaced or complemented by property-based invariants?
  5. **Portability**: Does any test rely on OS socket buffer hints, application-level mute blocking kernel TCP state, or negative assertions behind timers?
- **`personas/evaluation/wildcard.md`**: Unconstrained check for weird, cross-cutting, or unstated assumptions the five structured axes miss (include the identity statement of `evaluator.md` in its prompt).

Each evaluator returns concise inline findings categorized as **Adjustment** (apply directly), **Tension** (present options to the human), or **Rejection** (structural flaw — rethink the strategy or escalate to the human; do not run automated multi-round loops).

## The disciplines

Apply these in both direct and ensemble modes:

1. **Test the code you wrote.** Ask whether the test would still pass with your feature code deleted. If your feature wraps a stdlib function, test through the boundary where your code parses input, makes decisions, calls the stdlib, and produces output.
2. **Test at integration boundaries.** Find the narrowest boundary that still exercises your actual code paths (for an actor, construct it with controlled inputs and observe outputs rather than testing private helpers in isolation). Check constructors and injectable interfaces before concluding something is untestable.
3. **Each test owns its inputs.** Define inputs inline per test instead of coupling tests through shared mutable fixtures.
4. **Properties and edge cases.** Favor property-based tests for invariants across input spaces (load `pony-pbt-patterns` for generator design, or write a manual property loop when no PBT library is available). Pair them with explicit example-based tests for exact boundaries (zero, empty, one, max, off-by-one, valid/invalid transition).
5. **No unverified magic values.** Never assume a specific literal triggers overflow, throttling, or an error path — compute or verify the boundary explicitly, or test across a property range.
6. **Counterfactual testing.** For regression, async/actor, and property-based tests, verify empirically by mutating the code under test (or checking generator coverage) that each assertion actually fails when the tested behavior is broken; for straightforward synchronous assertions where the failing condition is obvious, a static check is sufficient. Always assert on the specific dimension under test rather than whole-output snapshots. Run only the targeted test during iteration, then the full suite once at the end.
7. **Consistent rigor across variants.** If a pattern has N variants (type families, format handlers, similar APIs), test all N with the same boundary rigor — do not test the first thoroughly and smoke-test the rest.
8. **Tests are part of done.** Do not defer test coverage for code introduced in the current change to follow-up issues. Include exact build and test commands in every test plan.

## Systems and portability checklist

Check every test plan against these failure modes before writing code:

- **Mirroring internal layout**: Assert on contract-level observables, not copied internal constants, offsets, or private geometry that break on harmless refactors.
- **Application-level control as OS-level guarantee**: Muting a connection in user space does not stop the OS kernel from ACKing TCP FINs. Control protocol state explicitly through a fake backend or protocol ordering rather than hoping the kernel pauses.
- **Relying on socket buffer hints**: `SO_SNDBUF` and `SO_RCVBUF` are hints the kernel may double or ignore. If a test requires backpressure, detect whether backpressure actually formed and fail fast with a diagnostic instead of assuming a fixed payload triggers it.
- **Negative assertions behind timers**: Waiting N milliseconds to assert "X did not happen" proves only window timing, not prevention, and flakes under load. Assert on the mechanism that prevents X instead.
