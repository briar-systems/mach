[mach](../../README.md) / [cli](../README.md) / **report**

# mach.cli.report

how a command reports: the console its writes to both streams go through

a command's `Report` writes to stderr as human text or, under `--report json` or `--report lines`,
one record a line closed by a summary record. it counts what it reported, keeps the first refusal
it met, and shares the terminal with the live line, which every write erases before it.

The directory's root module is [`mach.cli.report`](../report.md).

| Module | |
| :--- | :--- |
| [`column`](column.md) | the columns of a log line, which the live line and the readout's tables line up with |
| [`dependency`](dependency.md) | how the dependency work of `mach dep` and `mach init` is shown through a command's report |
| [`path`](path.md) | the path a record names a file by: relative to the project root inside it, absolute outside it |

