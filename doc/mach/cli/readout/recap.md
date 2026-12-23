[mach](../../README.md) / [cli](../README.md) / [readout](README.md) / **recap**

# mach.cli.readout.recap

the tables a unit closes with under -vv: its stages, its code and memory, and its modules

Source: [`src/cli/readout/recap.mach`](../../../../src/cli/readout/recap.mach)

Uses types from [`mach.cli.readout.state`](state.md), [`mach.report.readout`](../../report/readout.md).

| Functions | |
| :--- | :--- |
| [`recap_w`](#recap_w) | the unit's recap under -vv, each block after a blank line: a row a phase with its count, time and bar, the parts of a phase indented beneath it, with `other`, `total` and the legend of the summed mark, then the code and memory lines, each module's codegen times and each module's counters |

---

## Functions

### recap_w

```mach
pub fun recap_w(rd: *mach.cli.readout.state.Readout, w: *std.io.writer.Writer, sum: *mach.report.readout.Summary)
```

the unit's recap under -vv, each block after a blank line: a row a phase with its count, time
and bar, the parts of a phase indented beneath it, with `other`, `total` and the legend of the
summed mark, then the code and memory lines, each module's codegen times and each module's counters

| Parameter | |
| :--- | :--- |
| `rd` | the renderer, holding the unit's rows, modules and counters |
| `w` | where the recap is written |
| `sum` | the unit's summary, for its `other` and `total` times |

