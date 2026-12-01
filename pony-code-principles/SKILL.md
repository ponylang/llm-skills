---
name: pony-code-principles
description: Engineering principles for choosing between designs, implementing them, and reviewing code in any language.
---

# Making engineering decisions

## Design priorities

When goals compete, apply these priorities in order. Follow the project's stated priorities and conventions where they differ.

1. **Correctness.** A design must produce the correct result for every case it claims to support. Discard an implementation that violates that contract.
2. **Performance.** Among correct designs, prefer the one that runs faster on the workload users care about. If a correct design slows that workload down, look for another correct design that avoids the cost.
3. **Simplicity.** Prefer an interface that is easy to use, even if it takes more work to implement. A measured performance gain that matters to users can justify some additional complexity.
4. **Consistency.** Follow an established pattern when the higher priorities permit. Depart from it when doing so makes the design simpler or improves performance.
5. **Completeness.** Cover additional cases when the higher priorities permit. Ship a useful, correct subset when waiting for every case would delay it. Document which cases it supports.

## Choosing between designs

Name the principle that favors your choice. Explain which difference between the alternatives matters under that principle. When several principles apply, name each one and link to its section. One link suffices for principles in the same section. Identify any principle an alternative would violate. When the principles permit either choice, describe the tradeoff.

If the choice depends on performance, measure both implementations on the same representative workload under comparable conditions. Prefer the faster implementation when the difference matters for that workload. If performance is similar and the designs are otherwise comparable, choose the one that is easier to maintain.

### Tradeoffs in code and APIs

- **API safety.** Fix an interface that invites misuse, even if the fix adds a parameter or an operation. Prefer a fix within the existing interface when it offers the same protection.
- **Concision.** Keep the code needed for correct behavior even when omitting it would make a function or its interface shorter.
- **Security.** Preserve validation at trust boundaries. If validation costs too much, improve how the code performs the check.
- **Type safety.** Where the language can enforce a constraint, use its types even when a less precise representation would be more convenient. A validated type can prevent callers from passing a raw string where an operation needs a checked value.

## Designing a feature

- **Make the interface predictable.** Give users one clear way to express an operation. A person should be able to tell what the system will do from what they wrote. If an interface infers the value of an input the caller may omit, let the caller supply it explicitly.
- **Prevent common mistakes.** Use the interface to rule out invalid combinations. For a language or configuration format, keep the grammar easy for people to read and tools to parse.
- **Define the behavior.** Specify what each implementation must do. Include a complex rule only when you can explain it in full in the user documentation.
- **Limit the cost to other users.** Check what people who never use the feature would have to learn, change, or pay in runtime cost.
- **Explain failures in the user's terms.** Identify the specific error. A command that rejects two conflicting options can name both options.

### Criteria for particular domains

Apply the criteria that fit the project's purpose and guarantees.

- **Languages and runtimes.** Check a feature against the language's guarantees. For example, Pony requires the compiler to know all the Pony code in a program at compile time. It rules out unchecked type assertions and invalid memory access. A program that compiles should run without crashing, although it can hang or give an unintended result.
- **Toolchains.** Check whether the toolchain supplies everything users need to configure and build a program. Keep typical build times reasonable within the project's correctness and runtime performance requirements.
- **Upgrades.** When the project's compatibility commitments permit a clean replacement, remove the broken interface and introduce its replacement in the same change. Provide a tool to migrate existing code where practical.
- **Hardware access.** Provide an efficient way to use the hardware. Keep hardware-specific details local to the code that needs them.
- **Interoperability.** When a project supports calls across a language boundary, define how callers pass values across it. Complex types may need an adapter.
- **Library ecosystems.** Consider how people write, distribute, and use libraries. When dependencies can require different versions of the same library, make the rules for using them together predictable. For a language project, consider whether library authors can use the language itself. For example, Pony contributors use Pony to implement the standard library.

## Implementing a design

### Prefer explicit over implicit

Name dependencies, pass them explicitly, and spell out conversions. Use a qualified name when it helps a reader see where a definition comes from. A few extra characters can save a reader a search for the convention that makes a call work.

### Make illegal states unrepresentable

Validate a value where you construct it. For complex input, give the raw data and the validated value separate types. Return either the validated value or an error. Restrict construction so callers can rely on the type. If the language cannot enforce the restriction, use a single construction function throughout the code.

### Treat errors as data

Give each layer a concrete error type with a case for each failure its callers need to handle. Return errors as values that callers can inspect. Wrap a lower-level error with the context of the operation that failed. Give each case a text description so callers can report the failure and trace it to its source.

### Define separate types for each data boundary

In an application with several data boundaries, give user input, database records, and API responses their own types. A database may assign an ID that a user cannot supply. Separate types let each boundary enforce its own rules.

### Default to immutability

When performance requires mutation, confine updates to the smallest possible scope. Callers should be able to use the result without accounting for those updates.

### Separate domain logic, orchestration, and presentation

In an application with these layers, keep domain rules independent of infrastructure. Orchestration combines those rules with operations such as reading from a database. Presentation adapts the result for a particular interface, such as a CLI.

### Design for changeability

Keep implementation details local so you can replace a component without changing its callers. Add an abstraction or extension point when you have a concrete use for it. A predicted change gives you too little information to design the interface it will need.

### Distinct semantics deserve distinct representations

Give values with different meanings or handling requirements distinct types. If callers need to know where a value came from to handle it correctly, put that distinction in the representation.

### It is easier to give than take away

Start a public API with the operations and parameters its callers need today. Leave out a callback or option until a caller has a use for it. Once callers depend on it, removing it breaks their code.

### Fix a defect where its rule belongs

Reproduce the symptom, trace it to its cause, and find every place the cause affects. Fix it once in the layer that owns the rule. Explain why the fix belongs there without referring to the bug report. A fix that relies on another layer's internal representation belongs in that layer. If a clean fix falls outside the scope of the change, describe what needs to change and stop.

### Share code that must change together

Share an implementation when two places enforce the same rule and must change together. Keep separate rules independent even when they produce the same result today.

## Further guidance

Read the [editing rules](references/change-discipline.md) when changing or reviewing code. Before writing or changing a code comment or docstring, also read `pony-comments` and `pony-prose`.

- [Qualified names, type parameters, and trait defaults](references/additional.md)
- [Deciding what belongs in a change](references/change-scope.md)
- [Sensitive data](references/sensitive-data.md)
