[mach](../../README.md) / [compile](../README.md) / [cache](README.md) / **objects**

# mach.compile.cache.objects

what a cell's builds wrote into `obj/`: for each object, by its path under `obj/`, the sha-256 of
its bytes as they were written and where among them its cache record (compile/cache/record) lies,
so a restore reads the record without decoding the object. a restored object must be the object
that was written, so a restore hashes the bytes it reads and reuses the object only when they
match what its path's entry holds. an object with no entry, or whose bytes differ, is rebuilt. the
digests live at `<out>/.cache/objects`, a sealed file (compile/cache/sealed) written after the
objects they describe are in place, so an interrupted build leaves an entry that names the old
bytes or none, never one naming bytes that were not written. the body is the entry count, then
the entries. an entry is its path (length then bytes), its 32-byte digest, the 32-byte digest of the owners it was
held to, then the offset and the length of its record, every number a little-endian u32

Source: [`src/compile/cache/objects.mach`](../../../../src/compile/cache/objects.mach)

Uses types from [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Written`](#written) | `rec` | an object as it was written |
| [`Store`](#store) | `rec` | the objects of a cell |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty store |
| [`dnit`](#dnit) | release a store's entries and their paths |
| [`written`](#written-1) | the object written at `path` under `obj/`, none when no build recorded one |
| [`put`](#put) | record the object written at `path` under `obj/`, in place of what was recorded there |
| [`hold`](#hold) | record that the object written at `path` under `obj/` was held to `owners`, where a build recorded one |
| [`load`](#load) | the store at `file` |
| [`store`](#store-1) | write the store to `file` when an entry changed |

---

## Types

### Written

```mach
pub rec Written {
    digest:     [32]u8;
    owners:     [32]u8;
    record:     u32;
    record_len: u32;
}
```

an object as it was written

| Field | Type | |
| :--- | :--- | :--- |
| `digest` | `[32]u8` | the sha-256 of its bytes |
| `owners` | `[32]u8` | the digest of who owns each instance the build's objects share (compile/ownership) that the object was last held to, all zero where a build shares none. objects held to one digest link together, and ones held to two have not been held to each other |
| `record` | `u32` | the offset of its cache record in them |
| `record_len` | `u32` | the record's length, 0 for an object that carries none |

### Store

```mach
pub rec Store {
    alloc:   *std.allocator.Allocator;
    entries: Vector[Entry];
    index:   std.collections.map.Map[str, u32];
    dirty:   bool;
}
```

the objects of a cell

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the allocator owning every entry's path |
| `entries` | `Vector[Entry]` | each recorded object, in the order they were put |
| `index` | `std.collections.map.Map[str, u32]` | each recorded path to its entry's position |
| `dirty` | `bool` | an entry changed since the store was read or stored |

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator) Store
```

an empty store

| Parameter | |
| :--- | :--- |
| `a` | the allocator the store's entries are kept in |
| **returns** | the store, released with dnit |

### dnit

```mach
pub fun dnit(st: *Store)
```

release a store's entries and their paths

| Parameter | |
| :--- | :--- |
| `st` | the store to release |

### written

```mach
pub fun written(st: *Store, path: str) opt[Written]
```

the object written at `path` under `obj/`, none when no build recorded one

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `path` | the object's path under `obj/` |
| **returns** | what it was written as |

### put

```mach
pub fun put(st: *Store, path: str, as: *Written) err[mach.base.fail.Fail]
```

record the object written at `path` under `obj/`, in place of what was recorded there

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `path` | the object's path under `obj/`, copied |
| `as` | what it was written as, copied |
| **returns** | ok, or the allocator's refusal, which leaves the store as it was |

### hold

```mach
pub fun hold(st: *Store, path: str, owners: *[32]u8)
```

record that the object written at `path` under `obj/` was held to `owners`, where a build recorded one

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `path` | the object's path under `obj/` |
| `owners` | the digest of the owners (Written) |

### load

```mach
pub fun load(a: *std.allocator.Allocator, file: str) res[Store, mach.base.fail.Fail]
```

the store at `file`

| Parameter | |
| :--- | :--- |
| `a` | the allocator the store's entries are kept in |
| `file` | the path of the digests' file |
| **returns** | the store, empty when there is none or it cannot be read, or the allocator's refusal |

### store

```mach
pub fun store(st: *Store, root: str, file: str) err[mach.base.fail.Fail]
```

write the store to `file` when an entry changed

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `root` | the output root the file lies beneath |
| `file` | the path of the digests' file |
| **returns** | ok once the file holds the store, or why it could not be written |

