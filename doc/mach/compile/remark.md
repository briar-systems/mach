[mach](../README.md) / [compile](README.md) / **remark**

# mach.compile.remark

the remarks of a build that asks for mirl's report (`--passes`): what the optimiser left undone and why, placed in
the build's sources. mirl gives them (`mirl.target.remark`) and never changes the code for them, the compile of each
module hands them back (`mach.compile.backend.compile.Remark`), and the project keeps them, placed, until the build
shows them and writes them for the language server (`mach.build.remarks`). a new kind of remark is a new kind name
and a case of the text below, with no change to how one is carried

Source: [`src/compile/remark.mach`](../../../src/compile/remark.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Remark`](#remark) | `rec` | one remark, placed |

| Functions | |
| :--- | :--- |
| [`dnit`](#dnit) | give back what a remark owns through `a` |
| [`message`](#message) | what a remark says |
| [`help`](#help) | the fix a remark names: the promise on its parameter where it has one, and otherwise hoisting the load by hand, allocated through `a` |
| [`placed`](#placed) | whether a remark's load stands at a place the sources hold |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LOAD_KEPT` | `str` | `"load_kept"` | the kind of remark that a store of its loop keeps a load in the loop, the only one there is |

## Types

### Remark

```mach
pub rec Remark {
    function:  str;
    load:      mach.base.source.Location;
    store:     mach.base.source.Location;
    parameter: str;
}
```

one remark, placed

| Field | Type | |
| :--- | :--- | :--- |
| `function` | `str` | the symbol of the function holding the load |
| `load` | `mach.base.source.Location` | where the source reads, an invalid location where mirl stated none |
| `store` | `mach.base.source.Location` | where the source writes, an invalid location where mirl stated none |
| `parameter` | `str` | the parameter a promise that its bytes lie apart from what the store writes would free the load through, nil where the load reads through none or the store writes through the same one |

## Functions

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, r: *Remark)
```

give back what a remark owns through `a`

### message

```mach
pub fun message(r: *Remark) str
```

what a remark says

### help

```mach
pub fun help(a: *std.allocator.Allocator, r: *Remark) res[str, mach.base.fail.Fail]
```

the fix a remark names: the promise on its parameter where it has one, and otherwise hoisting the load by hand,
allocated through `a`

### placed

```mach
pub fun placed(r: *Remark) bool
```

whether a remark's load stands at a place the sources hold

