[mach](../../README.md) / [cli](../README.md) / [report](README.md) / **column**

# mach.cli.report.column

the columns of a log line, which the live line and the readout's tables line up with

Source: [`src/cli/report/column.mach`](../../../../src/cli/report/column.mach)

| Functions | |
| :--- | :--- |
| [`stamp_w`](#stamp_w) | `[  0.07] `: a duration in seconds to two places, right-aligned in its brackets |
| [`right_w`](#right_w) | a cell right-aligned in its column |
| [`left_w`](#left_w) | a cell left-aligned in its column, padded to the width, so a line's last cell is not written by it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LABEL_W` | `usize` | `11` | the label column |
| `TIME_W` | `usize` | `6` | the time column |
| `STAMP_W` | `usize` | `9` | the stamp that leads a log line, which the live line leaves blank |
| `FACT_LEAD` | `usize` | `28` | the lead of a fact beneath a log line |

## Functions

### stamp_w

```mach
pub fun stamp_w(w: *std.io.writer.Writer, d: std.chrono.duration.Duration)
```

`[  0.07] `: a duration in seconds to two places, right-aligned in its brackets

| Parameter | |
| :--- | :--- |
| `w` | where it is written |
| `d` | the time since the command began |

### right_w

```mach
pub fun right_w(w: *std.io.writer.Writer, s: str, width: usize)
```

a cell right-aligned in its column

| Parameter | |
| :--- | :--- |
| `w` | where it is written |
| `s` | the cell's text, nil for spaces alone |
| `width` | the column's width |

### left_w

```mach
pub fun left_w(w: *std.io.writer.Writer, s: str, width: usize)
```

a cell left-aligned in its column, padded to the width, so a line's last cell is not written by it

| Parameter | |
| :--- | :--- |
| `w` | where it is written |
| `s` | the cell's text |
| `width` | the column's width |

