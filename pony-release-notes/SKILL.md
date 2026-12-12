---
name: pony-release-notes
description: In a Pony project, load this skill when changing source code or dependencies, or when preparing a PR with user-facing changes.
disable-model-invocation: false
---

# Pony Release Notes & CHANGELOG

## Eligibility

Classify each change by what a user will experience. Internal changes such as CI updates and refactoring with no functional difference need no release note. Classify each user-facing change as Fixed, Added, or Changed. If the project’s `VERSION` is `0.0.0`, the project has not been released yet and needs no release note. For a released project, follow its release process and the mechanics below.

## Writing Style

**Write release notes for end users, not developers**: Release notes describe user-visible changes only. Omit implementation details (internal refactoring, which functions changed, how the fix works). Focus on what the user experienced before, what they experience now, and why it matters. When introducing new API surface, include a short code example. A concise usage snippet communicates more than descriptive text. Changes that are only relevant to maintainers (internal documentation, code comments, refactoring with no user-visible effect) don't get release notes at all.

**Dependency bugs are your bugs**: When a dependency upgrade includes a bug fix, write the release note as if the bug were in your project. The user doesn't care which layer caused it; they care that the library they use had a problem and now it doesn't. Don't mention the dependency name, don't say "upgrades X to Y," don't write "the underlying Z library." Just describe the problem and that it's fixed.

**Dependency upgrades can include multiple change types**: A single dependency upgrade can include new features (added), bug fixes (fixed), and breaking changes (changed). Evaluate each user-visible consequence independently rather than treating the upgrade as one item. A dependency bump with two bug fixes and a new feature needs three release note entries, not one.

**Breaking changes need before/after examples**: When a release note describes a breaking change, include before/after code snippets showing what users need to change. This lets users quickly see the migration path without reading the full description.

**Code examples should show contrast, not compressed workflows**: When a release note example shows an alternative way to do X, show the two approaches to the same operation side by side. Don't compress a full end-to-end workflow into a tiny snippet with `// ...` placeholders; a compressed snippet loses clarity.

**One paragraph per line**: Each prose paragraph in a release note should be a single line (no hard wraps). Code blocks are exempt and follow their natural formatting. This matches how the CI tooling aggregates release notes.

## Mechanics

**Three types of user-facing changes**: Fixed (bug fixes), Added (new features), Changed (breaking changes or conceptual changes). For single-type PRs, CI automation adds the CHANGELOG entry; do NOT edit `CHANGELOG.md` manually. After opening the PR, apply the corresponding label so CI adds the entry to the matching CHANGELOG section: `changelog - fixed`, `changelog - added`, or `changelog - changed`.

**How to add release notes in Pony projects**: Create a `.md` file in the `.release-notes/` directory with any unique, descriptive name (e.g., `remove-command.md`). Format: `## Title` followed by an end-user description. When using changelog labels, do NOT add new release notes directly to `.release-notes/next-release.md`; CI appends the individual files into `.release-notes/next-release.md` when the PR merges. (Manually-handled multi-type PRs and breaking-change updates to earlier unreleased entries are covered below.) Include the `.release-notes/*.md` file in the PR for the change.

**PR title must match release note title when using changelog labels**: When using a changelog label, the automation uses the PR title as the CHANGELOG entry. The release note heading (the `## Title` line) and the PR title must be the same text, so users see a consistent name in the CHANGELOG and the release notes.

**Multi-type PRs**: When a PR spans multiple types (e.g., both Added and Changed), you can apply multiple changelog labels. The automation will create entries in each relevant CHANGELOG section, but all entries will use the PR title as the description. If the PR title works as a description for all change types, multiple labels are fine. If each change type needs its own description, handle it manually instead:
1. Open the PR first to get a PR number.
2. Update `CHANGELOG.md` directly. Insert each new line at the top of its section under `[unreleased]` to avoid merge conflicts, because CI appends automated entries at the bottom. Each line should be the best short description for that specific change (not necessarily the PR title), formatted as `- Description ([PR #N](url))`. A single PR can have multiple entries in the same section (e.g., multiple Changed lines) if there are multiple distinct breaking changes.
3. Add the release notes directly to `.release-notes/next-release.md`, with one `## Title` section per change type. Insert the new sections at the top of the file to avoid merge conflicts, because CI appends automated release notes at the bottom.
4. Do NOT create an individual `.release-notes/*.md` file for manually-handled multi-type PRs.
5. Do NOT apply a `changelog` label. Labels and manual `CHANGELOG.md`/`.release-notes/next-release.md` edits are mutually exclusive.

**Update existing unreleased notes for breaking changes**: When you change an API added in an earlier unreleased PR, check `.release-notes/next-release.md` for code examples or descriptions that reference the old API. Accumulated unreleased notes go stale when you break an API added in an earlier unreleased PR.

**Omit never-released features entirely**: If a feature was introduced and removed between releases (never shipped to users), it should not appear in release notes or CHANGELOG at all. Users never saw it, so documenting its addition or removal is meaningless. Describe the net change from the last release to the current state.

**Only make factual changes to existing entries**: When updating accumulated unreleased notes, only change content that is factually wrong (stale API references, incorrect descriptions). Do not make grammar, formatting, or stylistic edits to entries from earlier PRs.
