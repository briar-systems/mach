[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **unsized**

# mach.front.sema.unsized

run-time arrays `[]T` and the records ending in one, which have no size

a run-time array is a gpu storage buffer's trailing array, whose length the program learns
only from the buffer bound at run time. it is spelled only as the last field of a record, and a
record ending in one is bound only as `gpu.storage`, on a target that has storage buffers.
neither has a size, so neither is ever a value: a local, a parameter, a result, a literal, an
assignment, an array element, a nested field, a type argument or the operand of `$size_of`.
a pointer to such a record is a pointer like any other. mach has no slice: a sequence whose
length the program sets is a pointer and a length

Source: [`src/front/sema/unsized.mach`](../../../../src/front/sema/unsized.mach)

Uses types from [`mach.base.source`](../../base/source.md), [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.sema.context`](context.md), [`mach.type.kind`](../../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Place`](#place) | `def` | where a `[]T` is spelled: the last field of a record, another field of one, or anywhere else |

| On `Place` | |
| :--- | :--- |
| [`PLACE_LAST`](#place), [`PLACE_FIELD`](#place), [`PLACE_OTHER`](#place) | |
| [`place_of`](#place_of) | where the type node `tid` stands: as a field of a declared or anonymous record, last or not, or anywhere else |
| [`report_place`](#report_place) | reports a `[]T` spelled at `place`, which is not the last field of a record |

| Functions | |
| :--- | :--- |
| [`unsized`](#unsized) | whether `t` has no size and so is never a value |
| [`refuse_value`](#refuse_value) | refuses `t` at `span` when it has no size, where `what` names the position that needs a value |
| [`check_decl`](#check_decl) | holds a function's parameters and result, and a module binding, to the rules of a type without size: never a parameter or result, and a binding only as `gpu.storage` on a target that has storage buffers |
| [`refuse_target`](#refuse_target) | refuses a run-time array met at `span` on a target with no gpu storage buffer to hold one |
| [`check_annotations_all`](#check_annotations_all) | reports each type annotation that holds a type without size where a size is needed: the element of an array, a field other than a record's trailing run-time array, a type argument, and a parameter or result of a function type |

---

## Place

```mach
pub def Place: u8
```

where a `[]T` is spelled: the last field of a record, another field of one, or anywhere else

| Name | Value | |
| :--- | :--- | :--- |
| `PLACE_LAST` | `0` |  |
| `PLACE_FIELD` | `1` |  |
| `PLACE_OTHER` | `2` |  |

### place_of

```mach
pub fun place_of(sc: *mach.front.sema.context.SemaContext, tid: mach.front.ast.id.TypeId) Place
```

where the type node `tid` stands: as a field of a declared or anonymous record, last or not, or
anywhere else

| Parameter | |
| :--- | :--- |
| `sc` | the sema context of the module being typed |
| `tid` | the `[]T` node |
| **returns** | its place |

### report_place

```mach
pub fun report_place(sc: *mach.front.sema.context.SemaContext, place: Place, span: mach.base.source.Span)
```

reports a `[]T` spelled at `place`, which is not the last field of a record

## Functions

### unsized

```mach
pub fun unsized(sc: *mach.front.sema.context.SemaContext, t: mach.type.kind.TypeId) bool
```

whether `t` has no size and so is never a value

### refuse_value

```mach
pub fun refuse_value(sc: *mach.front.sema.context.SemaContext, t: mach.type.kind.TypeId, span: mach.base.source.Span, what: str) bool
```

refuses `t` at `span` when it has no size, where `what` names the position that needs a value

| Parameter | |
| :--- | :--- |
| `sc` | the sema context of the module being typed |
| `t` | the type held there |
| `span` | where a refusal is reported |
| `what` | the position, as in "a local binding" |
| **returns** | true when `t` was refused |

### check_decl

```mach
pub fun check_decl(sc: *mach.front.sema.context.SemaContext, did: mach.front.ast.id.DeclId, d: *mach.front.ast.decl.Decl)
```

holds a function's parameters and result, and a module binding, to the rules of a type
without size: never a parameter or result, and a binding only as `gpu.storage` on a target
that has storage buffers

| Parameter | |
| :--- | :--- |
| `sc` | the sema context of the module being typed |
| `did` | the declaration's id |
| `d` | the declaration checked |

### refuse_target

```mach
pub fun refuse_target(sc: *mach.front.sema.context.SemaContext, span: mach.base.source.Span) bool
```

refuses a run-time array met at `span` on a target with no gpu storage buffer to hold one

| Parameter | |
| :--- | :--- |
| `sc` | the sema context of the module being typed |
| `span` | where a refusal is reported |
| **returns** | true when the target has none and the refusal was reported |

### check_annotations_all

```mach
pub fun check_annotations_all(sc: *mach.front.sema.context.SemaContext)
```

reports each type annotation that holds a type without size where a size is needed: the
element of an array, a field other than a record's trailing run-time array, a type argument,
and a parameter or result of a function type

| Parameter | |
| :--- | :--- |
| `sc` | the sema context of the module being typed |

