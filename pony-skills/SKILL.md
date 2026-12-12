---
name: pony-skills
description: Routing index for the Pony skills — lists which pony-* skill to load for each task, and when. Load at the start of work in a Pony project.
disable-model-invocation: false
---

# Pony Skills

When a task matches a row, load the listed skill or read the linked reference.

| When | Load |
|---|---|
| Before writing, modifying, reviewing, or documenting Pony code, and for questions about capabilities, the type system, the runtime, testing, stdlib, or performance | `pony-ref` |
| Building a Pony project, changing its build or dependencies, or diagnosing stale Corral dependencies | [Building Pony projects](references/build.md) |
| Writing, changing, or reviewing a Pony test suite | [Pony test conventions](../pony-ref/references/tests.md) |
| Changing source code or dependencies, or preparing a PR with user-facing changes | `pony-release-notes` |
| Writing or updating a library's README | `pony-library-readme` |
| Adding or changing a public API in a project with an examples directory, adding, updating, or reorganizing examples, or writing or updating their README | `pony-examples-readme` |
