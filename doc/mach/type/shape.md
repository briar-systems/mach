[mach](../README.md) / [type](README.md) / **shape**

# mach.type.shape

the mirl shape of a source type: the one place mach decides how a type is held in mirl's
type table, which lowering interns into its module's table and sema into the table it lays
types out over, so the size sema answers and the type codegen builds cannot disagree

a record or union is its fields in order at the alignment and packing it declares, a tag
its discriminator then a union of payloads per area its placement gives, an opaque abi
type a structure of its bytes at its alignment. what reaching a member type means,
substitution, a memo, a cycle on the path, and how a tag's cases are placed, is the
caller's, through `Reach`

Source: [`src/type/shape.mach`](../../../src/type/shape.mach)

Uses types from [`mach.base.float`](../base/float.md), [`mach.type`](../type.md), [`mach.type.kind`](kind.md), [`mach.type.prim`](prim.md).

| Type | | |
| :--- | :--- | :--- |
| [`Unshaped`](#unshaped) | `tag` | why a source type has no shape |
| [`Reach`](#reach) | `rec` | how a caller reaches what the shape of a type is made of |
| [`Carried`](#carried) | `rec` | where a tag holds the payload of a case |
| [`Placement`](#placement) | `rec` | how a tag's cases share bytes: two cases share an area only where they agree on the secrecy of every byte both cover, which mach.type.query.areas decides for the target |

| Functions | |
| :--- | :--- |
| [`physical_space`](#physical_space) | the address space whose pointers the target models as addresses where its pointers name a storage class each, as spir-v's PhysicalStorageBuffer, none on a target whose pointers are all addresses or that models none |
| [`pointer_space`](#pointer_space) | the address space a source pointer is held in, which lowering builds and sema lays out alike: the physical one where the target's pointers name a storage class each, since memory holds no logical pointer, and the default space elsewhere (types.md, "pointers on spir-v") |
| [`host_space`](#host_space) | the address space whose layout a program's own questions of a type are answered by, `$size_of` and its kin and the bytes of a constant: a storage buffer's where the target's pointers name a storage class each, which lays a type out as the host that shares it does, and the default space elsewhere |
| [`integer`](#integer) | a signless integer of `bits`, rounded up to a width mirl holds |
| [`format`](#format) | mirl's format of a float format, binary64 where none is stated |
| [`format_from`](#format_from) | the float format mirl's format is |
| [`scalar`](#scalar) | an integer or float primitive |
| [`opaque`](#opaque) | an opaque type of `size` bytes at the alignment `align` |
| [`of`](#of) | the shape of the source type `tid`, its secrecy and its substitution already the caller's |
| [`carried`](#carried-1) | where case `i` holds its payload, none for a case with no payload |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TAG_DISCRIMINANT` | `u32` | `0` | the member of a tag's structure that holds its discriminator |
| `TAG_AREA` | `u32` | `1` |  |
| `NO_AREA` | `u32` | `0` |  |

## Types

### Unshaped

```mach
pub tag Unshaped: u8 {
    member;
    unknown;
    empty_tag;
    discriminator;
    table: mirl.ir.type.table.Error;
    alloc: std.allocator.Error;
    placement;
}
```

why a source type has no shape

| Case | Payload | |
| :--- | :--- | :--- |
| `member` |  | reaching a member type refused it, the caller's reason held by its context |
| `unknown` |  | a kind that has no shape: a type parameter, a pack, an unresolved nominal |
| `empty_tag` |  | a tag with no cases |
| `discriminator` |  | a tag with no discriminator type |
| `table` | `mirl.ir.type.table.Error` | mirl's type table refused a type |
| `alloc` | `std.allocator.Error` | no storage for a member list |
| `placement` |  | placing a tag's cases was refused, the caller's reason held by its context |

### Reach

```mach
pub rec Reach[T] {
    ctx:     *T;
    member:  fun(*T, mach.type.kind.TypeId) opt[Type];
    handle:  fun(*T, *mach.type.Type) opt[Type];
    place:   fun(*T, mach.type.kind.TypeId) opt[Placement];
    pointer: Type;
}
```

how a caller reaches what the shape of a type is made of

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `*T` | the caller's context |
| `member` | `fun(*T, mach.type.kind.TypeId) opt[Type]` | the type of a member, element or payload, interned in the same table, none when the caller refuses it with a reason it holds |
| `handle` | `fun(*T, *mach.type.Type) opt[Type]` | the type of a target handle |
| `place` | `fun(*T, mach.type.kind.TypeId) opt[Placement]` | the placement of a tag's cases, none when the caller refuses it with a reason it holds |
| `pointer` | `Type` | the type a pointer is held in, a pointer into `pointer_space` of the target |

### Carried

```mach
pub rec Carried {
    area:   u32;
    member: u32;
}
```

where a tag holds the payload of a case

| Field | Type | |
| :--- | :--- | :--- |
| `area` | `u32` | the member of the tag's structure that is the union of the payloads it shares, NO_AREA for a case with no payload |
| `member` | `u32` | the member of that union the payload is laid out as |

### Placement

```mach
pub rec Placement {
    cases: Slice[Carried];
    areas: u32;
}
```

how a tag's cases share bytes: two cases share an area only where they agree on the
secrecy of every byte both cover, which mach.type.query.areas decides for the target

| Field | Type | |
| :--- | :--- | :--- |
| `cases` | `Slice[Carried]` | where each case's payload is held, in case order |
| `areas` | `u32` | the count of areas |

## Functions

### physical_space

```mach
pub fun physical_space(target: *mirl.target.record.Target) opt[u32]
```

the address space whose pointers the target models as addresses where its pointers name a storage class each, as
spir-v's PhysicalStorageBuffer, none on a target whose pointers are all addresses or that models none

### pointer_space

```mach
pub fun pointer_space(target: *mirl.target.record.Target) u32
```

the address space a source pointer is held in, which lowering builds and sema lays out alike: the physical one
where the target's pointers name a storage class each, since memory holds no logical pointer, and the default
space elsewhere (types.md, "pointers on spir-v")

### host_space

```mach
pub fun host_space(target: *mirl.target.record.Target) u32
```

the address space whose layout a program's own questions of a type are answered by, `$size_of` and its kin and the
bytes of a constant: a storage buffer's where the target's pointers name a storage class each, which lays a type out
as the host that shares it does, and the default space elsewhere. a tag's payloads share their bytes in it, where a
shader's own storage places them one after another (mirl.target.capability.Rules)

### integer

```mach
pub fun integer(t: *mirl.ir.type.table.Table, bits: u32) res[Type, Unshaped]
```

a signless integer of `bits`, rounded up to a width mirl holds

### format

```mach
pub fun format(fmt: mach.base.float.Format) mirl.ir.type.format.Format
```

mirl's format of a float format, binary64 where none is stated

### format_from

```mach
pub fun format_from(f: mirl.ir.type.format.Format) mach.base.float.Format
```

the float format mirl's format is

| Parameter | |
| :--- | :--- |
| `f` | mirl's format |
| **returns** | its row of mach.base.float, FORMAT_NONE for one no float type has |

### scalar

```mach
pub fun scalar(t: *mirl.ir.type.table.Table, d: mach.type.prim.PrimDesc) res[Type, Unshaped]
```

an integer or float primitive

### opaque

```mach
pub fun opaque(t: *mirl.ir.type.table.Table, size: u32, align: u32) res[Type, Unshaped]
```

an opaque type of `size` bytes at the alignment `align`

### of

```mach
pub fun of[T](t: *mirl.ir.type.table.Table, ti: *mach.type.TypeInterner, tid: mach.type.kind.TypeId, r: *Reach[T]) res[Type, Unshaped]
```

the shape of the source type `tid`, its secrecy and its substitution already the caller's.
a nil type is an empty structure

### carried

```mach
pub fun carried(p: Placement, i: u32) opt[Carried]
```

where case `i` holds its payload, none for a case with no payload

