# Pony LLM Skills

Skills for working with [Pony](https://www.ponylang.io) in any LLM coding harness that supports sub-agents. Your LLM loads skills and their references on demand during coding sessions.

## Tested with

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code)

## Compatible with

- [OpenAI Codex](https://developers.openai.com/codex) — Codex loads the same `SKILL.md` format from `~/.agents/skills`, where `install.py` installs them.

**About the `pony-` prefix:** All skills in this repo use a `pony-` prefix as an org namespace to avoid name collisions with skills from other sources. Some skills (like `pony-ref`) are Pony-language-specific. Others (like `pony-ensemble` and `pony-code-review`) are language-agnostic methodology skills that work on any codebase — the prefix is about where they come from, not what languages they apply to.

## Installation

You need Git, Python 3.8 or later, and a filesystem that supports hard links where you install the skills. Your home directory must support SQLite file locking. Clone the repository and run the installer to copy the skills into each detected harness.

```bash
git clone https://github.com/ponylang/llm-skills.git
cd llm-skills
python install.py
```

Claude Code gets its copies in `~/.claude/skills/` and Codex in `~/.agents/skills/`. To select harnesses yourself, pass `--claude`, `--codex`, or both. Add `--dry-run` to preview an install, update, or uninstall. A preview lists new files as prospective copies. If the filesystem treats two names as the same path, the actual install skips colliding files. Use real directories for each part of the selected harness path under your home directory. The installer skips the harness if that path contains a symlink or a Windows junction.

The installer skips files that already exist at paths it has never installed. To install the repository's copy there, move yours aside and rerun the command. Once the installer creates a file, it tracks that path. Updates and uninstalls can overwrite or remove a replacement file you put there. Keep `~/.pony-llm-skills-install.sqlite3` between runs. The installer uses it to identify the files it can update and remove.

Run one installer at a time. Leave the destination directories and any skill links from an earlier install in place while the command runs. If a run is interrupted, rerun the same command. An interruption just after the installer creates a directory can leave an empty directory behind on uninstall.

Start a new session to use the installed skills.

**Invoking a skill:** In Claude Code, load a skill with a slash command like `/pony-ref`. In Codex, skills load automatically based on their description, or you can mention one explicitly with `$pony-ref`.

### Updating

From the clone, pull changes and rerun the installer. If you selected a harness at install time, pass the same flag when updating.

```bash
git pull
python install.py
```

The installer refreshes its copies and removes files it previously installed that are now gone from the clone. Files you add alongside the installed files stay in place.

Make skill edits in the clone. The installer copies the working versions of Git-tracked files, including your uncommitted edits. Use `git add` to include a new file. Reinstalling overwrites edits made directly to an installed copy.

### Migrating from a symlink install

Run the update commands above in the clone you originally installed from. The installer removes any symlink in the harness's skills directory whose absolute target is a same-named directory directly inside that clone. This includes links you created by hand and links whose target directory has since been deleted.

The installer then copies the tracked skill files. Any private, untracked files you could previously access through a link stay in the clone and are absent from the installed copy. If any harness still uses skill links, migrate or uninstall those skills before moving the clone.

### Uninstalling

```bash
python install.py --uninstall
```

Uninstall removes the installer’s copies and any [matching legacy skill links](#migrating-from-a-symlink-install) from all detected harnesses. Pass `--claude` or `--codex` to uninstall from one harness. Files in your clone and files you added alongside the installed copies stay in place.

## Skills

### Routing

#### pony-skills

A routing index for the other skills — load it (or reference it from a Pony project's `CLAUDE.md` or `AGENTS.md`) and it tells you which `pony-*` skill to load for each task. It also points build and dependency work to the [Pony build instructions](pony-skills/references/build.md).

### Pony Language

#### pony-ref

The Pony language reference. Load it before writing, changing, reviewing, or documenting Pony code, and for questions about the language, runtime, testing, stdlib, or performance.

What's in the quick reference (loaded into context automatically):

- Reference capabilities table, subtyping rules, and key patterns (consume, recover, destructive read)
- Common gotchas (iso aliasing, async stdin, scoping, type aliases)
- Integer arithmetic modes (wrapping, partial, checked)
- Syntax for named arguments and method chains
- Event handling in trait-based state machines
- Property-based testing patterns and gotchas
- Stdlib pitfalls (Reader, Array, Writer, buffered)
- Panic primitives ("mort" pattern)
- pony-agent-server — a JSON query server for type information (ponyc 0.75.0+)

What's in the `references/` directory (read on demand for deeper questions):

- [Pony test conventions](pony-ref/references/tests.md) for I/O cleanup, test declarations, and package test runners
- **Type system synopsis** — distilled from the academic papers. Deny-properties matrix, subtyping lattice, viewpoint adaptation tables, safe-to-write rules, recovery, generics.
- **Runtime/GC synopsis** — ORCA object GC, MAC actor cycle collection, per-actor heaps, causal messaging, the scheduler. Includes an "Implementation Divergences" section documenting where the current ponyc runtime has evolved beyond the papers.
- **Academic papers** — the full text of all nine Pony papers covering the type system, garbage collection, generics, and distributed programming.
- **Website content** — snapshots of the Pony tutorial, patterns cookbook, and main website (via their llms.txt files). Covers language fundamentals, idiomatic patterns, tooling guides, and FAQ.

### Project Conventions

#### pony-prose

How the words read in any prose that ships with the code — comments, docstrings, release notes, READMEs, a project's `AGENTS.md`, commit messages. Load it before writing any of them. It is the layer under the form-specific skills: they say what belongs in each kind of prose, this says how to write it plainly.

What's in the quick reference:

- Write plainly, and stop there — no flourish pass for these forms
- Say a fact the reader can check; cover the phrasing and confirm a claim remains
- Cut formulaic docstring openers ("Names the…", "Holds the…", "This method…") and say what the thing is
- Never coin jargon; don't give non-person nouns intent or a job; keep antecedents clear
- Don't inflate or invent; aim criticism at the problem, never the person

#### pony-comments

What earns a comment, what never belongs in one, and what to do when two distant things must change together. Load it before writing or changing a comment or docstring. Pairs with `pony-prose`, which covers how the words themselves read.

What's in the quick reference:

- Default to not writing a comment; a better name beats a comment that can go stale
- Never write a fact with a shelf life (what CI runs, whether a test exists, a version, what the body does)
- Never narrate history, list callers, or leave dead status prose
- Package docstrings that help Pony callers choose an API
- The coupling decision: remove it, pin it, or comment both ends — in that order

#### pony-agents-md

What earns a line in a project's `AGENTS.md`, and what never belongs in one. Load it before writing or changing `AGENTS.md` or `CLAUDE.md`. The file is read on every task in the repository, so it is the most expensive prose the project has — and the agent adding to it is the one who can least see that cost.

What's in the quick reference:

- A line earns its place only if reading it there is cheaper and truer than reading the code
- Name the one thing in the code a fact is about; if you can name it, it belongs to that thing, not this file
- Never describe the current code — a state table, a field list, a call sequence, a restated signature
- What earns a line: the picture no single file can hold, the commands, the conventions, and the traps
- When it goes out of date, delete it rather than update it
- Don't review your own addition — spawn a cold reader that has not seen your change

#### pony-examples-readme

Conventions for writing `examples/README.md` files in ponylang projects. In a Pony project, load this skill when adding, updating, or reorganizing examples or writing their README. Also load it when planning a feature if the project has an examples directory.

What's in the quick reference:

- Planning a step to add or update an example of the new API and keeping the examples README current
- Structure conventions (title, intro paragraph, example entries, category grouping)
- Description format (what it does, what it demonstrates, key concepts)
- Ordering strategies (by complexity, by category, by directory name)
- What to omit (build instructions, source code snippets, detailed setup)

#### pony-library-readme

Conventions for writing Pony library project READMEs. Load it when writing or updating a library's top-level README.

What's in the quick reference:

- Required sections in order (title, intro, status, installation, API documentation)
- Optional sections (dependencies, usage with inline code examples)
- What ponylang library READMEs deliberately omit (badges, contributing, license, table of contents)

#### pony-release-notes

In a Pony project, load this skill during planning, when changing source code or dependencies, and when preparing a PR with user-facing changes. Use it to write release notes and update the CHANGELOG.

What's in the quick reference:

- Eligibility for user-facing changes in released projects
- Writing style (user-focused descriptions, dependency bugs as your bugs, breaking change before/after examples)
- Mechanics (`.release-notes/` directory, individual files per PR, CI aggregation)
- Changelog labels (`changelog - fixed`, `changelog - added`, `changelog - changed`)
- Single-type vs. multi-type PR workflows
- Rules for updating accumulated unreleased notes

This skill assumes the target repo has the following GitHub Actions installed and configured:

- [changelog-bot-action](https://github.com/ponylang/changelog-bot-action) — updates CHANGELOG based on PR labels
- [release-notes-bot-action](https://github.com/ponylang/release-notes-bot-action) — aggregates `.release-notes/*.md` files on release

### Development Workflow

#### pony-code-principles

Read the design principles and editing rules when changing code. Projects can also select individual references for qualified names and type-system conventions, sensitive data, or the scope of a change.

#### pony-software-design

Disciplines for software design work — APIs, type systems, features, system boundaries. Load it when designing new interfaces or deciding where ownership boundaries fall. Counters the tendency to retrieve familiar patterns instead of discovering what the problem needs.

Has full (8-persona) and lightweight (5-persona) modes. Full mode runs design (3 personas) and evaluation (5 personas) stages with a feedback loop. Lightweight mode keeps all design personas but reduces evaluation to 2 personas in a single pass.

#### pony-code-review

Ensemble code review with specialized reviewer personas. Load it when conducting a code review of a PR, branch, or local changes.

Has full (9-persona, iterative re-review) and lightweight (4-persona, single pass) modes. Personas cover correctness, security, performance, API design, test quality, adversarial scenarios, design principles, prose that breaks the rulebooks (comments, docstrings, release notes, READMEs, `AGENTS.md`), and wildcard concerns.

#### pony-docs-review

Ensemble documentation review — the prose counterpart to `pony-code-review`. Load it when reviewing a documentation-only change (tutorials, READMEs, reference pages). Has full (9-persona, iterative re-review) and lightweight (4-persona, single pass) modes; personas cover accuracy, completeness, prose that breaks `pony-prose`, audience fit, structure, consistency, reader experience, principles, and wildcard concerns.

#### pony-vet-suspected-issues

How to handle a problem you notice while working on something else — the bug you spotted in passing, or a finding a review turned up. Load it when you spot one, or when a PR is open and you have some to work through.

First you decide whether it belongs to the change you're making — whether that change should have covered it. If it does, it is part of that change. If it doesn't, you capture it as a suspected issue instead of filing on the spot, and vet it after the PR is open: establish it's real, debug it for the cause and how far it reaches, check for duplicates, and review the draft before filing — or discard it. `pony-code-review` and `pony-docs-review` route findings outside the current change here.

#### pony-test-design

Two-stage ensemble for planning meaningful tests. Load it when planning or writing tests, including regression tests, or reviewing test quality. Counters the tendency to write tests that exercise the stdlib instead of your code.

Has full (9-persona) and lightweight (5-persona) modes. Stage 1 (planning) produces a test strategy from three different analytical angles. Stage 2 (evaluation) stress-tests the strategy for coverage gaps, weak assertions, and missed property-testing opportunities.

#### pony-pbt-patterns

Property-based and generative testing patterns. Load it when writing property-based tests, generators, or generative test suites.

Built on one idea — chance is not coverage, so a generator must bias toward where bugs live. Covers biasing toward important values, swarm testing (varying which operations are enabled so emergent state reaches the extremes), the valid/invalid/mixed boundary triad, compositional generators, and multi-angle oracles. Maps directly onto Pony's property testing framework in `pony_test`.

#### pony-debug

Structured debugging protocol with checkpoints. Load it when debugging non-trivial issues — before forming any hypothesis about the cause.

Provides an OODA-loop investigation process: gather observations and controls, compare reproduction measurements with incident evidence, and separate guarantees, observations, and interpretations in a cumulative logbook. Use discriminating measurements to investigate hypotheses, retaining evidence sources and unresolved limits. Exhaust alternatives consistent with a stated invariant before questioning it. Once the causal links have evidence, find every place the cause reaches, decide where the fix belongs, and verify the mechanism and symptom against incident measurements and applicable controls. Especially valuable for Pony's subtle failure modes (capability violations, FFI issues, actor lifecycle problems, CI timeouts from undisposed resources).

### Infrastructure

#### pony-ensemble

The mechanical process for producing higher-confidence outputs through decorrelated reasoning paths. Load it when you want the ensemble approach. Multiple agents work the same problem with slightly different attention focuses, then a synthesizer integrates their outputs.

This is infrastructure — `pony-software-design`, `pony-code-review`, and `pony-test-design` all build on it with domain-specific customizations.

#### pony-synthesize

Fixed instructions for the ensemble synthesizer — integrates multiple agent outputs into a single higher-quality result. Load it as part of the ensemble workflow.

This is infrastructure — loaded by `pony-ensemble` during the synthesis step.

## Suggested Triggers

Add these to your `CLAUDE.md` or `AGENTS.md` to load skills automatically when relevant. Two ways to do it: load the `pony-skills` routing index with a single trigger that covers all of them, or add individual triggers for just the skills you want.

### pony-skills trigger

> **Load `pony-skills` at the start of Pony work**: At the start of work in a Pony project, load the `pony-skills` skill — a routing index that tells you which `pony-*` skill to load for each task. This one trigger covers all of the skills below.

Prefer to pick individually? Add any of these instead:

### Pony build instructions

> **Read the Pony build instructions for builds and dependency changes.** When building a Pony project, changing its build or dependencies, or diagnosing stale Corral dependencies, read `references/build.md` in the installed `pony-skills` skill.

### pony-ref trigger

> **Load `pony-ref` proactively when working on Pony code**: Load it before writing, changing, reviewing, or documenting Pony code, and for questions about the language, runtime, testing, stdlib, or performance.

### pony-prose trigger

> **Load `pony-prose` before writing prose that ships with the code**: Before writing or changing a comment, docstring, release note, README, `AGENTS.md`, issue, PR description, or commit message, load `pony-prose` — the rulebook for writing it plainly.

### pony-comments trigger

> **Load `pony-comments` before writing a comment or docstring**: Before writing or changing any comment or docstring, load `pony-comments` — what earns a comment, what never belongs in one, and how to handle two distant things that must change together.

### pony-agents-md trigger

> **Load `pony-agents-md` before writing a project's `AGENTS.md`**: Before writing or changing `AGENTS.md` or `CLAUDE.md`, load `pony-agents-md` — what earns a line in a file that is read on every task, and what belongs to the code instead.

### pony-examples-readme trigger

> **Load `pony-examples-readme` when working on examples**: In a Pony project, load this skill when adding, updating, or reorganizing examples or writing their README. Also load it when planning a feature if the project has an examples directory.

### pony-library-readme trigger

> **Load `pony-library-readme` for library READMEs**: Load it when writing or updating a `README.md` for a Pony library project.

### pony-release-notes trigger

> **Load `pony-release-notes` for release notes and CHANGELOG**: In a Pony project, load this skill during planning, when changing source code or dependencies, and when preparing a PR with user-facing changes.

### pony-code-principles trigger

> **Load `pony-code-principles` before changing code.** Read its design principles and editing rules.

### pony-software-design trigger

> **Load `pony-software-design` for design work**: When the task involves designing APIs, type systems, features, or system boundaries — not just implementing an existing design — load `pony-software-design` before starting. This includes any work where you're deciding what types to create, what a public interface looks like, or where ownership boundaries fall.

### pony-code-review trigger

> **Load `pony-code-review` for code reviews**: When conducting a code review of a PR, branch, or local changes, load `pony-code-review`. Not for one-line config changes or typo fixes.

### pony-docs-review trigger

> **Load `pony-docs-review` for documentation reviews**: When reviewing a documentation-only change (tutorials, READMEs, reference pages), load `pony-docs-review`. Not for one-line typo or formatting fixes.

### pony-vet-suspected-issues trigger

> **Load `pony-vet-suspected-issues` for problems you notice while working on something else**: When you spot a bug or gap while working on something else, or a review surfaces a finding outside the current change, first decide whether it belongs to the change you're making — whether that change should have covered it. If it doesn't, capture it as a suspected issue and vet it after the PR is open before filing — don't file on the spot. Load `pony-vet-suspected-issues`.

### pony-test-design trigger

> **Load `pony-test-design` when writing tests**: Load it when planning or writing tests, including regression tests, or reviewing test quality.

### pony-pbt-patterns trigger

> **Load `pony-pbt-patterns` when writing property-based tests**: Load it when writing property-based tests, generators, or generative test suites.

### pony-debug trigger

> **Load `pony-debug` when you start debugging**: Before forming any hypothesis about the cause of a non-trivial issue, load `pony-debug`. It provides a structured protocol with checkpoints.
