[mach](../../README.md) / [cli](../README.md) / [report](README.md) / **path**

# mach.cli.report.path

the path a record names a file by: relative to the project root inside it, absolute outside it

Source: [`src/cli/report/path.mach`](../../../../src/cli/report/path.mach)

Uses types from [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`PathBase`](#pathbase) | `rec` | where record paths are measured from |

| Functions | |
| :--- | :--- |
| [`path_base`](#path_base) | a base that measures from a project root |
| [`absolute`](#absolute) | a path resolved against the working directory and cleaned |
| [`record_path`](#record_path) | the path a record names a source file by: relative to the project root for a file inside it, otherwise absolute |

---

## Types

### PathBase

```mach
pub rec PathBase {
    a:       *std.allocator.Allocator;
    cwd:     str;
    root:    str;
    refusal: opt[mach.base.fail.Fail];
}
```

where record paths are measured from

a path the base could not measure is named as it was given, and the refusal is kept, which fails
the report at its close.

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*std.allocator.Allocator` | what the paths are built in |
| `cwd` | `str` | the working directory a relative path is spelled against, nil when it could not be read |
| `root` | `str` | the project root, resolved against `cwd` |
| `refusal` | `opt[mach.base.fail.Fail]` | the first refusal met while measuring |

## Functions

### path_base

```mach
pub fun path_base(a: *std.allocator.Allocator, root: str) PathBase
```

a base that measures from a project root

| Parameter | |
| :--- | :--- |
| `a` | what its paths are built in, which outlives it |
| `root` | the project directory |
| **returns** | the base, any refusal it met kept in it |

### absolute

```mach
pub fun absolute(pb: *PathBase, p: str) str
```

a path resolved against the working directory and cleaned

| Parameter | |
| :--- | :--- |
| `pb` | the base |
| `p` | the path |
| **returns** | the path in the base's allocator, or nil, with the refusal kept, when that refuses |

### record_path

```mach
pub fun record_path(pb: *PathBase, p: str) str
```

the path a record names a source file by: relative to the project root for a file inside it,
otherwise absolute

| Parameter | |
| :--- | :--- |
| `pb` | the base, nil when the report could make none |
| `p` | the file, as the command spells it |
| **returns** | the path, `p` itself when there is no base to measure it from |

