[mach](../../README.md) / [compile](../README.md) / [cache](README.md) / **record**

# mach.compile.cache.record

the record an `obj/` object carries for the object cache in its `.mach.cache`
section: the key the object was built under and what the engine reads from a
module's lowered unit besides its object, so a module whose object is reused
never has to lower. the object itself is what mink reads back from the file.
the layout is `"MCRC"`, the 32-byte key, the 32-byte digest of the sources
outside the module its warnings are placed in, zero when they place nothing
there, the 32-byte digest of the import pins its link claims are stated from
(compile/claims, pins_digest), the count of the names it refers to and the
hash of each, a little-endian u64 (compile/claims, references), the count of
the modules whose offers it read and per module its name and its 32-byte
offer key, the test count, then per test its qualified name and its line, then the
length and bytes of the module's warnings (compile/cache encodes them), then
the count of the symbols the module defines for its test object to declare
and per symbol its name, then the count of the instances the object holds a
copy of and per instance its symbol, its 32-byte key and the count and names
of the modules it reads, then the length and bytes of the module's offer of
its bodies and of the names it offers (compile/offer), then the count and
names of the modules its offer refers to, then a byte, 1 where the offer
holds an `inline("always")` function, every number a little-endian u32
and every name its length then its bytes

Source: [`src/compile/cache/record.mach`](../../../../src/compile/cache/record.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md).

