[mach](../README.md) / [cli](README.md) / **readout**

# mach.cli.readout

the renderer of a command's build and test events, by the readout contract (doc/language/readout.md)

a `Readout` is the sink the engine and the test runner report to. each event is rendered as it
arrives, through the command's report: as text, or as the record the report's format writes.

Source: [`src/cli/readout.mach`](../../../src/cli/readout.mach)

Uses types from [`mach.cli.readout.state`](readout/state.md), [`mach.cli.report`](report.md).

| Functions | |
| :--- | :--- |
| [`readout_begin`](#readout_begin) | start rendering a command's events to r, at the level and quietness its command line set |
| [`readout_unit`](#readout_unit) | the unit a test run that follows belongs to, which its results name |
| [`readout_end`](#readout_end) | close a plan's rendering: the live line goes |

---

## Functions

### readout_begin

```mach
pub fun readout_begin(rd: *mach.cli.readout.state.Readout, r: *mach.cli.report.Report)
```

start rendering a command's events to r, at the level and quietness its command line set

| Parameter | |
| :--- | :--- |
| `rd` | the renderer, initialised in place since its sink points at it |
| `r` | the command's report |

### readout_unit

```mach
pub fun readout_unit(rd: *mach.cli.readout.state.Readout, artifact: str, target: str, profile: str)
```

the unit a test run that follows belongs to, which its results name

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |
| `artifact` | the tested artifact's name, borrowed with the two below until the run ends |
| `target` | the target's name |
| `profile` | the profile's name |

### readout_end

```mach
pub fun readout_end(rd: *mach.cli.readout.state.Readout)
```

close a plan's rendering: the live line goes

| Parameter | |
| :--- | :--- |
| `rd` | the renderer |

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `Readout` | `rec` | [`mach.cli.readout.state.Readout`](readout/state.md#readout) | every command's build and test events rendered the moment each arrives: the renderer of the readout contract (doc/language/readout.md) |

