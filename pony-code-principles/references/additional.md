# Qualified names, type parameters, and trait defaults

1. **Prefer qualified/namespaced references**: Even when the language lets you import names unqualified, prefer namespaced references (e.g., `Module.foo` over `foo`). The cost of a few extra characters is outweighed by the clarity of knowing where something comes from and avoiding name collisions as the code grows.

2. **Type parameters in field types are not phantom**: When a type parameter appears only in stored field types (not in method signatures), it is still carrying type information through the pipeline. "Not mentioned in method bodies" does not mean "not needed." Before proposing to remove a type parameter, trace it to its terminal use — if it reaches a concrete type that depends on it, removing it loses compile-time guarantees.

3. **Trait/interface defaults only for universal invariants**: A default implementation should express behavior that's correct for every inheritor. If the correct behavior depends on which concrete type is implementing, make the method abstract at that level and push defaults down to intermediate traits or concrete types where a universal invariant actually holds. Changing the default and overriding it in selected implementations hides which behavior each type requires. Applies to any language with trait/interface/mixin defaults.