| Type | | |
| :--- | :--- | :--- |
| [`TestFact`](#testfact) | `rec` | a test the module declares, as its object's record keeps it |
| [`Facts`](#facts) | `rec` | what the engine reads from a module's lowered unit besides its object, owned by the allocator that decoded or built them and released with facts_dnit |
| [`Bound`](#bound) | `rec` | a module whose offer the object's unit read |
| [`Copy`](#copy) | `rec` | an instance the object holds a copy of |
| [`Record`](#record) | `rec` | an object's cache record |

| Functions | |
| :--- | :--- |
| [`facts_dnit`](#facts_dnit) | release recorded facts; nil facts hold nothing |
| [`record_dnit`](#record_dnit) | release a record; a nil record holds nothing |
| [`encode`](#encode) | the record of an object, as `decode` reads it back |
| [`decode`](#decode) | read an object's record back |

---

## Types

### TestFact

```mach
pub rec TestFact {
    name: mach.base.intern.StrId;
    line: u32;
}
```

a test the module declares, as its object's record keeps it

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the test's qualified name |
| `line` | `u32` | the line the test is declared on |

### Facts

```mach
pub rec Facts {
    # the digest of the sources other than the module's own the object's warnings
    # are placed in, all zero when they place nothing there: an instance the object
    # holds reports into its generic's source, which the object's key does not
    # cover, and its recorded warnings stand only for the sources they name
    source: [32]u8;
    # the digest of the pins the object's link claims are stated from, all zero when it states
    # none: a pin may stand in a module this one never imports, which its key does not cover
    pins: [32]u8;
    # the digest of the shared instances the module asks for and who owns each (compile/ownership), all zero where the
    # build shares none: an instance moves to another owner by an edit to a module this one may never import
    owners: [32]u8;
    # the hash of every name the object refers to outside itself, ascending, which its claims depend on, so a
    # restore finds the pins it depends on without the object: none where the unit has no link entry
    # (compile/claims, references)
    refs:      *u64;
    ref_count: u32;
    # every module whose offer the object's unit read, under the key the offer had and the instances the module owned
    # when the object was built: which bodies it bound follows from these alone, so the object stands only while each
    # keys and owns the same
    bound:       *Bound;
    bound_count: u32;
    tests:       *TestFact;
    test_count:  u32;
    # the diagnostics short of errors building the module reported, which a
    # build that reuses the object reports again
    warnings:     *u8;
    warnings_len: u32;
    # every symbol the module defines under a binding other objects see, which its test object
    # declares instead: kept for a module that declares tests, none otherwise
    defined:       *mach.base.intern.StrId;
    defined_count: u32;
    # every instance the object holds a copy of, under the key it had when the object was built:
    # the object stands only while each keys the same
    copies:      *Copy;
    copy_count:  u32;
    copy_reads:  *mach.base.intern.StrId;
    reads_count: u32;
    # the module's offer of its bodies to its importers' inliners and its names list (mirl.opt.offer), which a
    # restored module offers as its lowering did. empty when it offers none
    offer:       *u8;
    offer_len:   u32;
    offered:     *u8;
    offered_len: u32;
    # the modules whose declarations the offer's bodies name, whose offers an importer binding them reads next
    referred:       *mach.base.intern.StrId;
    referred_count: u32;
    # the offer holds an `inline("always")` function, so it is read however far on its module lies
    always: bool;
}
```

what the engine reads from a module's lowered unit besides its object, owned by the allocator
that decoded or built them and released with facts_dnit

| Field | Type | |
| :--- | :--- | :--- |
| `tests` | `*TestFact` | the module's tests, test_count of them |
| `copy_reads` | `*mach.base.intern.StrId` | the modules the copies read, reads_count names, each copy a run of them |

### Bound

```mach
pub rec Bound {
    name:   mach.base.intern.StrId;
    key:    [32]u8;
    owners: [32]u8;
}
```

a module whose offer the object's unit read

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the module's qualified name |
| `key` | `[32]u8` | its offer's key when the object was built (compile/cache, key_module), all zero, which never stands, for a module that had none |
| `owners` | `[32]u8` | the `owners` digest the module had then |

### Copy

```mach
pub rec Copy {
    name:  mach.base.intern.StrId;
    key:   [32]u8;
    first: u32;
    count: u32;
}
```

an instance the object holds a copy of

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | its symbol |
| `key` | `[32]u8` | its key when the object was built (compile/cache, instance_key) |
| `first` | `u32` | where the modules it reads begin in `copy_reads`, its declaring module first |
| `count` | `u32` | how many it reads |

### Record

```mach
pub rec Record {
    key:   [32]u8;
    facts: Facts;
}
```

an object's cache record

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `[32]u8` | the key the object was built under |
| `facts` | `Facts` | what the module lowered to besides its object |

## Functions

### facts_dnit

```mach
pub fun facts_dnit(alloc: *std.allocator.Allocator, f: *Facts)
```

release recorded facts; nil facts hold nothing

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator that holds them |
| `f` | the facts, left holding nothing but the digests of `source` and `pins` |

### record_dnit

```mach
pub fun record_dnit(alloc: *std.allocator.Allocator, r: *Record)
```

release a record; a nil record holds nothing

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator that holds its facts |
| `r` | the record |

### encode

```mach
pub fun encode(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, key: *[32]u8, facts: *Facts,
    out_bytes: **u8, out_len: *u32) err[mach.base.fail.Fail]
```

the record of an object, as `decode` reads it back

| Parameter | |
| :--- | :--- |
| `alloc` | holds the bytes, which are the caller's |
| `itn` | holds the names of `facts` |
| `key` | the key the object is built under |
| `facts` | what its module lowered to besides the object |
| `out_bytes` | receives the record, nil on a failure |
| `out_len` | receives its length |
| **returns** | ok, or why it could not be written |

### decode

```mach
pub fun decode(alloc: *std.allocator.Allocator, itn: *mach.base.intern.Interner, bytes: *u8, len: usize) res[opt[Record], mach.base.fail.Fail]
```

read an object's record back

| Parameter | |
| :--- | :--- |
| `alloc` | owns the record's facts |
| `itn` | interns the names it holds |
| `bytes` | the bytes of the object's record section, nil where it has none |
| `len` | how many |
| **returns** | the record, none when it is missing, truncated or malformed, as an object whose record cannot be read is not reused, or the allocator's refusal |

