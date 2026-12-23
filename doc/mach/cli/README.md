[mach](../README.md) / **cli**

# mach.cli

the command line: arguments, one module per command under `cmd/`, and the rendering of
diagnostics and progress

| Module | |
| :--- | :--- |
| [`args`](args.md) | the flags commands share, the policy a line is held to, and a build's typed arguments |
| [`cmd`](cmd.md) | the table of commands and the dispatch that routes a `mach` invocation to one of them |
| [`diagnostic`](diagnostic.md) | a diagnostic written out: as text with its source snippets, or as a record |
| [`exit`](exit.md) | the exit codes of `mach`, and the code each failure and each build outcome maps to |
| [`pages`](pages.md) | the sections more than one command's page holds, each one record kind written one way: a manifest's targets as `project_target` records and dependencies as `dependency` records, each followed by an `override` record for a requirement it replaces |
| [`readout`](readout.md) | the renderer of a command's build and test events, by the readout contract (doc/language/readout.md) |
| [`report`](report.md) | how a command reports: the console its writes to both streams go through |
| [`rewrite`](rewrite.md) | the pass a command makes over source files, rewriting each into the text a transform makes of it: a project's own source tree, one named file, or a stream |
| [`ticker`](ticker.md) | a thread that calls back on a period, where the host has a thread to give |
| [`util`](util.md) | a command's project operand resolved to its root and manifest |

| Directory | |
| :--- | :--- |
| [`cmd/`](cmd/README.md) | the table of commands and the dispatch that routes a `mach` invocation to one of them |
| [`readout/`](readout/README.md) | the renderer of a command's build and test events, by the readout contract (doc/language/readout.md) |
| [`report/`](report/README.md) | how a command reports: the console its writes to both streams go through |
| [`ticker/`](ticker/README.md) | a thread that calls back on a period, where the host has a thread to give |

