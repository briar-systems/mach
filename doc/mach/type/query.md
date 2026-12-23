[mach](../README.md) / [type](README.md) / **query**

# mach.type.query

questions about the types in the store whose answers derive from the field tables:
substitution, the deep properties, extent, secrecy agreement, containment and
expansiveness, each a module under this one. the facts worth keeping are cached in one
record that only this module reads or writes, stamped with the projection generation
they were derived under

Source: [`src/type/query.mach`](../../../src/type/query.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.report.phase`](../report/phase.md), [`mach.type`](../type.md), [`mach.type.kind`](kind.md), [`mach.type.scan`](scan.md).

| Type | | |
| :--- | :--- | :--- |
| [`Facts`](#facts) | `rec` | the cached facts: whether each decided generic is expansive, whether each nominal's fields mention a type parameter, and the length each open length came to, with the lengths being worked out and the rule they are worked out by |
| [`LengthRule`](#lengthrule) | `rec` | how an open array's length is worked out at an instance, which takes a layout and the operators of a compile-time evaluation, both above this module |
| [`Query`](#query) | `rec` | one question put to the store: what it reads, the facts it may consult and record, and where an internal failure lands |

| Functions | |
| :--- | :--- |
| [`facts_init`](#facts_init) | an empty fact cache |
| [`facts_dnit`](#facts_dnit) | release a fact cache |
| [`ended`](#ended) | whether the query has no answer, for nesting, a refusal of the input or an internal failure, so a walk under it has nothing left to do |
| [`descend`](#descend) | whether a walk that builds types may descend another level: false once the stack has no room left, which refuses the query and unwinds every walk under it |
| [`nesting`](#nesting) | the refusal of a query whose walk ran out of stack |
| [`pending_fields`](#pending_fields) | the refusal of a query that needed fields still being decided |
| [`answer`](#answer) | a query's answer, or the internal failure it met, or its refusal of the input |
| [`settled`](#settled) | a query that answers nothing but whether it met an internal failure or refused the input |
| [`refused`](#refused) | record an allocation failure as the query's internal failure |
| [`failed`](#failed) | record a failure as the query's internal failure |
| [`inherit`](#inherit) | a failure a query asked under this one returned: its refusal of the input is this query's, and any other failure is internal |
| [`scan_begin`](#scan_begin) | opens `scan` over the store; false, with the failure recorded, when it cannot |
| [`scan_end`](#scan_end) | close a scan and every scan opened inside it |
| [`scan_fresh`](#scan_fresh) | whether `scan` meets `tid` for the first time; a mark that cannot be recorded is a failure and reads as already seen, so no walk descends past it |
| [`expansive_get`](#expansive_get) | the recorded verdict on whether generic nominal `nominal` is expansive, none while undecided |
| [`expansive_set`](#expansive_set) | records a verdict once; a nominal already decided keeps its first |
| [`mentions_get`](#mentions_get) | the recorded answer to whether `nominal`'s fields mention a type parameter |
| [`mentions_set`](#mentions_set) | record whether a nominal's fields mention a type parameter, replacing any earlier answer |
| [`length_count`](#length_count) | the length an open length comes to at the types it measures, worked out once per projection |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LENGTH_CYCLE_MSG` | `str` | `"an array length measures a type whose own layout holds the array. break the cycle with a literal length"` | the refusal of an open length that measures a type holding the array it is the length of |

## Types

### Facts

```mach
pub rec Facts {
    generation: u64;
    expansive:  std.collections.map.Map[mach.type.kind.TypeId, bool];
    mentions:   std.collections.map.Map[mach.type.kind.TypeId, bool];
    lengths:    std.collections.map.Map[mach.type.kind.TypeId, u32];
    counting:   Vector[mach.type.kind.TypeId];
    rule:       LengthRule;
}
```

the cached facts: whether each decided generic is expansive, whether each nominal's fields
mention a type parameter, and the length each open length came to, with the lengths being worked
out and the rule they are worked out by. a lookup under a later generation drops them first. a store is
shared by the tables over one base, the session's or the one lent to the thread a layer works on,
so it keeps facts only of the types every such table names alike (type.memo_keyed)

### LengthRule

```mach
pub rec LengthRule {
    stores: ptr;
    laying: ptr;
    count:  fun(*LengthRule, *Query, mach.type.kind.TypeId) opt[u32];
    reader: ptr;
    ready:  fun(ptr, mach.type.kind.TypeId) bool;
}
```

how an open array's length is worked out at an instance, which takes a layout and the operators of
a compile-time evaluation, both above this module. mach.front.sema.length states it, and a cache
whose build opened no target has none

| Field | Type | |
| :--- | :--- | :--- |
| `stores` | `ptr` | the stores whose types are measured, which only `count` reads |
| `laying` | `ptr` | what the build lays its types out by, which only `count` reads |
| `count` | `fun(*LengthRule, *Query, mach.type.kind.TypeId) opt[u32]` | the length an open length comes to, none while it waits for a type parameter or with the query refused |
| `reader` | `ptr` | what `ready` works with, set while a module is being typed |
| `ready` | `fun(ptr, mach.type.kind.TypeId) bool` | elaborates what measuring a type reads, false when its layout is still being decided. nil once every module is typed |

### Query

```mach
pub rec Query {
    types:  *mach.type.TypeInterner;
    facts:  *Facts;
    status: *mach.report.phase.PhaseStatus;
    # a walk that builds types met one nested deeper than the stack lets it descend, so
    # the query has no answer and refuses the input (`nesting`), which the node that asked
    # reports
    nested: bool;
    # what a walk met that refuses the input for any other reason, as an array's length at an
    # instance no array can have, which the node that asked reports too
    refusal: opt[mach.base.fail.Fail];
}
```

one question put to the store: what it reads, the facts it may consult and record, and
where an internal failure lands

## Functions

### facts_init

```mach
pub fun facts_init(a: *std.allocator.Allocator) Facts
```

an empty fact cache

| Parameter | |
| :--- | :--- |
| `a` | the allocator its maps are held in |
| **returns** | the cache, released by facts_dnit |

### facts_dnit

```mach
pub fun facts_dnit(f: *Facts)
```

release a fact cache

| Parameter | |
| :--- | :--- |
| `f` | the cache |

### ended

```mach
pub fun ended(q: *Query) bool
```

whether the query has no answer, for nesting, a refusal of the input or an internal failure, so
a walk under it has nothing left to do

### descend

```mach
pub fun descend(q: *Query) bool
```

whether a walk that builds types may descend another level: false once the stack has no
room left, which refuses the query and unwinds every walk under it

### nesting

```mach
pub fun nesting() mach.base.fail.Fail
```

the refusal of a query whose walk ran out of stack

### pending_fields

```mach
pub fun pending_fields() mach.base.fail.Fail
```

the refusal of a query that needed fields still being decided

### answer

```mach
pub fun answer[T](q: *Query, value: T) res[T, mach.base.fail.Fail]
```

a query's answer, or the internal failure it met, or its refusal of the input

### settled

```mach
pub fun settled(q: *Query) err[mach.base.fail.Fail]
```

a query that answers nothing but whether it met an internal failure or refused the input

### refused

```mach
pub fun refused(q: *Query, e: std.allocator.Error)
```

record an allocation failure as the query's internal failure

| Parameter | |
| :--- | :--- |
| `q` | the query |
| `e` | the allocator's error |

### failed

```mach
pub fun failed(q: *Query, f: mach.base.fail.Fail)
```

record a failure as the query's internal failure

| Parameter | |
| :--- | :--- |
| `q` | the query |
| `f` | the failure |

### inherit

```mach
pub fun inherit(q: *Query, f: mach.base.fail.Fail)
```

a failure a query asked under this one returned: its refusal of the input is this query's,
and any other failure is internal

### scan_begin

```mach
pub fun scan_begin(q: *Query, scan: *mach.type.scan.Scan) bool
```

opens `scan` over the store; false, with the failure recorded, when it cannot

### scan_end

```mach
pub fun scan_end(q: *Query, scan: *mach.type.scan.Scan)
```

close a scan and every scan opened inside it

| Parameter | |
| :--- | :--- |
| `q` | the query |
| `scan` | the scan |

### scan_fresh

```mach
pub fun scan_fresh(q: *Query, scan: *mach.type.scan.Scan, tid: mach.type.kind.TypeId) bool
```

whether `scan` meets `tid` for the first time; a mark that cannot be recorded is a
failure and reads as already seen, so no walk descends past it

### expansive_get

```mach
pub fun expansive_get(q: *Query, nominal: mach.type.kind.TypeId) opt[bool]
```

the recorded verdict on whether generic nominal `nominal` is expansive, none while undecided

### expansive_set

```mach
pub fun expansive_set(q: *Query, nominal: mach.type.kind.TypeId, expansive: bool)
```

records a verdict once; a nominal already decided keeps its first

### mentions_get

```mach
pub fun mentions_get(q: *Query, nominal: mach.type.kind.TypeId) opt[bool]
```

the recorded answer to whether `nominal`'s fields mention a type parameter

### mentions_set

```mach
pub fun mentions_set(q: *Query, nominal: mach.type.kind.TypeId, mentions: bool)
```

record whether a nominal's fields mention a type parameter, replacing any earlier answer

| Parameter | |
| :--- | :--- |
| `q` | the query |
| `nominal` | the nominal |
| `mentions` | the answer |

### length_count

```mach
pub fun length_count(q: *Query, length: mach.type.kind.TypeId) opt[u32]
```

the length an open length comes to at the types it measures, worked out once per projection

| Parameter | |
| :--- | :--- |
| `q` | the query, refused when no array can have the length |
| `length` | the instance of a formula an open array's length is |
| **returns** | the length, none while it waits for a type parameter or once the query ended |

