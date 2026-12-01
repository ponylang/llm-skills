---
name: pony-skills
description: Routing index for the Pony skills — tells you which pony-* skill to load for each task, and when. Load at the start of work in a Pony project.
disable-model-invocation: false
---

# Pony Skills

When a task matches a row, load the listed skill or read the linked reference.

| When | Load |
|---|---|
| Designing, implementing, or reviewing code in a Pony project | `pony-code-principles` |
| Before writing, modifying, reviewing, or documenting Pony code, and for questions about capabilities, the type system, the runtime, testing, stdlib, or performance | `pony-ref` |
| Building a Pony project, changing its build or dependencies, or diagnosing stale Corral dependencies | [Building Pony projects](references/build.md) |
| Writing any prose that ships with the code — a comment, docstring, release note, README, `AGENTS.md`, issue, PR description, or commit message | `pony-prose` |
| Before writing or changing a comment or docstring | `pony-comments` |
| Before writing or changing a project's `AGENTS.md` or `CLAUDE.md` | `pony-agents-md` |
| Designing APIs, types, features, or system boundaries (not just implementing an existing design) | `pony-software-design` |
| Reviewing code, or before opening a PR | `pony-code-review` |
| Reviewing a documentation-only change | `pony-docs-review` |
| A problem you notice while working on something else — decide whether it belongs in your change, and if not, capture it and vet it before filing an issue | `pony-vet-suspected-issues` |
| Writing, changing, or reviewing a Pony test suite | [Pony test conventions](../pony-ref/references/tests.md) |
| Planning or writing tests, including regression tests, or assessing test quality | `pony-test-design` |
| Writing property-based or generative tests | `pony-pbt-patterns` |
| Before forming a hypothesis about a non-trivial bug | `pony-debug` |
| During planning to classify release-note eligibility, when changing source code or dependencies, or when preparing a PR with user-facing changes | `pony-release-notes` |
| Writing or updating a library's README | `pony-library-readme` |
| Planning a feature in a project with examples, adding, updating, or reorganizing examples, or writing or updating their README | `pony-examples-readme` |
| Running the ensemble workflow (on request) | `pony-ensemble` |
