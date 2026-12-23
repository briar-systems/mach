[mach](../../README.md) / [type](../README.md) / [query](README.md) / **reach**

# mach.type.query.reach

what a type holds or reaches, each property a leaf predicate over the one type walk

Source: [`src/type/query/reach.mach`](../../../../src/type/query/reach.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.type`](../../type.md), [`mach.type.kind`](../kind.md), [`mach.type.query`](../query.md).

| Functions | |
| :--- | :--- |
| [`module_secret`](#module_secret) | whether any of a module's `len` resolved types reaches a secret |
| [`tag_value`](#tag_value) | whether `tid` holds a tag value in its own storage |
| [`abi_type`](#abi_type) | whether a value of `tid` is an ABI type or stores one, in the fields of an instance or of an aggregate no declaration names, or points at one |
| [`vector`](#vector) | whether `tid` holds a vector in its own storage, with the field tables built so far |
| [`generic_union`](#generic_union) | whether a generic union is reachable from `nominal`, through any member, element, pointee, parameter, argument or declaration a mention names |
| [`stores`](#stores) | whether a value of type `tid` stores one of record, union or tag `target` in its own bytes, through arrays, fields and the arguments a generic stores |

---

## Functions

### module_secret

```mach
pub fun module_secret(types: *mach.type.TypeInterner, facts: *mach.type.query.Facts, resolved: *mach.type.kind.TypeId, len: u32) res[bool, mach.base.fail.Fail]
```

whether any of a module's `len` resolved types reaches a secret

### tag_value

```mach
pub fun tag_value(types: *mach.type.TypeInterner, facts: *mach.type.query.Facts, tid: mach.type.kind.TypeId) res[bool, mach.base.fail.Fail]
```

whether `tid` holds a tag value in its own storage

### abi_type

```mach
pub fun abi_type(types: *mach.type.TypeInterner, facts: *mach.type.query.Facts, tid: mach.type.kind.TypeId) res[bool, mach.base.fail.Fail]
```

whether a value of `tid` is an ABI type or stores one, in the fields of an instance or of an
aggregate no declaration names, or points at one. a declared aggregate's own fields are its
declaration's to answer for

### vector

```mach
pub fun vector(q: *mach.type.query.Query, tid: mach.type.kind.TypeId) bool
```

whether `tid` holds a vector in its own storage, with the field tables built so far

### generic_union

```mach
pub fun generic_union(q: *mach.type.query.Query, nominal: mach.type.kind.TypeId) bool
```

whether a generic union is reachable from `nominal`, through any member, element,
pointee, parameter, argument or declaration a mention names

### stores

```mach
pub fun stores(q: *mach.type.query.Query, tid: mach.type.kind.TypeId, target: mach.type.kind.TypeId) bool
```

whether a value of type `tid` stores one of record, union or tag `target` in its own bytes,
through arrays, fields and the arguments a generic stores. an argument a generic holds only
behind a pointer, or not at all, is not stored, and an array of no elements stores its element,
since it takes its alignment

| Parameter | |
| :--- | :--- |
| `q` | the query |
| `tid` | the type asked about |
| `target` | the record, union or tag, or the generic one is declared by |
| **returns** | the answer, false once the query has failed |

