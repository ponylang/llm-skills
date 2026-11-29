# Building Pony projects

Follow the project’s build instructions. For ponyc, use the CMake presets in its `BUILD.md`. In other Pony projects with a Makefile, build through `make`. The Makefile may fetch dependencies with Corral before invoking the compiler. Check its targets. Common ones are `make` to build and test, `make test` to run tests, `make lint` to run pony-lint, and `make clean` to remove build products.

If a dependency upgrade removed source files and compiler errors still mention the old API, check for stale files in `_corral/`. A new `corral fetch` can leave them in place. Use the project’s dependency cleanup target before rebuilding, typically `make clean` in projects where it runs `corral clean`.
