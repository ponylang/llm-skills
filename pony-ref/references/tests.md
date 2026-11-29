# Pony test conventions

Close TCP listeners and connections, dispose of timers, and release any other I/O resources the test creates. Live I/O can keep the runtime running after the last assertion.

Mark every test class, primitive, and actor with `\nodoc\` so it stays out of generated documentation. Put the annotation on the declaration line immediately after the keyword, as in `class \nodoc\ iso _TestList is UnitTest`, `primitive \nodoc\ _DummyRule`, and `actor \nodoc\ Main is TestList`. Keep test classes package-private with a leading underscore.

Use a single top-level `_test.pony` to run the project’s tests. Each subpackage with tests registers them in its own `_test.pony`. Its `Main is TestList` has both `new create(env: Env) => PonyTest(env, this)` for running the package directly and `new make() => None` for the parent runner. In the top-level runner, import each subpackage with an alias. In the top-level `tests(test: PonyTest)` method, call `tests(test)` on the instance returned by each subpackage’s `Main.make()`. For example, ponyc’s [stdlib runner](https://github.com/ponylang/ponyc/blob/main/packages/stdlib/_test.pony) imports `use collections = "collections"` and calls `collections.Main.make().tests(test)`.
