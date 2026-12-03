---
name: pony-software-design
description: Disciplines for software design work. Load when designing APIs, type systems, features, or system boundaries. Counters the tendency to retrieve familiar patterns instead of discovering what the problem actually needs. Has direct (single-agent) and ensemble (5-6 persona) modes.
disable-model-invocation: false
---

# Software Design

Load this skill when designing APIs, type systems, features, or system boundaries. The core failure mode is retrieving a familiar pattern from training data instead of deriving the design from the problem — producing interfaces that have familiar nouns but awkward ergonomics and hidden footguns.

Design is an iterative loop: every decision reveals new information that can invalidate earlier assumptions. Re-evaluate as you learn rather than defending an earlier choice made with less context.

Before proposing a design, read the [design principles](references/principles.md) and each reference it links. When principles conflict, use the [design priorities](../pony-code-principles/SKILL.md#design-priorities) and [tradeoffs in code and APIs](../pony-code-principles/SKILL.md#tradeoffs-in-code-and-apis), or follow the project's stated priorities where they differ.

## Mode selection

Select **direct** or **ensemble** mode based on scope and report the choice:

- **Direct mode (single agent)** for bounded design work within established patterns:
  - Adding a method to an existing API, a new variant in a type family, or a new handler following existing conventions
  - Boundaries and consumer patterns are already decided by adjacent features
  - Apply the disciplines and Pony guidance below directly without spawning an ensemble.
- **Ensemble mode (3 design + 2–3 evaluation personas)** for genuinely open design problems:
  - Defining a new subsystem, public API surface, type hierarchy, or ownership boundary
  - Multiple viable approaches exist with real tradeoffs to explore
  - The design must be derived from first principles rather than extending an existing pattern

## Process: ensemble mode

Load `pony-ensemble` for basic spawning and synthesis mechanics; the personas and output format below replace its generic focuses.

### 1. Understand the problem first

Before spawning personas, peel the problem statement back to the user pain point. If the prompt proposes a solution ("add convenience wrappers for X") instead of a problem ("users struggle with X because Y"), identify the underlying pain point — or ask the human if it is unclear. Lead every persona brief with the pain point, keeping the original request as context.

### 2. Stage 1 — Design (3 personas in parallel)

Spawn 3 fresh-context design personas in parallel (from `personas/design/`), using your most capable available model. Pass each persona the problem brief, relevant codebase paths, and paths to this skill and `references/principles.md`:

| File | Starting angle |
|------|----------------|
| `consumer-first.md` | Writes calling code first and derives types/interfaces from clean usage |
| `principle-checker.md` | Checks every element against design disciplines and shared principles |
| `skeptic.md` | Tries to subtract abstractions (proposed and existing) to find the smallest viable design |

Each persona returns concise inline output: its proposed design (with consumer sketches), key decisions and rejected alternatives, uncertainties, and assumptions.

Triage the 3 outputs for genuine exploration — if all three echoed the exact same conventional pattern with no rejected alternatives, push back or re-prompt before synthesizing. Then synthesize them with `pony-synthesize` into one coherent candidate design, highlighting convergences, where the Skeptic successfully subtracted complexity, and unresolved tradeoffs.

### 3. Stage 2 — Evaluation (2–3 personas in parallel, single pass)

Spawn 2–3 fresh-context evaluators (from `personas/evaluation/`) against the candidate design and codebase:

- **Always run**: `adversarial.md` (tries to break the API through misuse, partial failure, ordering bugs, and edge cases) and `wildcard.md` (looks for non-obvious failure modes and assumptions the other evaluators do not cover; include the identity statements of the other evaluators in its prompt).
- **Optional domain slot (pick 0–1 when relevant)**: `performance.md` (hot paths, allocations, actor contention), `security.md` (trust boundaries, untrusted input), or `testability.md` (hard-to-verify async or stateful interactions).

Each evaluator returns concise inline findings categorized as:

- **Adjustment**: Local fix that improves the design without changing its structure.
- **Tension**: Genuine tradeoff requiring human judgment (present options and consequences).
- **Rejection**: Fundamental structural flaw in the candidate design.

### 4. Act on evaluation results

- Apply **Adjustments** directly to the candidate design.
- Surface **Tensions** to the human with concrete options and tradeoffs.
- If an evaluator raises a **Rejection**, do not run automated multi-round design loops — present the structural flaw, the rejected design, and concrete alternative directions to the human so they can steer the next pass.

## Core design disciplines

Apply these in both direct and ensemble modes:

- **Start from the pain point, not the implied solution.** Understand what callers struggle with before naming types or methods.
- **Sketch consumer code first.** Write realistic calling code — call sites, configuration, and error handling — before defining types. If the usage code is awkward, fix the API, not the caller.
- **Inventory before inventing.** Inspect existing types, traits, conventions, and naming in the codebase before introducing new abstractions.
- **Question every abstraction.** For each proposed or existing type, ask what breaks if you remove it. Subtract anything that exists only out of habit.
- **Separate domain logic from infrastructure.** Domain types should not embed database clients, HTTP types, or I/O handles; keep them testable and reusable without infrastructure.
- **Check cohesion and ownership boundaries.** Do not accumulate unrelated responsibilities into vague types ("manager", "context", "helper"). Make ownership and lifecycle boundaries explicit.
- **Map state explicitly and state invariants.** When only a subset of field combinations is legal, replace boolean flags or optional fields with explicit state types. State ordering and structural invariants explicitly instead of leaving them implicit.
- **Surface the grain.** Identify what a structural choice makes cheap and what it makes expensive — verify that the expensive direction is not the one the domain needs to evolve along.
- **Eliminate footguns and candy-machine interfaces.** Avoid multi-step call sequences that compile when called out of order, silent defaults that hide failures, or signatures with interchangeable positional primitives.
- **Distinct semantics deserve distinct types.** Do not collapse unrelated values into raw strings, integers, or generic maps. Design explicit error vocabularies rather than opaque strings or booleans.
- **Design is the map; the plan is one path.** Document the chosen shape, invariants, and tradeoffs clearly before turning it into an implementation plan.

## Pony-specific design guidance

When designing Pony APIs, libraries, or framework features:

- **Leverage the type system.** Use union types for state instead of boolean flags, and distinct types for distinct semantics. `Any val` is almost always a sign that a type-safety question is being avoided — answer it instead.
- **Make illegal states unrepresentable.** Pony's type system can encode most invariants directly so invalid combinations do not compile.
- **Be skeptical of dynamic-language patterns.** Middleware chains, string-keyed context maps, and convention-over-configuration compensate for weak type systems. Idiomatic Pony often looks nothing like Ruby or Python.
- **Favor trait-based state machines for stateful actors.** When an actor has distinct phases where valid operations differ, represent each phase as a separate type implementing a shared trait and delegate from a thin actor shell. State transitions replace the state object and release old resources automatically (see the state machine pattern in `pony-ref`). Marker primitives with `match _state` checks are fine only for simple guards inside a single behavior — if more than one behavior branches on state, use a trait-based state machine.
- **Design around reference capabilities.** Check who reads, writes, and sends each value across actor boundaries. If an API demands `val` when callers naturally hold `ref` (or vice versa), examine that friction early.
- **Match composition to the problem.** Let the problem dictate whether composition uses actor-per-request handlers, function composition, or traits/classes rather than forcing one pattern everywhere.
