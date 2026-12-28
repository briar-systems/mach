[mach](../README.md) / [compile](README.md) / **remark**

# mach.compile.remark

placed optimization remarks for build reports, the language server and a function that requires its loops vectorized

mirl gives each remark as one record: the optimization missed, the instruction it is about and its cause (a missing
fact, a shape no pass handles, or a cost the model declined), which `mirl.target.remark` states. this is the one place
mach words a remark, from that record alone

Source: [`src/compile/remark.mach`](../../../src/compile/remark.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Remark`](#remark) | `rec` | one remark, placed |

| Functions | |
| :--- | :--- |
| [`dnit`](#dnit) | give back what a remark owns through `a` |
| [`kind`](#kind) | the name of the optimization a remark missed, as its record's `kind` states it |
| [`cause`](#cause) | the name of a remark's cause, as its record's `cause` states it |
| [`fact`](#fact) | the name of the fact a remark finds missing, as its record's `fact` states it, nil for a remark of another cause |
| [`message`](#message) | what a remark says: what was missed, and why |
| [`help`](#help) | the fix a remark names |
| [`placed`](#placed) | whether a remark stands at a place the sources hold |

---

## Types

### Remark

```mach
pub rec Remark {
    missed:    Missed;
    cause:     Cause;
    function:  str;
    at:        mach.base.source.Location;
    against:   mach.base.source.Location;
    parameter: str;
}
```

one remark, placed

| Field | Type | |
| :--- | :--- | :--- |
| `missed` | `Missed` | the optimization missed |
| `cause` | `Cause` | why, as mirl gives it |
| `function` | `str` | the symbol of the function holding the instruction it is about |
| `at` | `mach.base.source.Location` | where the source holds that instruction, an invalid location where mirl stated none |
| `against` | `mach.base.source.Location` | where the source holds the instruction against a missing fact, as a store that may write the bytes a load reads, or the one a shape is refused for, an invalid location where there is none or mirl stated none |
| `parameter` | `str` | the parameter a promise of which gives the missing fact, or that holds the value it is about, nil where none does |

## Functions

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, r: *Remark)
```

give back what a remark owns through `a`

### kind

```mach
pub fun kind(r: *Remark) str
```

the name of the optimization a remark missed, as its record's `kind` states it

### cause

```mach
pub fun cause(r: *Remark) str
```

the name of a remark's cause, as its record's `cause` states it

### fact

```mach
pub fun fact(r: *Remark) str
```

the name of the fact a remark finds missing, as its record's `fact` states it, nil for a remark of another cause

### message

```mach
pub fun message(a: *std.allocator.Allocator, r: *Remark) res[str, mach.base.fail.Fail]
```

what a remark says: what was missed, and why

### help

```mach
pub fun help(a: *std.allocator.Allocator, r: *Remark) res[str, mach.base.fail.Fail]
```

the fix a remark names

### placed

```mach
pub fun placed(r: *Remark) bool
```

whether a remark stands at a place the sources hold

