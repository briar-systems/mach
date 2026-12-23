[mach](../../README.md) / [host](../README.md) / [output](README.md) / **layout**

# mach.host.output.layout

the layout a build owns beneath a cell's expanded `[project].work`: where its
objects, IR, assembly, tests, compiler state, step staging and dependency
artifacts go. the manifest names the work directory. everything under it is
placed here, and `trees` is what a build of a cell writes there

Source: [`src/host/output/layout.mach`](../../../../src/host/output/layout.mach)

Uses types from [`mach.base.fail`](../../base/fail.md).

| Functions | |
| :--- | :--- |
| [`placed`](#placed) | `rel`, a path relative to the project root, placed beneath `root` |
| [`relative`](#relative) | `path`, which `placed` put beneath `root`, relative to the root, as a view into it |
| [`under`](#under) | `tree` beneath the work directory `work` |
| [`within`](#within) | `name` within `tree` beneath `work`: a project's objects, a tested artifact's runs, a step's staging or a dependency's artifacts |
| [`remarks`](#remarks) | where a project's remarks are written: REMARKS in the directory `[project].work` names before its first component that names a target, a profile or anything else a build expands (`work`, the template as the manifest writes it), the project root where its first component does |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OBJ` | `str` | `"obj"` | each module's objects, one subdirectory per project id |
| `IR` | `str` | `"ir"` | `-e ir` output |
| `IR_OPT` | `str` | `"ir-opt"` | `-e ir-opt` output |
| `ASM` | `str` | `"asm"` | `-e asm` output |
| `TEST` | `str` | `"test"` | a test run's dispatcher and logs, one subdirectory per tested artifact |
| `CACHE` | `str` | `".cache"` | compiler-only state: nothing but the compiler reads or writes it |
| `STEPS` | `str` | `".cache/steps"` | one fingerprint stamp per build step, under CACHE |
| `OUTPUTS` | `str` | `".cache/outputs"` | one claim per output file a build of the cell writes, under CACHE: the outputs mach may remove |
| `STAGE` | `str` | `".stage"` | build step scratch space, one subdirectory per step, reset before the step runs |
| `DEPENDENCY` | `str` | `"dep"` | a dependency's artifact outputs, one subdirectory per dependency id |
| `TREE_COUNT` | `u32` | `8` | every tree beneath the work directory a build writes, STEPS and OUTPUTS within CACHE |
| `TREES` | `[8]str` | `[8]str{...}` |  |
| `REMARKS` | `str` | `".remarks"` | the file a build that asks for mirl's report writes its remarks to, which the language server reads |

## Functions

### placed

```mach
pub fun placed(a: *std.allocator.Allocator, root: str, rel: str) res[str, mach.base.fail.Fail]
```

`rel`, a path relative to the project root, placed beneath `root`. past the root a
build spells every path it places with `/` on every host, which windows reads as it
reads its own separator, so `relative` reads a placed path back with no host rule

| Parameter | |
| :--- | :--- |
| `a` | owns the path |
| **returns** | the path, err when it cannot be formatted |

### relative

```mach
pub fun relative(root: str, path: str) str
```

`path`, which `placed` put beneath `root`, relative to the root, as a view into it

| Parameter | |
| :--- | :--- |
| **returns** | the relative path, nil when `path` is not beneath `root` or names the root itself |

### under

```mach
pub fun under(a: *std.allocator.Allocator, work: str, tree: str) res[str, mach.base.fail.Fail]
```

`tree` beneath the work directory `work`

| Parameter | |
| :--- | :--- |
| `a` | owns the path |
| **returns** | the path, err when it cannot be formatted |

### within

```mach
pub fun within(a: *std.allocator.Allocator, work: str, tree: str, name: str) res[str, mach.base.fail.Fail]
```

`name` within `tree` beneath `work`: a project's objects, a tested artifact's
runs, a step's staging or a dependency's artifacts

### remarks

```mach
pub fun remarks(a: *std.allocator.Allocator, root: str, work: str) res[str, mach.base.fail.Fail]
```

where a project's remarks are written: REMARKS in the directory `[project].work` names before its first component
that names a target, a profile or anything else a build expands (`work`, the template as the manifest writes it),
the project root where its first component does. one file serves every cell of the project, so it holds the remarks
of the last build that asked for them

| Parameter | |
| :--- | :--- |
| `a` | owns the path |
| `root` | the project root |
| **returns** | the path, err when it cannot be formatted |

