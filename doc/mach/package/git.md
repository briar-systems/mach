[mach](../README.md) / [package](README.md) / **git**

# mach.package.git

git: the one outside tool mach runs. a git dependency's releases are listed and its files
realized through it (package/git holds the source member built on it); nothing else in the
toolchain spawns it, and a build never does. every git process starts here, with one
environment that keeps the user's configuration and drops whatever would redirect git to
another repository, and every failure names the command, how it ended and what git printed

Source: [`src/package/git.mach`](../../../src/package/git.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.host.environment`](../host/environment.md).

| Type | | |
| :--- | :--- | :--- |
| [`Inspector`](#inspector) | `rec` | an inspector spawns every git process with one environment, resolving git once |
| [`Bytes`](#bytes) | `rec` | a git command's captured output, nul-terminated past `len` |

| Functions | |
| :--- | :--- |
| [`inspector_init`](#inspector_init) | an inspector whose git processes inherit `environ`, a session's environment |
| [`inspector_dnit`](#inspector_dnit) | release an inspector: its environment and the resolved git path |
| [`bytes_dnit`](#bytes_dnit) | free captured output and leave it empty |
| [`query_capture`](#query_capture) | run git in a directory, with fsmonitor and the untracked cache turned off, and capture what it prints |
| [`query`](#query) | run git in a directory and answer its output as text, trailing line ends dropped |
| [`query_raw`](#query_raw) | `query` with the output kept exactly as printed |
| [`op`](#op) | `query` with extra environment entries, for a git command that changes a repository |
| [`inspector_pending`](#inspector_pending) | an inspector that resolves git on first use, its processes inheriting `environ` |
| [`inspector_require`](#inspector_require) | start a pending inspector; one already started is left as it is |
| [`object_id_valid`](#object_id_valid) | whether a text is a full git object id: 40 or 64 lowercase hex digits |
| [`is_work_tree`](#is_work_tree) | whether `dir` lies inside a git work tree: git answers by its exit, so a refusing exit is false, and a failure to run git or read its answer is the failure |

---

## Types

### Inspector

```mach
pub rec Inspector {
    program:       str;
    inherited_env: std.system.os.Environment;
    alloc:         *std.allocator.Allocator;
    env_ready:     bool;
    env_inherited: std.system.os.Environment;
    env:           mach.host.environment.Strings;
}
```

an inspector spawns every git process with one environment, resolving git once

### Bytes

```mach
pub rec Bytes {
    data: *u8;
    len:  usize;
}
```

a git command's captured output, nul-terminated past `len`

| Field | Type | |
| :--- | :--- | :--- |
| `data` | `*u8` | the bytes, or nil once released |
| `len` | `usize` | the number of bytes before the terminator |

## Functions

### inspector_init

```mach
pub fun inspector_init(alloc: *std.allocator.Allocator, environ: std.system.os.Environment) res[Inspector, mach.base.fail.Fail]
```

an inspector whose git processes inherit `environ`, a session's environment

### inspector_dnit

```mach
pub fun inspector_dnit(alloc: *std.allocator.Allocator, gi: *Inspector)
```

release an inspector: its environment and the resolved git path

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator that owns the git path |
| `gi` | the inspector to release |

### bytes_dnit

```mach
pub fun bytes_dnit(alloc: *std.allocator.Allocator, bytes: *Bytes)
```

free captured output and leave it empty

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator that owns the bytes |
| `bytes` | the output to release |

### query_capture

```mach
pub fun query_capture(alloc: *std.allocator.Allocator, gi: *Inspector, dir: str, args: *str, count: usize,
    trim_line_end: bool, extra_env: **u8, stdin_fd: usize, capture_stderr: bool) res[Bytes, mach.base.fail.Fail]
```

run git in a directory, with fsmonitor and the untracked cache turned off, and capture what
it prints

| Parameter | |
| :--- | :--- |
| `alloc` | allocates the output, which the caller frees with bytes_dnit |
| `gi` | the inspector whose git and environment run it |
| `dir` | the directory git runs in, passed as `-C` |
| `args` | the subcommand and its arguments |
| `count` | the number of `args` |
| `trim_line_end` | drop the output's trailing line ends |
| `extra_env` | nil-terminated NAME=value entries layered on git's environment, or nil |
| `stdin_fd` | the handle git reads as standard input, or INVALID_HANDLE |
| `capture_stderr` | capture standard error with the output |
| **returns** | the output, err naming the command when it fails to run or exits refusing |

### query

```mach
pub fun query(alloc: *std.allocator.Allocator, gi: *Inspector, dir: str, args: *str, count: usize) res[str, mach.base.fail.Fail]
```

run git in a directory and answer its output as text, trailing line ends dropped

| Parameter | |
| :--- | :--- |
| `alloc` | allocates the text, which the caller owns |
| `gi` | the inspector whose git runs it |
| `dir` | the directory git runs in |
| `args` | the subcommand and its arguments |
| `count` | the number of `args` |
| **returns** | the text, err when git fails or prints a nul byte |

### query_raw

```mach
pub fun query_raw(alloc: *std.allocator.Allocator, gi: *Inspector, dir: str, args: *str, count: usize) res[str, mach.base.fail.Fail]
```

`query` with the output kept exactly as printed

| Parameter | |
| :--- | :--- |
| `alloc` | allocates the text, which the caller owns |
| `gi` | the inspector whose git runs it |
| `dir` | the directory git runs in |
| `args` | the subcommand and its arguments |
| `count` | the number of `args` |
| **returns** | the text, err when git fails or prints a nul byte |

### op

```mach
pub fun op(alloc: *std.allocator.Allocator, gi: *Inspector, dir: str, args: *str, count: usize, extra_env: **u8) res[str, mach.base.fail.Fail]
```

`query` with extra environment entries, for a git command that changes a repository

| Parameter | |
| :--- | :--- |
| `alloc` | allocates the text, which the caller owns |
| `gi` | the inspector whose git runs it |
| `dir` | the directory git runs in |
| `args` | the subcommand and its arguments |
| `count` | the number of `args` |
| `extra_env` | nil-terminated NAME=value entries layered on git's environment, or nil |
| **returns** | the output as text, err when git fails or prints a nul byte |

### inspector_pending

```mach
pub fun inspector_pending(environ: std.system.os.Environment) Inspector
```

an inspector that resolves git on first use, its processes inheriting `environ`

### inspector_require

```mach
pub fun inspector_require(alloc: *std.allocator.Allocator, gi: *Inspector) err[mach.base.fail.Fail]
```

start a pending inspector; one already started is left as it is

### object_id_valid

```mach
pub fun object_id_valid(id: str) bool
```

whether a text is a full git object id: 40 or 64 lowercase hex digits

| Parameter | |
| :--- | :--- |
| `id` | the text |
| **returns** | true for a sha-1 or sha-256 object id |

### is_work_tree

```mach
pub fun is_work_tree(alloc: *std.allocator.Allocator, gi: *Inspector, dir: str) res[bool, mach.base.fail.Fail]
```

whether `dir` lies inside a git work tree: git answers by its exit, so a refusing exit is
false, and a failure to run git or read its answer is the failure

