# Deciding what belongs in a change

When two parts of the code implement the same rule and must change together, share the implementation. When separate rules happen to produce the same behavior today and are likely to change independently, keep their implementations separate.

For workflows that select this reference, the following rule replaces “Don’t patch around architectural problems” in [the design principles](design.md). A bug report describes a symptom. Use `pony-debug` to find the cause and how far it reaches before deciding what to change. Fix the cause once, where it belongs. If a fix requires assumptions about another layer’s internal structure, it belongs in that layer. Cover each place the cause reaches and leave changes with a different justification out of the fix. You should be able to explain why the code belongs there without mentioning the ticket. If you cannot make a clean fix in any layer within scope, describe what would need to change and stop.
