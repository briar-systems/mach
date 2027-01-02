[mach](../README.md) / [compile](README.md) / **remark**

# mach.compile.remark

placed optimization remarks for build reports, the language server and a function that requires its loops vectorized

mirl gives each remark as one record, of an optimization it missed with the cause (a missing fact, a shape no pass
handles, or a cost the model declined), or of one it made that a function asks for, each with the instruction it is
about (`mirl.target.remark`). this is the one place mach words a remark, from that record alone

Source: [`src/compile/remark.mach`](../../../src/compile/remark.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Miss`](#miss) | `rec` | an optimization missed |
| [`Told`](#told) | `tag` | what a remark tells |
| [`Remark`](#remark) | `rec` | one remark, placed |

| Functions | |
| :--- | :--- |
| [`dnit`](#dnit) | give back what a remark owns through `a` |
| [`kind`](#kind) | the name of the optimization a remark is about, as its record's `kind` states it |
| [`cause`](#cause) | the name of the cause an optimization was missed for, as its record's `cause` states it, nil for one that was made |
| [`fact`](#fact) | the name of the fact a remark finds missing, as its record's `fact` states it, nil for a remark that finds none |
| [`message`](#message) | what a remark says: what was missed and why, or what was made |
| [`help`](#help) | the fix a remark names, nil for an optimization that was made, which needs none |
| [`placed`](#placed) | whether a remark stands at a place the sources hold |

---

## Types

### Miss

```mach
pub rec Miss {
    what:  Missed;
    cause: Cause;
}
```

an optimization missed

| Field | Type | |
| :--- | :--- | :--- |
| `what` | `Missed` | the optimization |
| `cause` | `Cause` | why, as mirl gives it |

### Told

```mach
pub tag Told: u8 {
    missed: Miss;
    made:   Made;
}
```

what a remark tells

| Case | Payload | |
| :--- | :--- | :--- |
| `missed` | `Miss` | an optimization was missed |
| `made` | `Made` | one was made, and how far it went |

### Remark

```mach
pub rec Remark {
    told:      Told;
    function:  str;
    at:        mach.base.source.Location;
    against:   mach.base.source.Location;
    parameter: str;
}
```

one remark, placed

| Field | Type | |
| :--- | :--- | :--- |
| `told` | `Told` | what it tells |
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

the name of the optimization a remark is about, as its record's `kind` states it

### cause

```mach
pub fun cause(r: *Remark) str
```

the name of the cause an optimization was missed for, as its record's `cause` states it, nil for one that was made

### fact

```mach
pub fun fact(r: *Remark) str
```

the name of the fact a remark finds missing, as its record's `fact` states it, nil for a remark that finds none

### message

```mach
pub fun message(a: *std.allocator.Allocator, r: *Remark) res[str, mach.base.fail.Fail]
```

what a remark says: what was missed and why, or what was made

### help

```mach
pub fun help(a: *std.allocator.Allocator, r: *Remark) res[str, mach.base.fail.Fail]
```

the fix a remark names, nil for an optimization that was made, which needs none

### placed

```mach
pub fun placed(r: *Remark) bool
```

whether a remark stands at a place the sources hold

