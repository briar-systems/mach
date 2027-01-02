[mach](../README.md) / [build](README.md) / **remarks**

# mach.build.remarks

the remarks of a build that asks for mirl's report (`--passes`) as the build hands them on: each placed at the
file, line and column of what it is about and of what stands against its missing fact, kept for the root project's own cells, once each in source order,
and written to the remark file (`layout.remarks`) the language server reads.

the remark file is in the `lines` encoding of the report records (`mach.report.record`): a `source` record for
each file a remark names, its absolute `file` and the `sha256` of the text the build compiled, in lowercase hex,
then a `remark` record each, as `--report lines` writes it but with absolute paths. a reader shows a remark only on
a file whose text still hashes as the build's did, so a remark is never shown at a line an edit has moved

Source: [`src/build/remarks.mach`](../../../src/build/remarks.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.build.outcome`](outcome.md), [`mach.build.plan`](plan.md), [`mach.compile.project`](../compile/project.md), [`mach.report.record`](../report/record.md).

| Type | | |
| :--- | :--- | :--- |
| [`Entry`](#entry) | `rec` | one remark the remark file holds, as the language server shows it: views into the file's text |
| [`Source`](#source) | `rec` | one file the remark file names, and the hash of the text the build compiled of it |
| [`Read`](#read) | `rec` | what a remark file holds, as views into its text |

| Functions | |
| :--- | :--- |
| [`list`](#list) | the remarks the cell `unit` of `p` gave of the project's own modules, placed, recorded in `bo` |
| [`settle`](#settle) | put the remarks of `bo` in source order, by the place of what each is about, its kind, made before missed, and the place of what stands against it, and drop a remark two cells gave of one module |
| [`write`](#write) | write the remarks of `bo` to the remark file of the plan's project, replacing what an earlier build wrote there |
| [`fields`](#fields) | the fields of a `remark` record, after its schema and type, in the order the record page lists them, the file of what it is about named `at_file` and that of what stands against its missing fact `against_file` |
| [`read_dnit`](#read_dnit) | release what `read` made, the file's text staying the caller's |
| [`read`](#read-1) | read the records of a remark file's text, skipping a line of any other type or one that does not parse, as a newer compiler may add both |
| [`value_is`](#value_is) | whether the value `v`, escaped as the `lines` encoding writes it, reads as `s` |
| [`unescaped`](#unescaped) | `v`, a value as the `lines` encoding escapes it, with its escapes read, allocated through `a` |
| [`current`](#current) | whether the file the remark file's `src` names still holds the text the build compiled, by its hash |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `SOURCE` | `str` | `"source"` | the record type of a file a remark names |
| `REMARK` | `str` | `"remark"` | the record type of a remark |

## Types

### Entry

```mach
pub rec Entry {
    file:    View;
    line:    usize;
    column:  usize;
    byte:    usize;
    message: View;
    help:    View;
}
```

one remark the remark file holds, as the language server shows it: views into the file's text

| Field | Type | |
| :--- | :--- | :--- |
| `file` | `View` | the absolute path of the file the load is in |
| `line` | `usize` | the load's line, from 1 |
| `column` | `usize` | the load's column, from 1, in bytes |
| `byte` | `usize` | the load's byte offset, from 0 |
| `message` | `View` | what the remark says, escaped as the file holds it |
| `help` | `View` | the fix it names, escaped as the file holds it, empty where it names none |

### Source

```mach
pub rec Source {
    file:   View;
    sha256: View;
}
```

one file the remark file names, and the hash of the text the build compiled of it

### Read

```mach
pub rec Read {
    sources: std.collections.vector.Vector[Source];
    entries: std.collections.vector.Vector[Entry];
}
```

what a remark file holds, as views into its text

## Functions

### list

```mach
pub fun list(p: *mach.compile.project.Project, unit: *mach.build.plan.BuildUnit, bo: *mach.build.outcome.BuildOutcome) err[mach.base.fail.Fail]
```

the remarks the cell `unit` of `p` gave of the project's own modules, placed, recorded in `bo`. a dependency's
code, in its own cell or compiled into this one, records none, as it is not the build's to change

### settle

```mach
pub fun settle(bo: *mach.build.outcome.BuildOutcome)
```

put the remarks of `bo` in source order, by the place of what each is about, its kind, made before missed, and the
place of what stands against it, and drop a remark two cells gave of one module

### write

```mach
pub fun write(a: *std.allocator.Allocator, bp: *mach.build.plan.BuildPlan, bo: *mach.build.outcome.BuildOutcome) err[mach.base.fail.Fail]
```

write the remarks of `bo` to the remark file of the plan's project, replacing what an earlier build wrote there

| Parameter | |
| :--- | :--- |
| `a` | owns what the write allocates while it runs |
| `bp` | the plan the build ran |
| `bo` | the build's outcome, its remarks settled |
| **returns** | the failure to lay out or write the file |

### fields

```mach
pub fun fields(o: *mach.report.record.Record, r: *mach.build.outcome.Remark, at_file: str, against_file: str)
```

the fields of a `remark` record, after its schema and type, in the order the record page lists them, the file of
what it is about named `at_file` and that of what stands against its missing fact `against_file`

### read_dnit

```mach
pub fun read_dnit(r: *Read)
```

release what `read` made, the file's text staying the caller's

### read

```mach
pub fun read(a: *std.allocator.Allocator, text: View) res[Read, std.allocator.Error]
```

read the records of a remark file's text, skipping a line of any other type or one that does not parse, as a
newer compiler may add both

### value_is

```mach
pub fun value_is(v: View, s: str) bool
```

whether the value `v`, escaped as the `lines` encoding writes it, reads as `s`

### unescaped

```mach
pub fun unescaped(a: *std.allocator.Allocator, v: View) res[str, std.allocator.Error]
```

`v`, a value as the `lines` encoding escapes it, with its escapes read, allocated through `a`

### current

```mach
pub fun current(src: *Source, text: View) bool
```

whether the file the remark file's `src` names still holds the text the build compiled, by its hash

