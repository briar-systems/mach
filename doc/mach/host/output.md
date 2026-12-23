[mach](../README.md) / [host](README.md) / **output**

# mach.host.output

output: how a compiler-controlled file reaches its final name. an artifact's
image, an `obj/` object and every cache entry go through `through_temporary`,
and a file in the source tree goes through `replace`. both write a sibling
temporary and rename it over the destination, so a reader never sees a torn
file and a failed or interrupted write leaves the previous one intact. the
rest of what a build writes under `out/` is regenerable by the next build or
`mach clean`, so `bytes` and `writer` write it in place with no staging, lock
or journal: the `--emit` view texts, the object `-o` copies out and a build
step's stamp. the build owns its output layout: `directory` and `reserve`
replace a stale entry of the wrong kind, and every failure names the path and
the operation through `fail.refusal`

Source: [`src/host/output.mach`](../../../src/host/output.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md).

| Type | | |
| :--- | :--- | :--- |
| [`Temporary`](#temporary) | `rec` | the sibling temporary a `through_temporary` write fills, and the destination a refused write of it is named by |

| Functions | |
| :--- | :--- |
| [`same_file`](#same_file) | whether the entry `written`, which a replacement or a removal takes away, is the file or directory `input` or the one it leads to as a symlink |
| [`holds`](#holds) | whether the directory `dir` is `path` or one over it, up to the root, as the host identifies them |
| [`directory`](#directory) | the build owns the layout beneath its output root: `dir` and each missing ancestor become directories, and beneath `root` an entry where one belongs that does not resolve to a directory (a stale file, a dangling link) is removed first, a link as the link and never its target |
| [`reserve`](#reserve) | ready `file` to be written: its parent is a directory as `directory` makes it, and beneath `root` a stale directory at its own name is removed |
| [`bytes`](#bytes) | write `buf` to `path`, whose parent exists, a refusal naming it as `role`, nil for a product its path names |
| [`writer`](#writer) | stream `path`, whose parent exists, through `write_cb`, staged in `a` so a writer of many small pieces makes few writes to the file |
| [`replace`](#replace) | replace a source-tree file, so its content is either the old or the complete new one |
| [`replace_entry`](#replace_entry) | replace the entry `path` itself through a sibling temporary and rename |
| [`mirror_fqn`](#mirror_fqn) | the file a module's output takes under `base`: its dotted name as a path, with `suffix` as the extension, placed as layout.placed places a path |
| [`temporary_name`](#temporary_name) | `<destination>.tmp-<16 random hex digits>`, beside the destination so the rename stays on one filesystem |
| [`fill`](#fill) | write `buf` to the temporary `t`, a refusal naming the destination and the temporary it was written through |
| [`fill_sparse`](#fill_sparse) | write `buf` to the temporary `t` as `fill` does, its long runs of zeros left as holes where the host's files hold them, as the padding of a widely aligned image |
| [`read_back`](#read_back) | read the whole of a file the build wrote, a refusal naming `path` |
| [`through_temporary`](#through_temporary) | `write` fills a sibling temporary of `destination` through `fill`, which is then renamed over it: a reader sees the previous file or the complete new one, never a torn one, and a failed write leaves the previous file and no temporary |

---

## Types

### Temporary

```mach
pub rec Temporary {
    a:           *std.allocator.Allocator;
    path:        str;
    destination: str;
}
```

the sibling temporary a `through_temporary` write fills, and the destination a
refused write of it is named by

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*std.allocator.Allocator` | owns the text of a refusal |
| `path` | `str` | the temporary |
| `destination` | `str` | the file the temporary is renamed over |

## Functions

### same_file

```mach
pub fun same_file(written: str, input: str) bool
```

whether the entry `written`, which a replacement or a removal takes away, is the file or directory
`input` or the one it leads to as a symlink

the two are compared as the host identifies them, so no other spelling of a path slips by

| Parameter | |
| :--- | :--- |
| `written` | the path of the entry, a symlink there read as the link itself |
| `input` | the path of the file or directory |
| **returns** | whether they are one, false when either names none |

### holds

```mach
pub fun holds(a: *std.allocator.Allocator, root: str, dir: str, path: str) res[bool, std.allocator.Error]
```

whether the directory `dir` is `path` or one over it, up to the root, as the host identifies them

a symlink on the way stands for what it leads to, but one that leads to a directory within `dir`
is not followed up to `dir`

| Parameter | |
| :--- | :--- |
| `a` | holds the paths over `path`, freed before the return |
| `root` | the directory the walk up ends at, a prefix of `path` |
| `dir` | the path of the directory |
| `path` | the path walked up, which need not exist |
| **returns** | whether `dir` was met, or the first refusal of the allocator |

### directory

```mach
pub fun directory(a: *std.allocator.Allocator, root: str, dir: str) err[mach.base.fail.Fail]
```

the build owns the layout beneath its output root: `dir` and each missing
ancestor become directories, and beneath `root` an entry where one belongs
that does not resolve to a directory (a stale file, a dangling link) is
removed first, a link as the link and never its target. `root` itself and
what lies above it or outside it are created but never replaced, and a
symlink to a directory is used as it stands

### reserve

```mach
pub fun reserve(a: *std.allocator.Allocator, root: str, file: str) err[mach.base.fail.Fail]
```

ready `file` to be written: its parent is a directory as `directory` makes
it, and beneath `root` a stale directory at its own name is removed. a
symlink there is left for the write to follow

### bytes

```mach
pub fun bytes(itn: *mach.base.intern.Interner, a: *std.allocator.Allocator, path: str, buf: *u8, len: usize, mode: i32, role: str) err[mach.base.fail.Fail]
```

write `buf` to `path`, whose parent exists, a refusal naming it as `role`, nil
for a product its path names

### writer

```mach
pub fun writer[W](itn: *mach.base.intern.Interner, a: *std.allocator.Allocator, path: str, ctx: *W,
    write_cb: fun(*W, *std.io.writer.Writer) err[std.io.writer.WriteError], mode: i32, role: str) err[mach.base.fail.Fail]
```

stream `path`, whose parent exists, through `write_cb`, staged in `a` so a writer of many small
pieces makes few writes to the file. a refusal names it as `role`, nil for a product its path
names

### replace

```mach
pub fun replace(a: *std.allocator.Allocator, path: str, buf: *u8, len: usize, mode: i32) err[mach.base.fail.Fail]
```

replace a source-tree file, so its content is either the old or the complete new one. a
symlink at `path` stays, and the file its chain ends at is the one replaced

| Parameter | |
| :--- | :--- |
| `a` | owns the refusal's text and what the write allocates while it runs |
| `path` | the file, or a symlink to it |
| `buf` | the new content |
| `len` | how many bytes it is |
| `mode` | the permission bits of the written file |
| **returns** | ok, or the failure to resolve or write it |

### replace_entry

```mach
pub fun replace_entry(a: *std.allocator.Allocator, path: str, buf: *u8, len: usize, mode: i32) err[mach.base.fail.Fail]
```

replace the entry `path` itself through a sibling temporary and rename. a symlink there
is taken away, never followed

| Parameter | |
| :--- | :--- |
| `a` | owns the refusal's text and what the write allocates while it runs |
| `path` | the entry |
| `buf` | the new content |
| `len` | how many bytes it is |
| `mode` | the permission bits of the written file |
| **returns** | ok, or the failure to write it |

### mirror_fqn

```mach
pub fun mirror_fqn(a: *std.allocator.Allocator, base: *u8, fqn: str, suffix: str) res[str, mach.base.fail.Fail]
```

the file a module's output takes under `base`: its dotted name as a path,
with `suffix` as the extension, placed as layout.placed places a path

### temporary_name

```mach
pub fun temporary_name(a: *std.allocator.Allocator, destination: str) res[str, mach.base.fail.Fail]
```

`<destination>.tmp-<16 random hex digits>`, beside the destination so the
rename stays on one filesystem

| Parameter | |
| :--- | :--- |
| `a` | owns the name and a refusal's text |
| `destination` | the path or leaf the temporary stands beside |

### fill

```mach
pub fun fill(t: *Temporary, buf: *u8, len: usize, mode: i32) err[mach.base.fail.Fail]
```

write `buf` to the temporary `t`, a refusal naming the destination and the temporary it was
written through

### fill_sparse

```mach
pub fun fill_sparse(t: *Temporary, buf: *u8, len: usize, mode: i32) err[mach.base.fail.Fail]
```

write `buf` to the temporary `t` as `fill` does, its long runs of zeros left as holes where the
host's files hold them, as the padding of a widely aligned image

### read_back

```mach
pub fun read_back(a: *std.allocator.Allocator, path: str) res[Vector[u8], mach.base.fail.Fail]
```

read the whole of a file the build wrote, a refusal naming `path`

### through_temporary

```mach
pub fun through_temporary[C](a: *std.allocator.Allocator, destination: str, ctx: *C,
    write: fun(*C, *Temporary) err[mach.base.fail.Fail]) err[mach.base.fail.Fail]
```

`write` fills a sibling temporary of `destination` through `fill`, which is
then renamed over it: a reader sees the previous file or the complete new
one, never a torn one, and a failed write leaves the previous file and no
temporary

