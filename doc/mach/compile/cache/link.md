[mach](../../README.md) / [compile](../README.md) / [cache](README.md) / **link**

# mach.compile.cache.link

the link records of a cell: for each output a link wrote, by its canonical path, the key of the
link that wrote it, the sha-256 of the bytes it wrote, the files beyond its keyed inputs it read
or its diagnostics stand in, whether it read a file a search found and the diagnostics it
reported, which a build that skips the link reports again. a build that compiled nothing and keys
its link as the record of its output does skips the link when the file there still hashes to the
recorded digest. the records live at `<out>/.cache/link`, a sealed file (compile/cache/sealed)
written after the output they describe is in place, so an interrupted build leaves a record naming
the old bytes, never one naming bytes that were not written. the body is the record count, then
the records. a record is its path (length then bytes), its 32-byte link key, its 32-byte digest,
a byte that is one when the link read a file a search found, the encoded diagnostic store (length
then bytes, length zero for none), the count of the files it read and each file's path (length
then bytes), every number a little-endian u32

Source: [`src/compile/cache/link.mach`](../../../../src/compile/cache/link.mach)

Uses types from [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Written`](#written) | `rec` | what wrote the output at a path |
| [`Store`](#store) | `rec` | the link records of a cell |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty store |
| [`dnit`](#dnit) | release a store's records, their paths and their files |
| [`written`](#written-1) | what the record of `path` says wrote it |
| [`put`](#put) | set the record of `path` to `w` |
| [`load`](#load) | the store at `file` |
| [`store`](#store-1) | write the store to `file`, whatever changed: a link stores its records once, right after it put its own |

---

## Types

### Written

```mach
pub rec Written {
    key:         [32]u8;
    digest:      [32]u8;
    searched:    bool;
    reports:     *u8;
    reports_len: usize;
    files:       Vector[str];
}
```

what wrote the output at a path. a record owns its reports and files, and a caller lends them

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `[32]u8` | the link's key |
| `digest` | `[32]u8` | the sha-256 of the bytes it wrote |
| `searched` | `bool` | it read a file a search found |
| `reports` | `*u8` | the diagnostics it reported, as diagnostic.encode writes them, nil for none |
| `reports_len` | `usize` | their length in bytes |
| `files` | `Vector[str]` | the files its record depends on beyond its keyed inputs |

### Store

```mach
pub rec Store {
    alloc:   *std.allocator.Allocator;
    records: Vector[Record];
    index:   std.collections.map.Map[str, u32];
}
```

the link records of a cell

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the allocator owning every record's path, reports and files |
| `records` | `Vector[Record]` | the records in the order they were put |
| `index` | `std.collections.map.Map[str, u32]` | each recorded path to its record's position |

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator) Store
```

an empty store

| Parameter | |
| :--- | :--- |
| `a` | the allocator the store's records are kept in |
| **returns** | the store, released with dnit |

### dnit

```mach
pub fun dnit(st: *Store)
```

release a store's records, their paths and their files

| Parameter | |
| :--- | :--- |
| `st` | the store to release |

### written

```mach
pub fun written(st: *Store, path: str) opt[Written]
```

what the record of `path` says wrote it

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `path` | the output's canonical path |
| **returns** | what wrote it, its reports and files still the store's, none when no link is recorded there |

### put

```mach
pub fun put(st: *Store, path: str, w: *Written) err[mach.base.fail.Fail]
```

set the record of `path` to `w`

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `path` | the output's canonical path, copied |
| `w` | what wrote the output, its reports and files copied |
| **returns** | ok, or the allocator's refusal, which leaves the store as it was |

### load

```mach
pub fun load(a: *std.allocator.Allocator, file: str) res[Store, mach.base.fail.Fail]
```

the store at `file`

| Parameter | |
| :--- | :--- |
| `a` | the allocator the store's records are kept in |
| `file` | the path of the records' file |
| **returns** | the store, empty when there is none or it cannot be read, or the allocator's refusal |

### store

```mach
pub fun store(st: *Store, root: str, file: str) err[mach.base.fail.Fail]
```

write the store to `file`, whatever changed: a link stores its records once, right after it put its own

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `root` | the output root the file lies beneath |
| `file` | the path of the records' file |
| **returns** | ok once the file holds the store, or why it could not be written |

