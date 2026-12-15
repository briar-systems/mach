[mach](../README.md) / [package](README.md) / **list**

# mach.package.list

list: what `mach dep list` shows: each root declaration with its winning selection, the pin
the manifest holds for it, its state and its source, and under it every requirement of the
identity that selection overrides. why a state cannot be read goes to the report as a note,
so the rows stay one table

Source: [`src/package/list.mach`](../../../src/package/list.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.package.closure`](closure.md).

| Type | | |
| :--- | :--- | :--- |
| [`Row`](#row) | `rec` | one row of `mach dep list`: a root declaration, or under it a requirement it overrides |

| Functions | |
| :--- | :--- |
| [`lines`](#lines) | the rows `mach dep list` shows, appended to `out`, none when the manifest declares no dependency |

---

## Types

### Row

```mach
pub rec Row {
    name:    str;
    version: str;
    selects: str;
    pin:     str;
    state:   str;
    source:  str;
    chain:   str;
    asked:   str;
}
```

one row of `mach dep list`: a root declaration, or under it a requirement it overrides

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the declared id |
| `version` | `str` | the range or the ref it selects by, `-` for a path |
| `selects` | `str` | what `version` holds, as a result's field names it: `range` or `ref`, nil for a path |
| `pin` | `str` | the pin the manifest holds, short, `-` for none |
| `state` | `str` | realized, missing, stale, out of range, unreadable or invalid |
| `source` | `str` | its git url or its path |
| `chain` | `str` | for an override, the chain of the requirer whose requirement the declaration replaces; nil for a declaration |
| `asked` | `str` | for an override, what that requirer asked for |

## Functions

### lines

```mach
pub fun lines(op: *mach.package.closure.Operation, out: *Vector[Row]) err[mach.base.fail.Fail]
```

the rows `mach dep list` shows, appended to `out`, none when the manifest declares no
dependency

| Parameter | |
| :--- | :--- |
| `op` | the operation |
| `out` | receives one row per root declaration and one per requirement it overrides |
| **returns** | err naming the failure |

