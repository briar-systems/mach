[mach](../README.md) / [build](README.md) / **destination**

# mach.build.destination

what a cell's one output file, and a tree `mach clean` removes, may not stand on

a link replaces whatever file is at its output path, and a cell that fails has that file
removed, so the path never names a directory or a file the cell itself reads. the plan refuses
one as soon as it knows the input, before anything runs, and the engine refuses the inputs only a
load finds. files are compared as the host identifies them, so no other spelling of a path slips by.

until a load has read what the modules embed, a file at the path may be the cell's own input. a
cell whose load found no such input claims the path in its cache, and mach removes only what is
claimed.

Source: [`src/build/destination.mach`](../../../src/build/destination.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Destination`](#destination) | `rec` | where a cell writes its one output file |

| Functions | |
| :--- | :--- |
| [`directory_refused`](#directory_refused) | refuse a destination that is a directory |
| [`input_refused`](#input_refused) | refuse a destination that is a file the cell reads |
| [`input_beneath_refused`](#input_beneath_refused) | `input_refused` for the file `rel` beneath the directory `base` |
| [`module_refused`](#module_refused) | refuse a destination that names a module of the package whose source directory is `src` beneath `dir`, whether or not the file exists yet, since every build after would read it as one |
| [`tree_refused`](#tree_refused) | refuse to remove the directory tree at `tree` when it is, holds or lies within the directory `rel` of the project, which holds what the project is built from |
| [`claim`](#claim) | claim a destination as a file the cell writes, its load done and nothing it reads found there |
| [`claimed`](#claimed) | whether a build claimed a destination, so the file there is one mach wrote and may remove |
| [`disclaim`](#disclaim) | drop the claim on a destination, its file removed or found to be one the cell reads |

---

## Types

### Destination

```mach
pub rec Destination {
    path: str;
    root: str;
    at:   mach.base.source.Location;
}
```

where a cell writes its one output file

| Field | Type | |
| :--- | :--- | :--- |
| `path` | `str` | the file, as the plan placed it |
| `root` | `str` | the project root it is placed beneath, a prefix of `path` |
| `at` | `mach.base.source.Location` | where the manifest writes the path, nowhere when the command line does |

## Functions

### directory_refused

```mach
pub fun directory_refused(a: *std.allocator.Allocator, d: *Destination) err[mach.base.fail.Fail]
```

refuse a destination that is a directory

| Parameter | |
| :--- | :--- |
| `a` | owns the refusal's text |
| `d` | the destination |
| **returns** | ok, or the user's failure |

### input_refused

```mach
pub fun input_refused(a: *std.allocator.Allocator, d: *Destination, input: str, what: str) err[mach.base.fail.Fail]
```

refuse a destination that is a file the cell reads

| Parameter | |
| :--- | :--- |
| `a` | owns the refusal's text |
| `d` | the destination |
| `input` | the file the cell reads, its path under the working directory or absolute |
| `what` | what the cell reads it as, as the refusal names it |
| **returns** | ok, also where either file is missing, or the user's failure |

### input_beneath_refused

```mach
pub fun input_beneath_refused(a: *std.allocator.Allocator, d: *Destination, base: str, rel: str, what: str) err[mach.base.fail.Fail]
```

`input_refused` for the file `rel` beneath the directory `base`

### module_refused

```mach
pub fun module_refused(a: *std.allocator.Allocator, d: *Destination, dir: str, src: str) err[mach.base.fail.Fail]
```

refuse a destination that names a module of the package whose source directory is `src` beneath
`dir`, whether or not the file exists yet, since every build after would read it as one

| Parameter | |
| :--- | :--- |
| `a` | owns the refusal's text |
| `d` | the destination |
| `dir` | the package's directory |
| `src` | its source directory, relative to `dir` |
| **returns** | ok, or the user's failure |

### tree_refused

```mach
pub fun tree_refused(a: *std.allocator.Allocator, root: str, tree: str, rel: str, what: str) err[mach.base.fail.Fail]
```

refuse to remove the directory tree at `tree` when it is, holds or lies within the directory `rel`
of the project, which holds what the project is built from. a missing tree removes nothing

| Parameter | |
| :--- | :--- |
| `a` | owns the refusal's text |
| `root` | the project root, a prefix of `tree` |
| `tree` | the tree, as the plan placed it |
| `rel` | the directory, relative to the root |
| `what` | what the directory is, as the refusal names it |
| **returns** | ok, or the user's failure |

### claim

```mach
pub fun claim(a: *std.allocator.Allocator, d: *Destination, work: str) err[mach.base.fail.Fail]
```

claim a destination as a file the cell writes, its load done and nothing it reads found there

| Parameter | |
| :--- | :--- |
| `a` | owns what the write allocates while it runs, and a refusal's text |
| `d` | the destination |
| `work` | the cell's work directory |
| **returns** | ok, also for a path not beneath the root, which nothing removes, or the failure to write |

### claimed

```mach
pub fun claimed(a: *std.allocator.Allocator, d: *Destination, work: str) res[bool, mach.base.fail.Fail]
```

whether a build claimed a destination, so the file there is one mach wrote and may remove

| Parameter | |
| :--- | :--- |
| `a` | owns a refusal's text |
| `d` | the destination |
| `work` | the cell's work directory |
| **returns** | whether the claim stands, or the failure to look for it |

### disclaim

```mach
pub fun disclaim(a: *std.allocator.Allocator, d: *Destination, work: str) err[mach.base.fail.Fail]
```

drop the claim on a destination, its file removed or found to be one the cell reads

| Parameter | |
| :--- | :--- |
| `a` | owns a refusal's text |
| `d` | the destination |
| `work` | the cell's work directory |
| **returns** | ok, also where no claim stands, or the failure to remove it |

