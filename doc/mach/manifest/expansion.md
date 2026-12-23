[mach](../README.md) / [manifest](README.md) / **expansion**

# mach.manifest.expansion

what a `[step.<name>]`'s templates expand to for one cell: the paths it reads and writes, its
arguments, its prerequisites and its environment values. a build runs the expansion, and a
manifest edit holds the same one against every cell before it writes

Source: [`src/manifest/expansion.mach`](../../../src/manifest/expansion.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.manifest.template`](template.md).

| Type | | |
| :--- | :--- | :--- |
| [`Path`](#path) | `rec` | a declared step path, expanded and placed |
| [`Strings`](#strings) | `rec` | an expanded list of values |

| Functions | |
| :--- | :--- |
| [`path_dnit`](#path_dnit) | release a placed path's strings, safe to repeat |
| [`strings_dnit`](#strings_dnit) | release a list of strings |
| [`root_absolute`](#root_absolute) | `root` as an absolute path, a relative one read against the working directory |
| [`input_path`](#input_path) | the `i`th `in` entry of `step`, expanded and placed |
| [`output_path`](#output_path) | the `i`th `out` entry of `step`, as `input_path` expands an `in` entry, never the output root itself |
| [`argv_expand`](#argv_expand) | the arguments of `step`, the first of which must name an executable |
| [`need_expand`](#need_expand) | the `need` entries of `step`, as `argv_expand` expands its arguments |
| [`target_env_key`](#target_env_key) | whether the environment name `key` is one of `TARGET_ENV_KEYS`, compared as the host compares names |
| [`env_value`](#env_value) | the value of the `i`th `env` entry of `step`, owned by `a` |
| [`check`](#check) | refuse what a build refuses in expanding `step` for one cell, reading no file and no environment |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TARGET_ENV_N` | `usize` | `3` | how many variables every step's environment states about its target |
| `TARGET_ENV_KEYS` | `[TARGET_ENV_N]str` | `[TARGET_ENV_N]str{...}` | the variables every step's environment states about its target, in the order arch, system, abi |

## Types

### Path

```mach
pub rec Path {
    root: str;
    rel:  str;
    abs:  str;
}
```

a declared step path, expanded and placed

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `str` | the root it is under, borrowed from the caller |
| `rel` | `str` | the path under `root`, owned |
| `abs` | `str` | the absolute path, owned |

### Strings

```mach
pub rec Strings {
    items: **u8;
    count: u32;
}
```

an expanded list of values

| Field | Type | |
| :--- | :--- | :--- |
| `items` | `**u8` | `count` strings and a closing nil, all owned, nil when `count` is 0 |
| `count` | `u32` | the number of strings |

## Functions

### path_dnit

```mach
pub fun path_dnit(a: *std.allocator.Allocator, path: *Path)
```

release a placed path's strings, safe to repeat

### strings_dnit

```mach
pub fun strings_dnit(a: *std.allocator.Allocator, values: *Strings)
```

release a list of strings. an empty list owns nothing

### root_absolute

```mach
pub fun root_absolute(a: *std.allocator.Allocator, root: str) res[str, mach.base.fail.Fail]
```

`root` as an absolute path, a relative one read against the working directory

| Parameter | |
| :--- | :--- |
| `a` | owns the result and a refusal's text |
| `root` | the path |
| **returns** | the absolute path, or the failure to read the working directory |

### input_path

```mach
pub fun input_path(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, step: *StepDef, i: u32, execution_root: str,
    output_root: str, v: *mach.manifest.template.Values) res[Path, mach.base.fail.Fail]
```

the `i`th `in` entry of `step`, expanded and placed. a refusal points at the entry

| Parameter | |
| :--- | :--- |
| `a` | owns the placed path's strings and the refusal's text |
| `itn` | resolves the step's strings |
| `step` | the step |
| `i` | the entry |
| `execution_root` | the absolute root a project path is under |
| `output_root` | the absolute root a `{project.work}` path is under |
| `v` | the template values of the cell |
| **returns** | the path, released with `path_dnit`, or the refusal |

### output_path

```mach
pub fun output_path(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, step: *StepDef, i: u32, execution_root: str,
    output_root: str, v: *mach.manifest.template.Values) res[Path, mach.base.fail.Fail]
```

the `i`th `out` entry of `step`, as `input_path` expands an `in` entry, never the output root
itself

### argv_expand

```mach
pub fun argv_expand(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, step: *StepDef, project_work: str,
    v: *mach.manifest.template.Values) res[Strings, mach.base.fail.Fail]
```

the arguments of `step`, the first of which must name an executable

| Parameter | |
| :--- | :--- |
| `a` | owns the arguments and a refusal's text |
| `itn` | resolves the step's strings |
| `step` | the step |
| `project_work` | what `{project.work}` expands to |
| `v` | the template values of the cell |
| **returns** | the arguments, released with `strings_dnit`, or the refusal |

### need_expand

```mach
pub fun need_expand(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, step: *StepDef, project_work: str,
    v: *mach.manifest.template.Values) res[Strings, mach.base.fail.Fail]
```

the `need` entries of `step`, as `argv_expand` expands its arguments

### target_env_key

```mach
pub fun target_env_key(a: *std.allocator.Allocator, key: str) res[bool, mach.base.fail.Fail]
```

whether the environment name `key` is one of `TARGET_ENV_KEYS`, compared as the host
compares names

### env_value

```mach
pub fun env_value(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, step: *StepDef, i: u32, project_work: str,
    v: *mach.manifest.template.Values) res[str, mach.base.fail.Fail]
```

the value of the `i`th `env` entry of `step`, owned by `a`. a refusal points at the entry

### check

```mach
pub fun check(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, step: *StepDef, root: str, project_work: str,
    v: *mach.manifest.template.Values) err[mach.base.fail.Fail]
```

refuse what a build refuses in expanding `step` for one cell, reading no file and no
environment

| Parameter | |
| :--- | :--- |
| `a` | owns temporary expansions and a refusal's text |
| `itn` | resolves the step's strings |
| `step` | the step |
| `root` | the absolute project directory |
| `project_work` | the cell's expanded `[project].work` |
| `v` | the template values of the cell |
| **returns** | ok, or the first refusal a build of the cell would make |

