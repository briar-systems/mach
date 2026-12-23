[mach](../../README.md) / [host](../README.md) / [output](README.md) / **remove**

# mach.host.output.remove

descriptor-relative removal beneath a project root: every component is
opened without following symlinks so no part of the path is resolved as a
string and a link out of the tree is refused rather than followed

Source: [`src/host/output/remove.mach`](../../../../src/host/output/remove.mach)

Uses types from [`mach.base.diagnostic.kind`](../../base/diagnostic/kind.md), [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Removal`](#removal) | `rec` | what a removal did |

| Functions | |
| :--- | :--- |
| [`message`](#message) | the text that says why removal `r` failed |
| [`with_cleanup`](#with_cleanup) | the failure `f` reported for removal `r` of `tree`, also naming the close that failed on the way out when there was one |
| [`refusal`](#refusal) | the failure of removing `op`'s path, which `r` refused outside containment, also naming the close that failed on the way out |
| [`open_path`](#open_path) | open the directory at `root`, read relative to the working directory, writing its handle to out |
| [`tree`](#tree) | remove the tree at `rel` beneath `root_fd`: a file, or a directory with everything in it |
| [`file`](#file) | remove the one file at `rel` beneath `root_fd` |

---

## Types

### Removal

```mach
pub rec Removal {
    removed:      usize;
    failed:       bool;
    kind:         std.io.error.Kind;
    code:         i64;
    containment:  bool;
    cleanup_code: i64;
}
```

what a removal did

| Field | Type | |
| :--- | :--- | :--- |
| `removed` | `usize` | how many entries went |
| `failed` | `bool` | whether it stopped before the whole of the path was gone |
| `kind` | `std.io.error.Kind` | the kind of the failure |
| `code` | `i64` | the native code behind it, 0 when the removal refused on its own |
| `containment` | `bool` | the path leaves the root or goes through a symlink, so it was refused |
| `cleanup_code` | `i64` | the first close that failed on the way out, 0 when none did |

## Functions

### message

```mach
pub fun message(r: Removal) str
```

the text that says why removal `r` failed

| Parameter | |
| :--- | :--- |
| `r` | a failed removal |
| **returns** | the containment reason, the native message for a native code, or the name of its kind |

### with_cleanup

```mach
pub fun with_cleanup(a: *std.allocator.Allocator, f: mach.base.fail.Fail, r: Removal, tree: str) mach.base.fail.Fail
```

the failure `f` reported for removal `r` of `tree`, also naming the close that
failed on the way out when there was one

### refusal

```mach
pub fun refusal(a: *std.allocator.Allocator, k: mach.base.diagnostic.kind.Kind, op: mach.base.fail.Op, r: Removal) mach.base.fail.Fail
```

the failure of removing `op`'s path, which `r` refused outside containment, also
naming the close that failed on the way out

### open_path

```mach
pub fun open_path(root: str, out: *usize) i64
```

open the directory at `root`, read relative to the working directory, writing its handle to out

| Parameter | |
| :--- | :--- |
| `root` | path of the directory |
| `out` | receives the handle on success |
| **returns** | 0 on success, otherwise the negative native error code |

### tree

```mach
pub fun tree(root_fd: usize, rel: str) Removal
```

remove the tree at `rel` beneath `root_fd`: a file, or a directory with everything in it. it is
for a tree the build made and owns

| Parameter | |
| :--- | :--- |
| `root_fd` | the open project root |
| `rel` | the path, `/`-separated and relative to the root |
| **returns** | how many entries were removed, none when nothing is there, or the failure |

### file

```mach
pub fun file(root_fd: usize, rel: str) Removal
```

remove the one file at `rel` beneath `root_fd`. a directory there is no file a build wrote, so
it is refused and left as it is

| Parameter | |
| :--- | :--- |
| `root_fd` | the open project root |
| `rel` | the path, `/`-separated and relative to the root |
| **returns** | whether a file was removed, none when nothing is there, or the failure, of kind IS_DIRECTORY for a directory |

