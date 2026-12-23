[mach](../../README.md) / [cli](../README.md) / [report](README.md) / **dependency**

# mach.cli.report.dependency

how the dependency work of `mach dep` and `mach init` is shown through a command's report

Source: [`src/cli/report/dependency.mach`](../../../../src/cli/report/dependency.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.report`](../report.md), [`mach.package.report`](../../package/report.md).

| Functions | |
| :--- | :--- |
| [`dependency_report`](#dependency_report) | where a dependency command reports: results on standard output, notes and failures, the ones the command goes on past too, through the command's report, and each fetch on the live line and in the log |
| [`dependency_outcome`](#dependency_outcome) | show how a dependency command ended: its failure, then a note for each change it made before failing |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FETCH_LABEL` | `str` | `"fetch"` | what the dependency work calls a fetch from a remote, on the live line and in the log |

## Functions

### dependency_report

```mach
pub fun dependency_report(a: *std.allocator.Allocator, r: *mach.cli.report.Report) mach.package.report.Report
```

where a dependency command reports: results on standard output, notes and failures, the
ones the command goes on past too, through the command's report, and each fetch on the live
line and in the log

| Parameter | |
| :--- | :--- |
| `a` | owns the report's effect notes |
| `r` | the command's report, in the format `--report` selected |
| **returns** | the report, released with `report.dnit` |

### dependency_outcome

```mach
pub fun dependency_outcome(rep: *mach.package.report.Report, outcome: err[mach.base.fail.Fail]) i64
```

show how a dependency command ended: its failure, then a note for each change it made
before failing

| Parameter | |
| :--- | :--- |
| `rep` | the report the command used |
| `outcome` | how it ended |
| **returns** | exit.OK, or the code `exit.of` maps the failure to |

