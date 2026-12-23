[mach](../../README.md) / [compile](../README.md) / [cache](README.md) / **sealed**

# mach.compile.cache.sealed

the sealed file each store under `<out>/.cache` lives in: a magic naming the store and its layout,
the store's body, then the sha-256 of everything before it. a file that is missing, truncated,
damaged or of another layout reads as no store, so its reader starts empty and what it described
is built again. a file is written whole through a sibling temporary, so an interrupted build
leaves the old one. what the body holds is the store's own

Source: [`src/compile/cache/sealed.mach`](../../../../src/compile/cache/sealed.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.wire`](../../base/wire.md).

| Functions | |
| :--- | :--- |
| [`load`](#load) | read the sealed file at `file` into `value` |
| [`store`](#store) | write `value` to `file` as a sealed file, replacing what stands there |

---

## Functions

### load

```mach
pub fun load[T](a: *std.allocator.Allocator, magic: u32, file: str, value: *T, take: fun(*mach.base.wire.Source, *T) err[mach.base.fail.Fail]) res[bool, mach.base.fail.Fail]
```

read the sealed file at `file` into `value`

| Parameter | |
| :--- | :--- |
| `[T]` | the store |
| `a` | holds the file's bytes for the read |
| `magic` | the magic the file has to begin with |
| `file` | the file's path |
| `value` | the store the body is taken into, empty on entry |
| `take` | takes the body into the store, rejecting the source where it holds no store. it is not called for a file that is missing or whose seal does not hold |
| **returns** | whether `value` is the whole store the file holds, or the first refusal of `take`. where it is not, `value` holds what was taken so far and is the caller's to empty |

### store

```mach
pub fun store[T](a: *std.allocator.Allocator, magic: u32, root: str, file: str, value: *T, put: fun(*mach.base.wire.Sink, *T)) err[mach.base.fail.Fail]
```

write `value` to `file` as a sealed file, replacing what stands there

| Parameter | |
| :--- | :--- |
| `[T]` | the store |
| `a` | holds the file's bytes for the write and the text of a refusal |
| `magic` | the magic the file begins with |
| `root` | the output root, beneath which the file's directory is made |
| `file` | the file's path |
| `value` | the store |
| `put` | puts the store's body, the same bytes each time it is called |
| **returns** | ok once the file is in place, or why it could not be written, the old file left as it was |

