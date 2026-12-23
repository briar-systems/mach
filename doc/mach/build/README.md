[mach](../README.md) / **build**

# mach.build

running a build: the plan of units and phases, the engine, emission and link, the
steps a manifest declares, and tests

| Module | |
| :--- | :--- |
| [`declassified`](declassified.md) | the listing of a checked project's declassifications, which `mach check --declassified` prints: every `:>T` of the project's own source, read off the syntax and the types sema gave it, so it lists what the source states and never what lowering or an instance makes of it |
| [`destination`](destination.md) | what a cell's one output file, and a tree `mach clean` removes, may not stand on |
| [`emit`](emit.md) | writing a build's products: objects into `obj/`, the static archive and the linked image |
| [`engine`](engine.md) | the build engine, which runs a plan cell by cell through its phases |
| [`outcome`](outcome.md) | what a build produced: artifacts, test dispatchers, declassifications, worst severity |
| [`plan`](plan.md) | the build plan: the units a request selects, with every decision the engine executes |
| [`remarks`](remarks.md) | the remarks of a build that asks for mirl's report (`--passes`) as the build hands them on: each placed at the file, line and column of what it is about and of what stands against its missing fact, kept for the root project's own cells, once each in source order, and written to the remark file (`layout.remarks`) the language server reads |
| [`resource`](resource.md) | an executable's resources as a 32-bit resource file, the input mink builds a PE image's resource tree from: its icon's images and their group, its version information and its application manifest (Win32 RESOURCEHEADER, VS_VERSIONINFO, and the icon directory of an .ico file) |
| [`step`](step.md) | the build steps a manifest declares: each step's inputs are collected, its invocation expanded, its outputs staged and published, and its stamp kept, so a step runs again only when what it reads changed |
| [`testing`](testing.md) | a test build's tests: the run's selection and its dispatcher |

| Directory | |
| :--- | :--- |
| [`testing/`](testing/README.md) | a test build's tests: the run's selection and its dispatcher |

