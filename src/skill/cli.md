# Mach commands

```sh
mach check .                     # parse, resolve, type-check: the fast loop
mach build .                     # compile and link every selected cell
mach build . -t linux-aarch64 -p release
mach run . -- arg1 arg2          # run what build wrote. never builds
mach test . --filter is_leap
mach fmt .                       # canonical layout, no options. --check for CI
mach dep pull .                  # realize dep/ at its pins. build never fetches
mach check . --report lines      # one tab-separated record per diagnostic, for scripts
mach build tool.mach --source std=dep/std   # one file outside a project
```

A build never touches `dep/`: a missing dependency is refused naming `mach dep pull .`, and only `mach dep update` moves a pin. `mach run` after an edit runs the old binary until the next build. Flags of 6 (`--jobs`, `-O2`, `-g`) are refused naming their replacements (`--threads`, `-O`, `--debug`). Diagnostics carry a key such as `error[tag.payload_unguarded]` and a `@ file:line:col` position.
