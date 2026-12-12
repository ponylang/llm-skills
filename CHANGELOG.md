# Change Log

All notable changes to this project will be documented in this file. Entries
are grouped by date (UTC) with newest first.

## 2026-12-12

- ADDED: Add Antigravity CLI support to the installer ([PR #108](https://github.com/ponylang/llm-skills/pull/108))
- CHANGED: Remove general-purpose development process skills ([PR #105](https://github.com/ponylang/llm-skills/pull/105))

## 2026-12-04

- CHANGED: Insert manual CHANGELOG and release notes entries at the top ([PR #103](https://github.com/ponylang/llm-skills/pull/103))

## 2026-12-03

- CHANGED: Track conservative rejections of valid programs in pony-vet-suspected-issues ([PR #102](https://github.com/ponylang/llm-skills/pull/102))
- CHANGED: Lighten pony-debug for routine bugs and scope counterfactual checks in pony-test-design ([PR #101](https://github.com/ponylang/llm-skills/pull/101))
- CHANGED: Simplify vetting steps in pony-vet-suspected-issues ([PR #100](https://github.com/ponylang/llm-skills/pull/100))
- CHANGED: Slim code/docs review rosters and drop temp-file evidence plumbing ([PR #99](https://github.com/ponylang/llm-skills/pull/99))
- CHANGED: Simplify pony-software-design and pony-test-design ensembles and docs ([PR #98](https://github.com/ponylang/llm-skills/pull/98))
- CHANGED: Remove out-of-tree file move instruction from pony-agents-md ([PR #96](https://github.com/ponylang/llm-skills/pull/96))
- CHANGED: Remove pinned claude-opus-4-6 model from review and calibration skills ([PR #95](https://github.com/ponylang/llm-skills/pull/95))
- CHANGED: Scale full-mode re-reviews to fix size and defer retesting to loop end ([PR #94](https://github.com/ponylang/llm-skills/pull/94))
- CHANGED: Add Principles to lightweight review mode and widen lightweight triggers ([PR #93](https://github.com/ponylang/llm-skills/pull/93))

## 2026-12-01

- CHANGED: Apply engineering principles when choosing a design ([PR #91](https://github.com/ponylang/llm-skills/pull/91))

## 2026-11-29

- CHANGED: Keep settled wording when a code reviewer only prefers an earlier version ([PR #90](https://github.com/ponylang/llm-skills/pull/90))
- ADDED: Make contributor guidance available while writing Pony code ([PR #89](https://github.com/ponylang/llm-skills/pull/89))
- CHANGED: Install skills as independent copies ([PR #88](https://github.com/ponylang/llm-skills/pull/88))

## 2026-11-14

- FIXED: Remove stale PonyCheck gotcha from pony-ref ([PR #87](https://github.com/ponylang/llm-skills/pull/87))

## 2026-10-11

- ADDED: Add pony-agent-server awareness to pony-ref ([PR #86](https://github.com/ponylang/llm-skills/pull/86))

## 2026-10-09

- CHANGED: Strengthen evidence requirements in the debugging protocol ([PR #85](https://github.com/ponylang/llm-skills/pull/85))
- ADDED: Add hypothesis refinement and debugging logbook to pony-debug ([PR #84](https://github.com/ponylang/llm-skills/pull/84))
- CHANGED: Add invariant layer to pony-debug protocol ([PR #83](https://github.com/ponylang/llm-skills/pull/83))

## 2026-10-04

- ADDED: Add ponyc compiler flags guidance to pony-ref ([PR #81](https://github.com/ponylang/llm-skills/pull/81))

## 2026-10-03

- CHANGED: Explicitly prohibit section separator comments ([PR #80](https://github.com/ponylang/llm-skills/pull/80))

## 2026-09-27

- FIXED: Remove stale PonyCheck gotcha about missing F32/F64 generators ([PR #78](https://github.com/ponylang/llm-skills/pull/78))

## 2026-09-13

- CHANGED: Broaden pony-release-notes trigger to fire on any code or dependency change ([PR #76](https://github.com/ponylang/llm-skills/pull/76))

## 2026-09-09

- ADDED: Add portability evaluation persona to pony-test-design ([PR #75](https://github.com/ponylang/llm-skills/pull/75))

## 2026-09-04

- CHANGED: Update pony-ref for ponyc 0.70.0 steed model changes ([PR #74](https://github.com/ponylang/llm-skills/pull/74))

## 2026-08-27

- ADDED: Add anti-pattern: mirroring internal layout in test assertions ([PR #72](https://github.com/ponylang/llm-skills/pull/72))

## 2026-08-04

- CHANGED: Specify claude-opus-4-6 for writing subagents on Anthropic sessions ([PR #70](https://github.com/ponylang/llm-skills/pull/70))

## 2026-07-13

- ADDED: Reject formulaic docstring openers like "Names the..." ([PR #69](https://github.com/ponylang/llm-skills/pull/69))

## 2026-07-12

- ADDED: Point nondeterministic failures at scheduling, not logic ([PR #67](https://github.com/ponylang/llm-skills/pull/67))
- ADDED: Note that a tag reference doesn't keep an object's fields alive ([PR #66](https://github.com/ponylang/llm-skills/pull/66))
- ADDED: Add pony-agents-md, the rulebook for what belongs in AGENTS.md ([PR #64](https://github.com/ponylang/llm-skills/pull/64))
- CHANGED: Hold edits until an ensemble review round finishes ([PR #65](https://github.com/ponylang/llm-skills/pull/65))
- CHANGED: Treat prose findings as defects, not style suggestions ([PR #63](https://github.com/ponylang/llm-skills/pull/63))

## 2026-07-10

- CHANGED: Rescope what earns a comment to a durable fact, not a body description ([PR #62](https://github.com/ponylang/llm-skills/pull/62))
- ADDED: Add pony-prose, the rulebook for writing prose plainly ([PR #61](https://github.com/ponylang/llm-skills/pull/61))
- CHANGED: Scope a fix to the defect, not to the report ([PR #60](https://github.com/ponylang/llm-skills/pull/60))

## 2026-07-09

- ADDED: Add pony-comments, and make the editor review against it ([PR #59](https://github.com/ponylang/llm-skills/pull/59))
- CHANGED: Make code review comment editor more stringent ([PR #58](https://github.com/ponylang/llm-skills/pull/58))
- CHANGED: Remove the coupling documentation principle ([PR #57](https://github.com/ponylang/llm-skills/pull/57))

## 2026-07-04

- ADDED: Flag coupling comments that don't earn their keep in the code review editor persona ([PR #56](https://github.com/ponylang/llm-skills/pull/56))

## 2026-07-03

- ADDED: Flag invented jargon in the code review editor persona ([PR #55](https://github.com/ponylang/llm-skills/pull/55))

## 2026-06-30

- CHANGED: Added persona to lightweight code review ([PR #54](https://github.com/ponylang/llm-skills/pull/54))

## 2026-06-28

- ADDED: New pony-code-review editor persona ([PR #53](https://github.com/ponylang/llm-skills/pull/53))
- ADDED: Add pony-vet-suspected-issues skill ([PR #52](https://github.com/ponylang/llm-skills/pull/52))

## 2026-06-13

- CHANGED: Clarify literal-path requirement in pony-code-review tmp dir step ([PR #51](https://github.com/ponylang/llm-skills/pull/51))

## 2026-05-22

- ADDED: OpenAI Codex support ([PR #44](https://github.com/ponylang/llm-skills/pull/44))
- ADDED: PDF versions of the pony-ref reference papers ([PR #43](https://github.com/ponylang/llm-skills/pull/43))
- ADDED: Documentation review skill ([PR #41](https://github.com/ponylang/llm-skills/pull/41))

## 2026-05-21

- ADDED: Meta-skill that adds routing for agents to all the skills ([PR #40](https://github.com/ponylang/llm-skills/pull/40))
- FIXED: Improve software design skill performance ([PR #39](https://github.com/ponylang/llm-skills/pull/39))
- FIXED: Bundle pony-code-review's principles instead of reading global CLAUDE.md ([PR #36](https://github.com/ponylang/llm-skills/pull/36))

## 2026-05-20

- ADDED: Incorporate swarm testing techniques into property-based testing skill ([PR #35](https://github.com/ponylang/llm-skills/pull/35))

## 2026-04-07

- CHANGED: Design personas must explore before committing; orchestrator gates quality ([PR #31](https://github.com/ponylang/llm-skills/pull/31))
- FIXED: Skeptic should redirect when subtraction removes everything ([PR #30](https://github.com/ponylang/llm-skills/pull/30))

## 2026-04-04

- CHANGED: Remove pony-ffi-audit skill
- FIXED: Multi-type PR documentation in pony-release-notes ([PR #28](https://github.com/ponylang/llm-skills/pull/28))
- ADDED: pony-debug skill ([PR #21](https://github.com/ponylang/llm-skills/pull/21))
- ADDED: pony-ensemble skill ([PR #18](https://github.com/ponylang/llm-skills/pull/18))
- ADDED: pony-synthesize skill ([PR #18](https://github.com/ponylang/llm-skills/pull/18))
- ADDED: pony-software-design skill ([PR #18](https://github.com/ponylang/llm-skills/pull/18))
- ADDED: pony-test-design skill ([PR #18](https://github.com/ponylang/llm-skills/pull/18))
- ADDED: pony-code-review skill ([PR #18](https://github.com/ponylang/llm-skills/pull/18))
- ADDED: pony-pbt-patterns skill ([PR #18](https://github.com/ponylang/llm-skills/pull/18))

## 2026-04-02

- ADDED: pony-examples-readme skill ([PR #17](https://github.com/ponylang/llm-skills/pull/17))
- ADDED: pony-library-readme skill ([PR #17](https://github.com/ponylang/llm-skills/pull/17))
- ADDED: pony-release-notes skill ([PR #17](https://github.com/ponylang/llm-skills/pull/17))

## 2026-03-14

- FIXED: pony-ref incorrectly stated _method is type-private; it is package-private ([PR #13](https://github.com/ponylang/llm-skills/pull/13))
- FIXED: pony-ref incorrectly stated type aliases can't have docstrings ([PR #13](https://github.com/ponylang/llm-skills/pull/13))

## 2026-03-10

- ADDED: pony-ffi-audit skill ([PR #4](https://github.com/ponylang/llm-skills/pull/4))

## 2026-03-09

- ADDED: pony-ref skill ([PR #2](https://github.com/ponylang/llm-skills/pull/2))
