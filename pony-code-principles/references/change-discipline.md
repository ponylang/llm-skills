# Code change discipline

**Evaluate copied patterns, don't cargo-cult them**: When reusing a pattern from existing code, copy the *intent*, not the *incidental choices*. Ask: "Does the new usage actually need each piece of this?" Strip it down to what's required, then add back only what's justified. Conventions (legal headers, naming schemes, file organization) should be followed for consistency. Technical patterns (error handling, data structures) should be evaluated on merit. The presence of a pattern across *all* files suggests convention.

**Don't split lines unnecessarily**: Only break a line when it exceeds the project's line limit (typically 80 columns). Splitting lines that fit makes code harder to scan. This applies equally to code, docstrings, and comments — use the available width, don't wrap at 50 columns when 80 is the limit. The 80-column rule applies to code, not prose — markdown files should flow naturally, breaking only on paragraph boundaries.

**Consistency across repetitive structure**: When code implements the same pattern across multiple variants (type families, format handlers, similar APIs), quality tends to taper — the first variant gets careful attention, later ones get less. When writing, check that the last variant got the same rigor as the first. This especially applies to tests: if the first type family has boundary tests at every transition point, every other type family should too. When reviewing, compare thoroughness across variants; inconsistency is a smell.

**Document public API elements**: Every public-facing API element (primitives, classes, actors, traits, interfaces, and their public methods) should have a docstring. This is part of "done" — don't wait for a reviewer to ask. Internal/private elements don't need docstrings unless the logic is non-obvious.

**Fix what your change makes stale**: When a change invalidates something elsewhere — a comment, a docstring, a test description, documentation, a configuration reference — fix it in the same PR. Stale artifacts left behind are bugs in the making, and "I didn't modify that line" isn't an excuse when your change is what made it wrong.

**Bulk renaming: verify substring safety before a global replace**: Check whether the target string appears as a substring of other identifiers in the file (e.g., `JsonConverter` inside `RepositoryJsonConverter`). Use contextual patterns that include surrounding syntax so the match is unambiguous. Only use a global replace for identifiers that don't appear as substrings of any other name in scope.
