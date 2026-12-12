# Pony LLM Skills

Skills for working with [Pony](https://www.ponylang.io) in any LLM coding harness. Your LLM loads skills and their references on demand during coding sessions.

## Tested with

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code)
- [Google Antigravity CLI](https://antigravity.google) — the Antigravity CLI loads user skills from `~/.agents/skills`, the same directory as Codex.

## Compatible with

- [OpenAI Codex](https://developers.openai.com/codex) — Codex loads the same `SKILL.md` format from `~/.agents/skills`, where `install.py` installs the skills.

## Installation

You need Git, Python 3.8 or later, and a filesystem that supports hard links where you install the skills. Your home directory must support SQLite file locking. Clone the repository and run the installer to copy the skills into each detected harness.

```bash
git clone https://github.com/ponylang/llm-skills.git
cd llm-skills
python install.py
```

Claude Code gets its copies in `~/.claude/skills/`. Codex and the Antigravity CLI share one set of copies in `~/.agents/skills/`. The installer detects Claude Code from `~/.claude`, Codex from `~/.codex` or `~/.agents`, and the Antigravity CLI from `~/.gemini/antigravity-cli`. To select harnesses yourself, pass any combination of `--claude`, `--codex`, and `--antigravity`. Add `--dry-run` to preview an install, update, or uninstall. A preview lists new files as prospective copies. If the filesystem treats two names as the same path, the actual install skips colliding files. Use real directories for each part of the selected harness path under your home directory. The installer skips the harness if that path contains a symlink or a Windows junction.

The installer skips files that already exist at paths it has never installed. To install the repository's copy there, move yours aside and rerun the command. Once the installer creates a file, it tracks that path. Updates and uninstalls can overwrite or remove a replacement file you put there. Keep `~/.pony-llm-skills-install.sqlite3` between runs. The installer uses it to identify the files it can update and remove.

Run one installer at a time. Leave the destination directories and any skill links from an earlier install in place while the command runs. If a run is interrupted, rerun the same command. An interruption just after the installer creates a directory can leave an empty directory behind on uninstall.

Start a new session to use the installed skills.

**Invoking a skill:** In Claude Code, load a skill with a slash command like `/pony-ref`. In Codex, skills load automatically based on their description, or you can mention one explicitly with `$pony-ref`. In the Antigravity CLI, skills load automatically based on their description, or you can pick one from the `/` menu.

### Updating

From the clone, pull changes and rerun the installer. If you selected a harness at install time, pass the same flag when updating. Either `--codex` or `--antigravity` updates the shared `~/.agents/skills/` copies.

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

Uninstall removes the installer’s copies and any [matching legacy skill links](#migrating-from-a-symlink-install) from all detected harnesses. Pass a harness flag to uninstall from that harness's skills directory only. Codex and the Antigravity CLI share their copies, so uninstalling from one also removes the skills from the other. Files in your clone and files you added alongside the installed copies stay in place.

## Skills

**About the `pony-` prefix:** All skills in this repo use a `pony-` prefix as an org namespace to avoid name collisions with skills from other sources.

### Routing

#### pony-skills

An index of Pony skills by task, with [Pony build instructions](pony-skills/references/build.md) for builds and dependency management.

### Pony Language

#### pony-ref

A reference for the Pony language, runtime, standard library, and testing tools.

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

#### pony-examples-readme

Conventions for documenting examples in a Pony project's `examples/README.md`.

What's in the quick reference:

- Adding or updating an example for a new or changed public API and keeping the examples README current
- Structure conventions (title, intro paragraph, example entries, category grouping)
- Description format (what each example does, what it demonstrates, key concepts)
- Ordering strategies (by complexity, by category, by directory name)
- What to omit (build instructions, source code snippets, detailed setup)

#### pony-library-readme

Conventions for the top-level README in a Pony library.

What's in the quick reference:

- Required sections in order (title, intro, status, installation, API documentation)
- Optional sections (dependencies, usage with inline code examples)
- Sections to omit from ponylang library READMEs (badges, contributing, license, table of contents)

#### pony-release-notes

Release notes and CHANGELOG conventions for Pony projects.

What's in the quick reference:

- Eligibility for user-facing changes in released projects
- Writing style (user-focused descriptions, dependency bugs as your bugs, breaking change before/after examples)
- Mechanics (`.release-notes/` directory, individual files per PR, CI aggregation)
- Changelog labels (`changelog - fixed`, `changelog - added`, `changelog - changed`)
- Single-type vs. multi-type PR workflows
- Rules for updating accumulated unreleased notes

## Suggested Triggers

Add these to your `CLAUDE.md` or `AGENTS.md` to load skills automatically when relevant. Two ways to do it: load the `pony-skills` routing index with a single trigger that covers all of them, or add individual triggers for just the skills you want.

### pony-skills trigger

> **Load `pony-skills` at the start of Pony work**: At the start of work in a Pony project, load the `pony-skills` skill — a routing index that lists which `pony-*` skill to load for each task.

Prefer to pick individually? Add any of these instead:

### Pony build instructions

> **Read the Pony build instructions for builds and dependency changes.** When building a Pony project, changing its build or dependencies, or diagnosing stale Corral dependencies, read `references/build.md` in the installed `pony-skills` skill.

### pony-ref trigger

> **Load `pony-ref` proactively when working on Pony code**: Load it before writing, changing, reviewing, or documenting Pony code, and for questions about the language, runtime, testing, stdlib, or performance.

### pony-examples-readme trigger

> **Load `pony-examples-readme` when working on examples**: In a Pony project with an examples directory, load this skill when adding or changing a public API, or when adding, updating, or reorganizing examples or writing their README.

### pony-library-readme trigger

> **Load `pony-library-readme` for library READMEs**: Load it when writing or updating a `README.md` for a Pony library project.

### pony-release-notes trigger

> **Load `pony-release-notes` for release notes and CHANGELOG**: In a Pony project, load this skill when changing source code or dependencies, or when preparing a PR with user-facing changes.
