[mach](../../README.md) / [cli](../README.md) / [readout](README.md) / **unit**

# mach.cli.readout.unit

a build unit's events as text: its log lines, items, facts and diagnostics, and its result

Source: [`src/cli/readout/unit.mach`](../../../../src/cli/readout/unit.mach)

Uses types from [`mach.cli.readout.state`](state.md), [`mach.report.readout`](../../report/readout.md).

| Functions | |
| :--- | :--- |
| [`phase_shown`](#phase_shown) | a phase row closed: its time joins the recap, and a phase with a row of its own gets its log line under -v, one that processed nothing only where its detail says so |
| [`item_shown`](#item_shown) | an item: under -vv a phase with a row of its own shows it as its own line |
| [`tally_held`](#tally_held) | a counter's value: the unit's total, held for the code and memory lines, or one module's, held for the counter table under -vv |
| [`fact_w`](#fact_w) | one of the target's facts beneath its log line: its key in a column, then its value |
| [`growth_w`](#growth_w) | a growing cycle of instances as it expands, written at once so a runaway expansion shows while it runs |
| [`reported_shown`](#reported_shown) | a diagnostic, rendered the moment the unit settled it, a blank line owed after it |
| [`failure_shown`](#failure_shown) | a failure that reached no store, rendered as the diagnostic it reads as |
| [`summary_shown`](#summary_shown) | a unit's close: under -vv its recap, then its result |

---

## Functions

### phase_shown

```mach
pub fun phase_shown(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.PhaseEnd)
```

a phase row closed: its time joins the recap, and a phase with a row of its own gets its log
line under -v, one that processed nothing only where its detail says so

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the phase's close |

### item_shown

```mach
pub fun item_shown(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.Item)
```

an item: under -vv a phase with a row of its own shows it as its own line. a part of codegen
adds its time to its module's, and the module's write, its last part, shows the module's codegen
time on one line

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the item |

### tally_held

```mach
pub fun tally_held(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.Tally)
```

a counter's value: the unit's total, held for the code and memory lines, or one module's, held
for the counter table under -vv

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the counter's value |

### fact_w

```mach
pub fun fact_w(w: *std.io.writer.Writer, key: str, value: str)
```

one of the target's facts beneath its log line: its key in a column, then its value

| Parameter | |
| :--- | :--- |
| `w` | where the line is written |
| `key` | the fact's key |
| `value` | its value |

### growth_w

```mach
pub fun growth_w(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.Growth)
```

a growing cycle of instances as it expands, written at once so a runaway expansion shows
while it runs

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the cycle, as it stands now |

### reported_shown

```mach
pub fun reported_shown(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.Reported)
```

a diagnostic, rendered the moment the unit settled it, a blank line owed after it

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the diagnostic and the source map its places are in |

### failure_shown

```mach
pub fun failure_shown(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.Failure)
```

a failure that reached no store, rendered as the diagnostic it reads as

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the failure and the phase it is reported under |

### summary_shown

```mach
pub fun summary_shown(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.Summary)
```

a unit's close: under -vv its recap, then its result. a test build's dispatcher has none,
the run that follows closing it

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the unit's summary |

