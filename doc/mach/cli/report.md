[mach](../README.md) / [cli](README.md) / **report**

# mach.cli.report

how a command reports: the console its writes to both streams go through

a command's `Report` writes to stderr as human text or, under `--report json` or `--report lines`,
one record a line closed by a summary record. it counts what it reported, keeps the first refusal
it met, and shares the terminal with the live line, which every write erases before it.

Source: [`src/cli/report.mach`](../../../src/cli/report.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.build.plan`](../build/plan.md), [`mach.cli.report.path`](report/path.md), [`mach.cli.ticker`](ticker.md), [`mach.report.layout`](../report/layout.md), [`mach.report.page`](../report/page.md), [`mach.report.readout`](../report/readout.md), [`mach.report.record`](../report/record.md).

| Type | | |
| :--- | :--- | :--- |
| [`Format`](#format) | `def` | how a command reports to stderr: `--report human`, the default, or the records in one of their two encodings, `--report json` or `--report lines` |
| [`Report`](#report) | `rec` | how a command reports to stderr, and what it has reported |

| Functions | |
| :--- | :--- |
| [`format_named`](#format_named) | the format a `--report` value names |
| [`report_init`](#report_init) | start a report in place |
| [`report_level`](#report_level) | the readout level and quietness the command line asked for |
| [`report_rooted`](#report_rooted) | measure record paths from the project root `root`, as resolving a command's project does |
| [`report_dnit`](#report_dnit) | end the run: the live line goes, a refusal kept while it ran, such as a refused write to stdout, is reported, and a records report writes the summary record, the last line the command writes |
| [`is_records`](#is_records) | whether the report writes records rather than human text |
| [`enc`](#enc) | the encoding a records report writes |
| [`results_shown`](#results_shown) | whether a command's results are written |
| [`out`](#out) | where a command writes its output: stdout through the report, so a refused write fails the command as the system's |
| [`refused`](#refused) | keep a refusal met while writing, which fails the report at its close |
| [`report_paths`](#report_paths) | the base record paths are measured from, over the report's arena, both made on first use |
| [`record_file`](#record_file) | the path a record names a source file by, as every record of the report names one |
| [`record_open`](#record_open) | open a record of `kind` on a records report, for a command whose record is its own to lay out: it writes the fields through mach.report.record and closes it with `record.end` |
| [`micros`](#micros) | a duration as the integer microseconds a record carries |
| [`report_store`](#report_store) | render every diagnostic of a store through a command's report: as text, counted into the report's errors and warnings, or a record each under the records modes |
| [`count_record`](#count_record) | count a diagnostic written into the report's errors, warnings or notes |
| [`report_fail`](#report_fail) | report a carried failure as the diagnostic it reads as, in text or as a diagnostic record |
| [`report_failure`](#report_failure) | report_fail for a failure the caller holds in place |
| [`report_note`](#report_note) | report a note of kind `k`, which points at nothing: `note text` in human text, or a diagnostic record of note severity under the records modes |
| [`report_said`](#report_said) | report what a command did as a result in human text, and as the note record of kind `k` saying `text` under the records modes |
| [`report_removed`](#report_removed) | report a path a command removed: a `removed` record under the records modes, nothing in human text, where the command's result names it |
| [`removed_record`](#removed_record) | a `removed` record: a path a command removed, and for a unit's removal the artifact, target and profile whose output it was |
| [`report_built`](#report_built) | keep a unit's `built` line for the summary record |
| [`report_page`](#report_page) | write a page: for a person on stdout, or as its records on stderr |
| [`report_plan`](#report_plan) | write a build plan: for a person on stdout, or as its records on stderr |
| [`shown_path`](#shown_path) | a path as a result shows it |
| [`log_stage`](#log_stage) | a stage of a command that is not a build closed: under -v its log line, `[t] label  time  detail` |
| [`log_item`](#log_item) | one item of a stage finished: under -vv its line, `[t]   label  time  name` |
| [`log_lead`](#log_lead) | a log line's lead on the report's stream: the time since the command began, the label and the time, each in its column |
| [`owe_blank`](#owe_blank) | owe a blank line after a block: it is written before whatever is written next on either stream, and dropped when nothing is |
| [`live_begin`](#live_begin) | the live line shows the stage `label` running from now, on a terminal and without `--quiet` |
| [`live_reached`](#live_reached) | the running stage has come this far |
| [`live_end`](#live_end) | nothing runs now, and the live line goes |
| [`live_start`](#live_start) | start drawing the live line from the report's slot, on a thread of its own |
| [`live_stop`](#live_stop) | stop drawing the live line and erase it, nothing for a report that draws none |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FORMAT_HUMAN` | `Format` | `0` | text for a person |

## Types

### Format

```mach
pub def Format: u8
```

how a command reports to stderr: `--report human`, the default, or the records in one of
their two encodings, `--report json` or `--report lines`

### Report

```mach
pub rec Report {
    format:    Format;
    w:         std.io.writer.Writer;
    errors:    usize;
    warnings:  usize;
    notes:     usize;
    made:      bool;
    backing:   std.allocator.Allocator;
    ar:        std.allocator.arena.Arena;
    a:         std.allocator.Allocator;
    pb:        mach.cli.report.path.PathBase;
    built:     Vector[Built];
    sources:   *mach.base.source.SourceMap;
    refusal:   opt[mach.base.fail.Fail];
    out:       std.io.writer.Writer;
    origin:    mach.report.readout.Instant;
    level:     u8;
    quiet:     bool;
    lock:      std.sync.mutex.Mutex;
    err_bare:  bool;
    out_bare:  bool;
    out_tty:   bool;
    owed:      bool;
    live:      mach.report.readout.Live;
    drawing:   bool;
    ticker:    mach.cli.ticker.Ticker;
    width:     usize;
    shown:     [LIVE_LINE]u8;
    shown_len: usize;
}
```

how a command reports to stderr, and what it has reported. under the records modes every line it
writes is a record and `report_dnit` ends the run with the summary record, whose counts are the
severities of the records before it

| Field | Type | |
| :--- | :--- | :--- |
| `format` | `Format` | human text or one of the record encodings |
| `w` | `std.io.writer.Writer` | where the report is written, stderr |
| `errors` | `usize` | the errors written |
| `warnings` | `usize` | the warnings written |
| `notes` | `usize` | the note diagnostics written |
| `made` | `bool` | whether the arena and the path base in it have been made, which they are on first use |
| `backing` | `std.allocator.Allocator` | the page allocator under `ar` |
| `ar` | `std.allocator.arena.Arena` | the arena of the record paths, the `built` lines and what the readout holds |
| `a` | `std.allocator.Allocator` | the allocator over `ar` |
| `pb` | `mach.cli.report.path.PathBase` | the base record paths are measured from |
| `built` | `Vector[Built]` | under the records modes, each unit's `built` line, which the summary record carries |
| `sources` | `*mach.base.source.SourceMap` | the texts a failure's locations name, nil while the command holds none |
| `refusal` | `opt[mach.base.fail.Fail]` | the first refusal met while writing, which fails the report at its close |
| `out` | `std.io.writer.Writer` | stdout as the command writes it, its first refused write kept in `refusal` |
| `origin` | `mach.report.readout.Instant` | when the command began, which a log line's stamp and a run's time count from |
| `level` | `u8` | the readout level `-v` and `-vv` set |
| `quiet` | `bool` | `--quiet`, which leaves out the results |
| `lock` | `std.sync.mutex.Mutex` | serialises the writes to both streams and the drawer of the live line |
| `err_bare` | `bool` | whether the last byte written to stderr ended a line |
| `out_bare` | `bool` | whether the last byte written to stdout ended a line |
| `out_tty` | `bool` | whether stdout is a terminal, asked when the live line starts |
| `owed` | `bool` | whether a blank line is owed before the next write |
| `live` | `mach.report.readout.Live` | the slot the engine writes what is running into |
| `drawing` | `bool` | whether the drawer runs |
| `ticker` | `mach.cli.ticker.Ticker` | what the drawer runs on |
| `width` | `usize` | the terminal's width |
| `shown` | `[LIVE_LINE]u8` | the live line on screen |
| `shown_len` | `usize` | its length, 0 when none is shown |

## Functions

### format_named

```mach
pub fun format_named(name: str) opt[Format]
```

the format a `--report` value names

| Parameter | |
| :--- | :--- |
| `name` | the value |
| **returns** | the format, or none for a name outside `human`, `json` and `lines` |

### report_init

```mach
pub fun report_init(r: *Report, format: Format)
```

start a report in place. it holds its own arena, so it stays where it was made until `report_dnit`

| Parameter | |
| :--- | :--- |
| `r` | the report |
| `format` | the format the command writes |

### report_level

```mach
pub fun report_level(r: *Report, level: u8, quiet: bool)
```

the readout level and quietness the command line asked for

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `level` | LEVEL_RESULTS to LEVEL_ITEMS, as `-v` and `-vv` set it |
| `quiet` | `--quiet` |

### report_rooted

```mach
pub fun report_rooted(r: *Report, root: str)
```

measure record paths from the project root `root`, as resolving a command's project does.
the base keeps its own copy

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `root` | the project directory |

### report_dnit

```mach
pub fun report_dnit(r: *Report, code: i64) i64
```

end the run: the live line goes, a refusal kept while it ran, such as a refused write to stdout,
is reported, and a records report writes the summary record, the last line the command writes.
the report's arena is released either way. a command an interrupt stopped ends with the one line
report_interrupted writes instead

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `code` | the exit code the command returns |
| **returns** | the worse of code and the kept refusal's |

### is_records

```mach
pub fun is_records(r: *Report) bool
```

whether the report writes records rather than human text

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| **returns** | true for `--report json` and `--report lines` |

### enc

```mach
pub fun enc(r: *Report) mach.report.record.Encoding
```

the encoding a records report writes

| Parameter | |
| :--- | :--- |
| `r` | the command's report, one `is_records` holds of |
| **returns** | the encoding, as mach.report.record takes it |

### results_shown

```mach
pub fun results_shown(r: *Report) bool
```

whether a command's results are written

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| **returns** | true for human text without `--quiet` |

### out

```mach
pub fun out(r: *Report) *std.io.writer.Writer
```

where a command writes its output: stdout through the report, so a refused write fails the
command as the system's

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| **returns** | the writer, which lives as long as the report |

### refused

```mach
pub fun refused(r: *Report, f: mach.base.fail.Fail)
```

keep a refusal met while writing, which fails the report at its close. only the first is kept

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `f` | the refusal |

### report_paths

```mach
pub fun report_paths(r: *Report) *mach.cli.report.path.PathBase
```

the base record paths are measured from, over the report's arena, both made on first use

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| **returns** | the base, or nil, with the refusal kept, when the arena cannot be made. a record then names each file as it was given |

### record_file

```mach
pub fun record_file(r: *Report, p: str) str
```

the path a record names a source file by, as every record of the report names one

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `p` | the file, as the command spells it |
| **returns** | the path, in the report's arena or `p` itself |

### record_open

```mach
pub fun record_open(r: *Report, o: *mach.report.record.Record, kind: str)
```

open a record of `kind` on a records report, for a command whose record is its own to lay
out: it writes the fields through mach.report.record and closes it with `record.end`

| Parameter | |
| :--- | :--- |
| `r` | the command's report, one `is_records` holds of |
| `o` | the record, opened in place |
| `kind` | the record type |

### micros

```mach
pub fun micros(d: std.chrono.duration.Duration) i64
```

a duration as the integer microseconds a record carries

| Parameter | |
| :--- | :--- |
| `d` | the duration |
| **returns** | its whole microseconds |

### report_store

```mach
pub fun report_store(r: *Report, sources: *mach.base.source.SourceMap, list: *mach.base.diagnostic.DiagnosticStore)
```

render every diagnostic of a store through a command's report: as text, counted into the
report's errors and warnings, or a record each under the records modes

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `sources` | the SourceMap that locates each diagnostic |
| `list` | the diagnostics, in order |

### count_record

```mach
pub fun count_record(r: *Report, d: *mach.base.diagnostic.Diagnostic)
```

count a diagnostic written into the report's errors, warnings or notes. what an interrupt
silenced was not written, so it is not counted

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `d` | the diagnostic |

### report_fail

```mach
pub fun report_fail(r: *Report, f: mach.base.fail.Fail, origin: mach.base.diagnostic.Origin) i64
```

report a carried failure as the diagnostic it reads as, in text or as a diagnostic record. a
reported failure writes nothing, its diagnostics having been rendered already

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `f` | the failure |
| `origin` | the phase it is reported under, ORIGIN_NONE for the command line itself |
| **returns** | the exit code `exit.of` maps the failure to |

### report_failure

```mach
pub fun report_failure(r: *Report, f: *mach.base.fail.Fail, origin: mach.base.diagnostic.Origin) i64
```

report_fail for a failure the caller holds in place

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `f` | the failure |
| `origin` | the phase it is reported under, ORIGIN_NONE for the command line itself |
| **returns** | the exit code `exit.of` maps the failure to |

### report_note

```mach
pub fun report_note(r: *Report, k: mach.base.diagnostic.kind.Kind, text: str)
```

report a note of kind `k`, which points at nothing: `note text` in human text, or a
diagnostic record of note severity under the records modes

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `k` | the note's kind, a row of note level |
| `text` | what the note says |

### report_said

```mach
pub fun report_said(r: *Report, k: mach.base.diagnostic.kind.Kind, v: mach.report.layout.Verb, subject: str, fields: *mach.report.layout.Field, n: usize, detail: str, text: str)
```

report what a command did as a result in human text, and as the note record of kind `k`
saying `text` under the records modes

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `k` | the note's kind, a row of note level |
| `v` | the result's verb |
| `subject` | what it acted on |
| `fields` | the result's fields |
| `n` | how many there are |
| `detail` | a note after it, nil for none |
| `text` | the note record's message |

### report_removed

```mach
pub fun report_removed(r: *Report, path: str)
```

report a path a command removed: a `removed` record under the records modes, nothing in human
text, where the command's result names it

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `path` | the path, as the command spells it |

### removed_record

```mach
pub fun removed_record(r: *Report, path: str, unit: *mach.report.readout.Summary)
```

a `removed` record: a path a command removed, and for a unit's removal the artifact, target
and profile whose output it was

| Parameter | |
| :--- | :--- |
| `r` | the command's report, one `is_records` holds of |
| `path` | the path, as the command spells it |
| `unit` | the summary of the unit that removed it, nil for a removal of no unit |

### report_built

```mach
pub fun report_built(r: *Report, ev: *mach.report.readout.Summary)
```

keep a unit's `built` line for the summary record. its artifact and its output path are copied
into the report's arena, and a line the arena refuses is kept as the report's refusal

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the unit's summary, its output nil when it wrote none |

### report_page

```mach
pub fun report_page(r: *Report, p: *mach.report.page.Page) err[mach.base.fail.Fail]
```

write a page: for a person on stdout, or as its records on stderr

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `p` | the page |
| **returns** | the refusal of storage the page met while it was built, when it was, and then nothing of it is written |

### report_plan

```mach
pub fun report_plan(r: *Report, a: *std.allocator.Allocator, p: *mach.build.plan.BuildPlan, itn: *mach.base.intern.Interner) err[mach.base.fail.Fail]
```

write a build plan: for a person on stdout, or as its records on stderr

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `a` | what the plan's text is built in |
| `p` | the plan |
| `itn` | the interner its names are in |
| **returns** | the refusal the plan met while it was written |

### shown_path

```mach
pub fun shown_path(p: str) str
```

a path as a result shows it

| Parameter | |
| :--- | :--- |
| `p` | the path |
| **returns** | `p` past a leading `./` |

### log_stage

```mach
pub fun log_stage(r: *Report, label: str, d: std.chrono.duration.Duration, detail: str)
```

a stage of a command that is not a build closed: under -v its log line, `[t] label  time  detail`

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `label` | the stage, a word of at most LABEL_W bytes |
| `d` | the time it took |
| `detail` | what it did, as `2 files` |

### log_item

```mach
pub fun log_item(r: *Report, label: str, d: std.chrono.duration.Duration, name: str)
```

one item of a stage finished: under -vv its line, `[t]   label  time  name`

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `label` | the stage it belongs to |
| `d` | the time it took |
| `name` | what it was |

### log_lead

```mach
pub fun log_lead(r: *Report, item: bool, label: str, time: str)
```

a log line's lead on the report's stream: the time since the command began, the label and the
time, each in its column. what follows is the caller's

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `item` | whether the line is an item's, its label indented |
| `label` | what the line is of |
| `time` | the time it took as text, nil for none |

### owe_blank

```mach
pub fun owe_blank(r: *Report)
```

owe a blank line after a block: it is written before whatever is written next on either stream,
and dropped when nothing is

| Parameter | |
| :--- | :--- |
| `r` | the command's report |

### live_begin

```mach
pub fun live_begin(r: *Report, label: str)
```

the live line shows the stage `label` running from now, on a terminal and without `--quiet`

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `label` | the stage, which must outlive it |

### live_reached

```mach
pub fun live_reached(r: *Report, done: u32, total: u32, name: str)
```

the running stage has come this far

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `done` | how many it has done |
| `total` | how many it has to do, 0 for a stage that counts nothing |
| `name` | what it reached last |

### live_end

```mach
pub fun live_end(r: *Report)
```

nothing runs now, and the live line goes

| Parameter | |
| :--- | :--- |
| `r` | the command's report |

### live_start

```mach
pub fun live_start(r: *Report) bool
```

start drawing the live line from the report's slot, on a thread of its own. a report already
drawing goes on

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| **returns** | whether the live line is drawn, false where stderr is no terminal or the thread is refused |

### live_stop

```mach
pub fun live_stop(r: *Report)
```

stop drawing the live line and erase it, nothing for a report that draws none

| Parameter | |
| :--- | :--- |
| `r` | the command's report |

