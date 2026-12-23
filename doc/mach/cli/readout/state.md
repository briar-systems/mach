[mach](../../README.md) / [cli](../README.md) / [readout](README.md) / **state**

# mach.cli.readout.state

what the readout holds between events: the unit it renders, its recap rows, its modules and its tests

Source: [`src/cli/readout/state.mach`](../../../../src/cli/readout/state.mach)

Uses types from [`mach.cli.report`](../report.md), [`mach.report.readout`](../../report/readout.md).

| Type | | |
| :--- | :--- | :--- |
| [`Readout`](#readout) | `rec` | every command's build and test events rendered the moment each arrives: the renderer of the readout contract (doc/language/readout.md) |
| [`Row`](#row) | `rec` | one recap row, gathered over every close of its phase |
| [`ModuleRow`](#modulerow) | `rec` | one module under -vv |

| Functions | |
| :--- | :--- |
| [`unit_reset`](#unit_reset) | forget what the last unit held |
| [`held_alloc`](#held_alloc) | the arena the renderer keeps what it holds in, the report's, armed on first use |
| [`log_head`](#log_head) | a log line's lead on the report's stream, as `log_lead` writes it |

---

## Types

### Readout

```mach
pub rec Readout {
    sink:     mach.report.readout.Sink;
    r:        *mach.cli.report.Report;
    quiet:    bool;
    unit:     mach.report.readout.Unit;
    errors:   u32;
    warnings: u32;
    rows:     [readout.PHASE_COUNT]Row;
    a:        *std.allocator.Allocator;
    modules:  Vector[ModuleRow];
    last:     usize;
    counts:   [readout.COUNTER_COUNT]u64;
    held:     [readout.COUNTER_COUNT]bool;
    run:      *mach.report.readout.TestResult;
    count:    u32;
    finished: u32;
}
```

every command's build and test events rendered the moment each arrives: the renderer of the
readout contract (doc/language/readout.md). results go to stdout, the same at every level. log
lines, items, facts and diagnostics go to stderr as they happen, and a terminal shows the live
line beneath them. the records modes write each diagnostic and failure as a record, and under -v
each unit, phase row, item, fact and counter

| Field | Type | |
| :--- | :--- | :--- |
| `sink` | `mach.report.readout.Sink` | what the engine and the test runner are given. its ctx is this record, which must not move |
| `r` | `*mach.cli.report.Report` | the command's report |
| `quiet` | `bool` | `--quiet`, which leaves out the results |
| `unit` | `mach.report.readout.Unit` | the unit the events now arriving belong to |
| `errors` | `u32` | the errors the unit reported |
| `warnings` | `u32` | the warnings the unit reported |
| `rows` | `[readout.PHASE_COUNT]Row` | the unit's recap, by phase |
| `a` | `*std.allocator.Allocator` | the arena what is held lives in, nil until something is |
| `modules` | `Vector[ModuleRow]` | each module's codegen times and counters under -vv |
| `last` | `usize` | the index in `modules` of the last one met |
| `counts` | `[readout.COUNTER_COUNT]u64` | the unit's counter totals |
| `held` | `[readout.COUNTER_COUNT]bool` | the counters whose total has arrived |
| `run` | `*mach.report.readout.TestResult` | the running test run's results, from its run_start to its run_end |
| `count` | `u32` | how many results `run` has |
| `finished` | `u32` | how many of them have finished |

### Row

```mach
pub rec Row {
    seen:            bool;
    count:           u32;
    elapsed:         std.chrono.duration.Duration;
    threads:         u32;
    slowest:         str;
    slowest_elapsed: std.chrono.duration.Duration;
}
```

one recap row, gathered over every close of its phase

| Field | Type | |
| :--- | :--- | :--- |
| `seen` | `bool` | whether the phase closed at all |
| `count` | `u32` | how many it processed |
| `elapsed` | `std.chrono.duration.Duration` | the time it took |
| `threads` | `u32` | the most threads its time is summed over |
| `slowest` | `str` | its slowest item, nil for none |
| `slowest_elapsed` | `std.chrono.duration.Duration` | the time that item took |

### ModuleRow

```mach
pub rec ModuleRow {
    name:   str;
    times:  [readout.PHASE_COUNT]std.chrono.duration.Duration;
    values: [readout.COUNTER_COUNT]u64;
    has:    [readout.COUNTER_COUNT]bool;
}
```

one module under -vv

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the module |
| `times` | `[readout.PHASE_COUNT]std.chrono.duration.Duration` | the time each part of its codegen took, by phase |
| `values` | `[readout.COUNTER_COUNT]u64` | its counters |
| `has` | `[readout.COUNTER_COUNT]bool` | the counters it posted |

## Functions

### unit_reset

```mach
pub fun unit_reset(rd: *Readout)
```

forget what the last unit held

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |

### held_alloc

```mach
pub fun held_alloc(rd: *Readout) *std.allocator.Allocator
```

the arena the renderer keeps what it holds in, the report's, armed on first use

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| **returns** | the arena, or nil, with the refusal kept by the report, when it cannot be made |

### log_head

```mach
pub fun log_head(rd: *Readout, item: bool, label: str, time: str)
```

a log line's lead on the report's stream, as `log_lead` writes it

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `item` | whether the line is an item's, its label indented |
| `label` | what the line is of |
| `time` | the time it took as text, nil for none |

