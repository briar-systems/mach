[mach](../README.md) / [lower](README.md) / **debug**

# mach.lower.debug

the debug information of the object being built: the types its records name, described once each and
keyed alike in every module, the scopes of source blocks, and the functions, locals and globals the
source declares

Source: [`src/lower/debug.mach`](../../../src/lower/debug.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.lower.context`](context.md), [`mach.lower.value`](value.md), [`mach.session.stores`](../session/stores.md), [`mach.type.kind`](../type/kind.md).

| Functions | |
| :--- | :--- |
| [`debug_type_of`](#debug_type_of) | the debug type a debug record names for source type `tid` |
| [`state_directory`](#state_directory) | state the build's directory on the module's debug table, which names it as the unit's compilation directory |
| [`debug_own_types`](#debug_own_types) | the types this object describes for every other: each record, union and tag the module declares that the object emits the declaration of, the test object a `#[testing]` one and the normal object any other |
| [`debug_types_finish`](#debug_types_finish) | describe the types this object owns, then every pointee left waiting, then link the table |
| [`open_scope`](#open_scope) | open the debug scope of a source block that declares a local, inside the one being built in, where this lowering keeps debug information |
| [`describe_function`](#describe_function) | how the source declares the module's function `f`, which a debugger names it by, breaks on it by and reads its result by |
| [`emit_dbg_birth`](#emit_dbg_birth) | a source variable named at `name_span` begins: one held in a stack slot is bound to the slot, which describes it wherever it lives, and any other, a parameter, to its value from here on |
| [`describe_global`](#describe_global) | the source variable the module's global `g` is, named at `name_span` with source type `ty_sem`, which a debugger reads its type and declaration line from |

---

## Functions

### debug_type_of

```mach
pub fun debug_type_of(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) res[opt[mirl.ir.debug.record.Type], mach.base.fail.Fail]
```

the debug type a debug record names for source type `tid`. none when this lowering keeps
no debug information

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| **returns** | the debug type, or the refusal of its description |

### state_directory

```mach
pub fun state_directory(m: *mirl.ir.module.Module, s: *mach.session.stores.Stores, directory: mach.base.intern.StrId) err[mach.base.fail.Fail]
```

state the build's directory on the module's debug table, which names it as the unit's compilation directory

| Parameter | |
| :--- | :--- |
| `m` | the module |
| `s` | the stores |
| `directory` | the build's directory |
| **returns** | nothing, or the refusal of mirl's debug table |

### debug_own_types

```mach
pub fun debug_own_types(lc: *mach.lower.context.LowerContext) err[mach.base.fail.Fail]
```

the types this object describes for every other: each record, union and tag the module
declares that the object emits the declaration of, the test object a `#[testing]` one
and the normal object any other. a generic is described by its instances, in every
module that names one

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | nothing, or the refusal when a list cannot grow |

### debug_types_finish

```mach
pub fun debug_types_finish(lc: *mach.lower.context.LowerContext) err[mach.base.fail.Fail]
```

describe the types this object owns, then every pointee left waiting, then link the
table. a pointee holding by value an instance of an expansive generic the module
describes no value of is not described past its pointer, since such a generic has
unboundedly many instances behind its pointers: a record, union, tag or instance is
named by its key alone, as another object describes it, and any other is opaque

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | nothing, or the refusal of mirl's debug table |

### open_scope

```mach
pub fun open_scope(lc: *mach.lower.context.LowerContext) err[mach.base.fail.Fail]
```

open the debug scope of a source block that declares a local, inside the one being built in, where this lowering
keeps debug information

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context, whose builder stands at the block's opening location |
| **returns** | nothing, or the refusal of mirl's debug table. the caller puts back the scope it found |

### describe_function

```mach
pub fun describe_function(lc: *mach.lower.context.LowerContext, f: u32, name_span: mach.base.source.Span, result: mach.type.kind.TypeId) err[mach.base.fail.Fail]
```

how the source declares the module's function `f`, which a debugger names it by, breaks on it by and reads its
result by. nothing when this lowering keeps no debug information

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `f` | the function |
| `name_span` | where the source names it |
| `result` | the source type of its result, TYPE_NIL for none |
| **returns** | nothing, or the refusal of mirl's debug table or module |

### emit_dbg_birth

```mach
pub fun emit_dbg_birth(lc: *mach.lower.context.LowerContext, name_span: mach.base.source.Span, ty_sem: mach.type.kind.TypeId, param: opt[u32], val_v: mach.lower.value.Value,
    slot: opt[mach.lower.value.Value]) err[mach.base.fail.Fail]
```

a source variable named at `name_span` begins: one held in a stack slot is bound to the
slot, which describes it wherever it lives, and any other, a parameter, to its value
from here on. a local stands in the scope being built in, and a parameter in the function

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name_span` | where the source names it |
| `ty_sem` | its source type |
| `param` | its parameter position, none for a local |
| `val_v` | its value, bound where it has no slot |
| `slot` | its stack slot, none where it has none |
| **returns** | nothing, or the refusal of mirl's debug table or builder |

### describe_global

```mach
pub fun describe_global(lc: *mach.lower.context.LowerContext, g: u32, name_span: mach.base.source.Span, ty_sem: mach.type.kind.TypeId) err[mach.base.fail.Fail]
```

the source variable the module's global `g` is, named at `name_span` with source type
`ty_sem`, which a debugger reads its type and declaration line from. nothing when this
lowering keeps no debug information

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `g` | the global |
| `name_span` | where the source names it |
| `ty_sem` | its source type |
| **returns** | nothing, or the refusal of mirl's debug table or module |

