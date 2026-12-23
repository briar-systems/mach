[mach](../../README.md) / [compile](../README.md) / [cache](README.md) / **memo**

# mach.compile.cache.memo

the digest memo: the surface digests of a source text, remembered under the
sha-256 of that text, so a text the build has seen costs one hash and not
the lexing, walks and hashes its digests take. nothing about the file decides
anything: the text load read is hashed every build and only its digest finds
an entry. the memo lives at `<out>/.cache/digests`, a sealed file
(compile/cache/sealed), and belongs to one compiler identity, whose parser
decides the surface digests, so a memo written by another compiler reads as
empty. a stored memo holds the texts the build that stored it keyed. the
body is the 32-byte compiler digest, the entry count, then the entries. an
entry is the text's digest then the others in the order Digests holds them, every number
little endian

Source: [`src/compile/cache/memo.mach`](../../../../src/compile/cache/memo.mach)

Uses types from [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Digests`](#digests) | `rec` | what a source text digests to (compile/surface) |
| [`Memo`](#memo) | `rec` | the digest memo of one compiler identity |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty memo of a compiler |
| [`dnit`](#dnit) | release a memo's entries and index |
| [`lookup`](#lookup) | the surface digests remembered for a text |
| [`record`](#record) | remember the digests of a text, under its digest |
| [`load`](#load) | the memo stored at `file` |
| [`store`](#store) | write the memo to `file` when it would change: an entry was added or one went unused |

---

## Types

### Digests

```mach
pub rec Digests {
    content:         [32]u8;
    surface:         [32]u8;
    template:        [32]u8;
    template_placed: [32]u8;
    code:            [32]u8;
    code_placed:     [32]u8;
}
```

what a source text digests to (compile/surface)

| Field | Type | |
| :--- | :--- | :--- |
| `content` | `[32]u8` | its bytes, comments and layout among them |
| `surface` | `[32]u8` | its source without any function or test body |
| `template` | `[32]u8` | its template source |
| `template_placed` | `[32]u8` | its template source and where each token of it is |
| `code` | `[32]u8` | its source without its tests, and where each path that reads its own line is |
| `code_placed` | `[32]u8` | its source without its tests and where each token of it is |

### Memo

```mach
pub rec Memo {
    alloc:    *std.allocator.Allocator;
    compiler: [32]u8;
    entries:  Vector[Entry];
    index:    std.collections.map.Map[u64, u32];
    dirty:    bool;
}
```

the digest memo of one compiler identity

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the allocator holding the entries and the index |
| `compiler` | `[32]u8` | the digest of the compiler whose memo this is |
| `entries` | `Vector[Entry]` | the remembered digests in the order they were added |
| `index` | `std.collections.map.Map[u64, u32]` | each entry's index key to its position |
| `dirty` | `bool` | an entry was added since the memo was read or stored |

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator, compiler: *[32]u8) Memo
```

an empty memo of a compiler

| Parameter | |
| :--- | :--- |
| `a` | the allocator the memo's entries are kept in |
| `compiler` | the compiler's 32-byte digest, copied |
| **returns** | the memo, released with dnit |

### dnit

```mach
pub fun dnit(m: *Memo)
```

release a memo's entries and index

| Parameter | |
| :--- | :--- |
| `m` | the memo to release |

### lookup

```mach
pub fun lookup(m: *Memo, out: *Digests) bool
```

the surface digests remembered for a text

| Parameter | |
| :--- | :--- |
| `m` | the memo |
| `out` | holds the text's own digest in `content`, and the rest of its digests once found |
| **returns** | false when the memo holds none |

### record

```mach
pub fun record(m: *Memo, d: *Digests) err[mach.base.fail.Fail]
```

remember the digests of a text, under its digest

| Parameter | |
| :--- | :--- |
| `m` | the memo |
| `d` | the text's digests, copied. a text whose digest shares its head with another's is not remembered |
| **returns** | ok, or the allocator's refusal |

### load

```mach
pub fun load(a: *std.allocator.Allocator, compiler: *[32]u8, file: str) res[Memo, mach.base.fail.Fail]
```

the memo stored at `file`

| Parameter | |
| :--- | :--- |
| `a` | the allocator the memo's entries are kept in, which holds the file's bytes for the read |
| `compiler` | the compiler's 32-byte digest, copied |
| `file` | the path of the memo's file |
| **returns** | the memo, empty when there is none, it cannot be read or another compiler wrote it, or the allocator's refusal |

### store

```mach
pub fun store(m: *Memo, root: str, file: str) err[mach.base.fail.Fail]
```

write the memo to `file` when it would change: an entry was added or one went unused

| Parameter | |
| :--- | :--- |
| `m` | the memo, whose allocator the file's bytes pass through |
| `root` | the output root the file lies beneath |
| `file` | the path of the memo's file |
| **returns** | ok once the file holds the memo, or why it could not be written |

