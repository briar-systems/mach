[mach](../README.md) / [cli](README.md) / **diagnostic**

# mach.cli.diagnostic

a diagnostic written out: as text with its source snippets, or as a record

both forms place a span through the source map as a `Frame`. a failure is written as the
diagnostic it reads as. nothing here counts what it writes or knows of a command's report, which
is mach.cli.report's.

Source: [`src/cli/diagnostic.mach`](../../../src/cli/diagnostic.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.diagnostic.annotation`](../base/diagnostic/annotation.md), [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.cli.report.path`](report/path.md), [`mach.report.record`](../report/record.md).

| Functions | |
| :--- | :--- |
| [`render`](#render) | one diagnostic as text: its headline, a snippet of its place and of each related one, then its notes |
| [`render_fail_w`](#render_fail_w) | a carried failure, rendered as the diagnostic it reads as: its headline, the snippet at its place and its related places |
| [`failure_view`](#failure_view) | the diagnostic a carried failure reads as: its kind, text and origin, at its place, naming its related places, its notes and its fix |
| [`render_fail`](#render_fail) | print a Fail to stderr as the diagnostic it reads as, and map it to an exit code a reported Fail prints nothing, its diagnostics having been rendered already |
| [`refuse`](#refuse) | render_fail for a failure built in place, which can point at no source |
| [`render_record`](#render_record) | one diagnostic as one record, members in the order the schema documents them |

---

## Functions

### render

```mach
pub fun render(out: *std.io.writer.Writer, sources: *mach.base.source.SourceMap, d: *mach.base.diagnostic.Diagnostic)
```

one diagnostic as text: its headline, a snippet of its place and of each related one, then its notes

| Parameter | |
| :--- | :--- |
| `out` | where it is written |
| `sources` | the source map its places are in, nil when it can point at none |
| `d` | the diagnostic |

### render_fail_w

```mach
pub fun render_fail_w(w: *std.io.writer.Writer, sources: *mach.base.source.SourceMap, f: *mach.base.fail.Fail) i64
```

a carried failure, rendered as the diagnostic it reads as: its headline, the snippet at its
place and its related places. a reported failure writes nothing, its diagnostics having been
rendered already

| Parameter | |
| :--- | :--- |
| `w` | where it is written |
| `sources` | the source map the failure's places are in, nil when it can point at none |
| `f` | the failure |
| **returns** | the exit code `exit.of` maps the failure to |

### failure_view

```mach
pub fun failure_view(f: *mach.base.fail.Fail, origin: mach.base.diagnostic.Origin, fix: *mach.base.diagnostic.annotation.Fix) mach.base.diagnostic.Diagnostic
```

the diagnostic a carried failure reads as: its kind, text and origin, at its place, naming its
related places, its notes and its fix. the view borrows them from the failure

| Parameter | |
| :--- | :--- |
| `f` | the failure |
| `origin` | the phase it is reported under |
| `fix` | storage for the failure's fix, which must outlive the view |
| **returns** | the diagnostic, which owns nothing |

### render_fail

```mach
pub fun render_fail(sources: *mach.base.source.SourceMap, f: *mach.base.fail.Fail) i64
```

print a Fail to stderr as the diagnostic it reads as, and map it to an exit code
a reported Fail prints nothing, its diagnostics having been rendered already

| Parameter | |
| :--- | :--- |
| `sources` | the source map the failure's places are in, nil when it can point at none |
| `f` | the Fail |
| **returns** | the exit code `exit.of` maps the failure to |

### refuse

```mach
pub fun refuse(f: mach.base.fail.Fail) i64
```

render_fail for a failure built in place, which can point at no source

| Parameter | |
| :--- | :--- |
| `f` | the Fail |
| **returns** | the exit code `exit.of` maps the failure to |

### render_record

```mach
pub fun render_record(w: *std.io.writer.Writer, e: mach.report.record.Encoding, sources: *mach.base.source.SourceMap, pb: *mach.cli.report.path.PathBase, d: *mach.base.diagnostic.Diagnostic)
```

one diagnostic as one record, members in the order the schema documents them

| Parameter | |
| :--- | :--- |
| `w` | where it is written |
| `e` | how the record is laid out |
| `sources` | the source map its places are in, nil when it can point at none |
| `pb` | what the paths it names are measured from, nil to name each as it was given |
| `d` | the diagnostic |

