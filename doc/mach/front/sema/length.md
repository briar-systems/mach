[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **length**

# mach.front.sema.length

the length an open array takes at an instance: its formula worked out over the types the instance
puts in it, by the operators a compile-time evaluation applies to the same expression as syntax

the type queries put a fixed array in an open one's place wherever they substitute, in sema, in
lowering and on its threads, and hold no layout. each fact cache they work with holds the rule that
answers them instead (type_query.LengthRule), which `attach` states here

Source: [`src/front/sema/length.mach`](../../../../src/front/sema/length.mach)

Uses types from [`mach.front.ast.id`](../ast/id.md), [`mach.front.sema.context`](context.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.query.extent`](../../type/query/extent.md).

| Functions | |
| :--- | :--- |
| [`attach`](#attach) | states how the fact cache of `s` works out an open length: over its types, laid out by `laying` |
| [`detach`](#detach) | takes back what `attach` stated, once the laying it named is released |
| [`check_annotations_all`](#check_annotations_all) | refuses at its annotation every type of the module that holds an array whose length no array can have at the types an instance puts in it, and gives the annotation the error type, so nothing it types is refused again |
| [`check_annotation`](#check_annotation) | the check of one annotation at an instance's types, which skips the types the instance's other annotations reached |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `MAX` | `u64` | `0xFFFF_FFFF` | the longest array there is |

## Functions

### attach

```mach
pub fun attach(s: *mach.session.stores.Stores, laying: *mach.type.query.extent.Laying)
```

states how the fact cache of `s` works out an open length: over its types, laid out by `laying`

| Parameter | |
| :--- | :--- |
| `s` | the stores of a session or of a unit, which outlive the rule |
| `laying` | what the build lays its types out by, nil where it opened no target |

### detach

```mach
pub fun detach(s: *mach.session.stores.Stores)
```

takes back what `attach` stated, once the laying it named is released

### check_annotations_all

```mach
pub fun check_annotations_all(sc: *mach.front.sema.context.SemaContext)
```

refuses at its annotation every type of the module that holds an array whose length no array can
have at the types an instance puts in it, and gives the annotation the error type, so nothing it types
is refused again. a store with no open array has none

### check_annotation

```mach
pub fun check_annotation(sc: *mach.front.sema.context.SemaContext, ast_tid: mach.front.ast.id.TypeId)
```

the check of one annotation at an instance's types, which skips the types the instance's other
annotations reached

