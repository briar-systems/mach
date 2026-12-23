[mach](../../README.md) / [cli](../README.md) / [readout](README.md) / **records**

# mach.cli.readout.records

a build unit's events as records

Source: [`src/cli/readout/records.mach`](../../../../src/cli/readout/records.mach)

Uses types from [`mach.cli.report`](../report.md), [`mach.report.readout`](../../report/readout.md).

| Functions | |
| :--- | :--- |
| [`unit_record`](#unit_record) | a unit's opening record: its verb, artifact, target and profile |
| [`phase_record`](#phase_record) | a closed phase's record: its count and what it counts, its time, and its slowest item |
| [`item_record`](#item_record) | one item's record, under the phase that took it |
| [`tally_record`](#tally_record) | a counter's record: a module's, named by it, or the unit's total, with no name |
| [`fact_record`](#fact_record) | the record of one fact of the unit's target, by its key |
| [`growth_record`](#growth_record) | the record of a growing cycle of instances |
| [`summary_record`](#summary_record) | a unit's close: its `other` row as a phase record without a count, the `built` line of a unit that built, kept for the closing summary record, and a record for each path it removed |

---

## Functions

### unit_record

```mach
pub fun unit_record(r: *mach.cli.report.Report, ev: *mach.report.readout.Unit)
```

a unit's opening record: its verb, artifact, target and profile

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the unit |

### phase_record

```mach
pub fun phase_record(r: *mach.cli.report.Report, ev: *mach.report.readout.PhaseEnd)
```

a closed phase's record: its count and what it counts, its time, and its slowest item

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the phase's close |

### item_record

```mach
pub fun item_record(r: *mach.cli.report.Report, ev: *mach.report.readout.Item)
```

one item's record, under the phase that took it

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the item |

### tally_record

```mach
pub fun tally_record(r: *mach.cli.report.Report, ev: *mach.report.readout.Tally)
```

a counter's record: a module's, named by it, or the unit's total, with no name

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the counter's value |

### fact_record

```mach
pub fun fact_record(r: *mach.cli.report.Report, ev: *mach.report.readout.Fact)
```

the record of one fact of the unit's target, by its key

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the fact |

### growth_record

```mach
pub fun growth_record(r: *mach.cli.report.Report, ev: *mach.report.readout.Growth)
```

the record of a growing cycle of instances

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the cycle, as it stands now |

### summary_record

```mach
pub fun summary_record(r: *mach.cli.report.Report, ev: *mach.report.readout.Summary)
```

a unit's close: its `other` row as a phase record without a count, the `built` line of a unit that
built, kept for the closing summary record, and a record for each path it removed

| Parameter | |
| :--- | :--- |
| `r` | the command's report |
| `ev` | the unit's summary |

