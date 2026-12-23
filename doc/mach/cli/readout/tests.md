[mach](../../README.md) / [cli](../README.md) / [readout](README.md) / **tests**

# mach.cli.readout.tests

a test run shown: its results as text, and its tests as records

Source: [`src/cli/readout/tests.mach`](../../../../src/cli/readout/tests.mach)

Uses types from [`mach.cli.readout.state`](state.md), [`mach.cli.report`](../report.md), [`mach.report.readout`](../../report/readout.md), [`mach.report.testrun`](../../report/testrun.md).

| Functions | |
| :--- | :--- |
| [`run_begin`](#run_begin) | a test run starts, and the live line shows it |
| [`test_shown`](#test_shown) | a finished test, in the order the tests finish: under -vv its own line, a failure as its diagnostic at once, and its module's line once every test of the module has finished, so a slow test holds back only its own module |
| [`run_close`](#run_close) | the run's close: the live line goes, under -v its log line, then its result: passed or failed with its target, the count, how many failed, timed out and were skipped, and the time since the command began |
| [`run_start_record`](#run_start_record) | a run's opening record, with how many tests it has |
| [`run_end_record`](#run_end_record) | a run's closing record: its counts by outcome and by the kind of failure, and its time |
| [`report_test`](#report_test) | one finished test's record, nothing in human text, where the readout shows it |
| [`report_case`](#report_case) | one collected test's record, as `mach test --list` lists it, nothing in human text |
| [`report_skip`](#report_skip) | the record of a target and profile whose tests were built and not run, nothing in human text |

---

## Functions

### run_begin

```mach
pub fun run_begin(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.RunStart)
```

a test run starts, and the live line shows it

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the run, whose results stay in place until its run_end |

### test_shown

```mach
pub fun test_shown(rd: *mach.cli.readout.state.Readout, at: u32)
```

a finished test, in the order the tests finish: under -vv its own line, a failure as its
diagnostic at once, and its module's line once every test of the module has finished, so a
slow test holds back only its own module

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `at` | the test's index in the run |

### run_close

```mach
pub fun run_close(rd: *mach.cli.readout.state.Readout, ev: *mach.report.readout.RunEnd)
```

the run's close: the live line goes, under -v its log line, then its result: passed or failed
with its target, the count, how many failed, timed out and were skipped, and the time since
the command began

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `ev` | the run's close |

### run_start_record

```mach
pub fun run_start_record(r: *mach.cli.report.Report, ev: *mach.report.readout.RunStart)
```

a run's opening record, with how many tests it has

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the run |

### run_end_record

```mach
pub fun run_end_record(r: *mach.cli.report.Report, ev: *mach.report.readout.RunEnd)
```

a run's closing record: its counts by outcome and by the kind of failure, and its time

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the run's close |

### report_test

```mach
pub fun report_test(r: *mach.cli.report.Report, t: *mach.report.readout.TestResult)
```

one finished test's record, nothing in human text, where the readout shows it

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `t` | the finished test |

### report_case

```mach
pub fun report_case(r: *mach.cli.report.Report, art: *mach.report.testrun.TestArtifact)
```

one collected test's record, as `mach test --list` lists it, nothing in human text

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `art` | the test |

### report_skip

```mach
pub fun report_skip(r: *mach.cli.report.Report, target: str, profile: str, reason: str)
```

the record of a target and profile whose tests were built and not run, nothing in human text

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `target` | the declared target name |
| `profile` | the profile name |
| `reason` | why its tests did not run |

