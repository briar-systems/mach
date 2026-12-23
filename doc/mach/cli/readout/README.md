[mach](../../README.md) / [cli](../README.md) / **readout**

# mach.cli.readout

the renderer of a command's build and test events, by the readout contract (doc/language/readout.md)

a `Readout` is the sink the engine and the test runner report to. each event is rendered as it
arrives, through the command's report: as text, or as the record the report's format writes.

The directory's root module is [`mach.cli.readout`](../readout.md).

| Module | |
| :--- | :--- |
| [`recap`](recap.md) | the tables a unit closes with under -vv: its stages, its code and memory, and its modules |
| [`records`](records.md) | a build unit's events as records |
| [`state`](state.md) | what the readout holds between events: the unit it renders, its recap rows, its modules and its tests |
| [`tests`](tests.md) | a test run shown: its results as text, and its tests as records |
| [`unit`](unit.md) | a build unit's events as text: its log lines, items, facts and diagnostics, and its result |

