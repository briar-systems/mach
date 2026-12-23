[mach](../../README.md) / [front](../README.md) / [load](README.md) / **declared**

# mach.front.load.declared

what a constant's declared type tells a load, which has syntax and no types

a gate computes with the width and sign the program declared, so a type is followed through its
`def`s, across `use` and `fwd`, to the primitive its chain ends at. the modules a chain leads
through are read through `Modules`, which the loader answers, so nothing here loads or decides.

Source: [`src/front/load/declared.mach`](../../../../src/front/load/declared.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.comptime.value`](../comptime/value.md), [`mach.session.module`](../../session/module.md).

| Type | | |
| :--- | :--- | :--- |
| [`Member`](#member) | `rec` | a name of a module's public surface |
| [`Meaning`](#meaning) | `tag` | what a name at a module's scope means to a type that names it |
| [`Modules`](#modules) | `rec` | the modules a walk reads, as the loader holds them |
| [`Walk`](#walk) | `rec` | one walk from a declared type to the type its chain ends at |
| [`End`](#end) | `tag` | how a declared type ends |
| [`Reading`](#reading) | `tag` | how a constant's declared type reads its initializer |

| Functions | |
| :--- | :--- |
| [`walk`](#walk-1) | a walk that has read nothing |
| [`dnit`](#dnit) | release what a walk holds |
| [`reading`](#reading-1) | how the declared type `ty` of a constant reads its value: a primitive's name as spelled, and any other name as its `def` chain ends, whose steps `w` keeps for `value` |
| [`expected`](#expected) | the type a reading gives the initializer to be evaluated at |
| [`value`](#value) | the value a constant holds |
| [`type_end`](#type_end) | how the declared type `ty` of module `mid` ends: a `def` chain is followed across `use` and `fwd` to the type it names, and a `^` is looked through |
| [`secret`](#secret) | whether a declared type holds a secret as far as its syntax shows: a `^` in its spelling, in a type argument, an element, or a field or case of a type it names, followed through `def`s across `use` and `fwd` |
| [`non_integer_message`](#non_integer_message) | the message that refuses a gate a constant whose type is no integer, naming the chain the walk followed to it |

---

## Types

### Member

```mach
pub rec Member {
    module: mach.session.module.ModuleId;
    name:   mach.base.intern.StrId;
}
```

a name of a module's public surface

| Field | Type | |
| :--- | :--- | :--- |
| `module` | `mach.session.module.ModuleId` | the module |
| `name` | `mach.base.intern.StrId` | the name |

### Meaning

```mach
pub tag Meaning: u8 {
    none;
    definition: mach.front.ast.id.TypeId;
    nominal:    mach.front.ast.id.DeclId;
    module:     mach.session.module.ModuleId;
    member:     Member;
}
```

what a name at a module's scope means to a type that names it

| Case | Payload | |
| :--- | :--- | :--- |
| `none` |  | nothing a type is read through |
| `definition` | `mach.front.ast.id.TypeId` | a `def`, by the type it names |
| `nominal` | `mach.front.ast.id.DeclId` | a `rec`, `uni`, `tag` or `fun`, by its declaration |
| `module` | `mach.session.module.ModuleId` | a module an import binds |
| `member` | `Member` | a name of another module an import binds |

### Modules

```mach
pub rec Modules {
    ctx:      ptr;
    alloc:    *std.allocator.Allocator;
    interner: *mach.base.intern.Interner;
    syntax:   fun(ptr, mach.session.module.ModuleId) *mach.front.ast.Ast;
    source:   fun(ptr, mach.session.module.ModuleId) res[str, mach.base.fail.Fail];
    meaning:  fun(ptr, mach.session.module.ModuleId, mach.base.intern.StrId, bool) res[Meaning, mach.base.fail.Fail];
    nested:   fun(ptr, mach.session.module.ModuleId, mach.base.source.Span) mach.base.fail.Fail;
}
```

the modules a walk reads, as the loader holds them

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | what the functions below are called with |
| `alloc` | `*std.allocator.Allocator` | what a walk allocates from |
| `interner` | `*mach.base.intern.Interner` | where names and messages are interned |
| `syntax` | `fun(ptr, mach.session.module.ModuleId) *mach.front.ast.Ast` | a module's syntax |
| `source` | `fun(ptr, mach.session.module.ModuleId) res[str, mach.base.fail.Fail]` | a module's text |
| `meaning` | `fun(ptr, mach.session.module.ModuleId, mach.base.intern.StrId, bool) res[Meaning, mach.base.fail.Fail]` | what a name means in a module: at its own scope, or in its public surface when the flag is false |
| `nested` | `fun(ptr, mach.session.module.ModuleId, mach.base.source.Span) mach.base.fail.Fail` | the refusal of a type at a place that nests too deeply to walk |

### Walk

```mach
pub rec Walk {
    modules: *Modules;
    steps:   std.collections.vector.Vector[mach.base.intern.StrId];
    entered: std.collections.set.Set[Entered];
}
```

one walk from a declared type to the type its chain ends at

| Field | Type | |
| :--- | :--- | :--- |
| `modules` | `*Modules` | the modules it reads |
| `steps` | `std.collections.vector.Vector[mach.base.intern.StrId]` | the type spellings the chain passes through, for the refusal that names it |
| `entered` | `std.collections.set.Set[Entered]` | the names it looked up, each read once |

### End

```mach
pub tag End: u8 {
    unread;
    integer: mach.front.comptime.value.IntShape;
    array;
    other;
}
```

how a declared type ends

| Case | Payload | |
| :--- | :--- | :--- |
| `unread` |  | not readable from syntax, a computed type or a name the loaded modules do not bind yet |
| `integer` | `mach.front.comptime.value.IntShape` | at an integer primitive |
| `array` |  | at an array, which a string literal initializes with its bytes |
| `other` |  | at a record, pointer, float or other type that is no integer |

### Reading

```mach
pub tag Reading: u8 {
    spelled: mach.front.comptime.value.Expected;
    unread;
    refused;
}
```

how a constant's declared type reads its initializer

| Case | Payload | |
| :--- | :--- | :--- |
| `spelled` | `mach.front.comptime.value.Expected` | at the type the annotation spells or its chain ends at |
| `unread` |  | untyped, and type checking decides it |
| `refused` |  | an integer value is refused to every gate, since the chain ends at no integer |

## Functions

### walk

```mach
pub fun walk(modules: *Modules) Walk
```

a walk that has read nothing

| Parameter | |
| :--- | :--- |
| `modules` | the modules it reads, held until `dnit` |
| **returns** | the walk |

### dnit

```mach
pub fun dnit(w: *Walk)
```

release what a walk holds

| Parameter | |
| :--- | :--- |
| `w` | the walk, not usable after |

### reading

```mach
pub fun reading(w: *Walk, mid: mach.session.module.ModuleId, ty: mach.front.ast.id.TypeId) res[Reading, mach.base.fail.Fail]
```

how the declared type `ty` of a constant reads its value: a primitive's name as spelled, and any
other name as its `def` chain ends, whose steps `w` keeps for `value`

| Parameter | |
| :--- | :--- |
| `w` | the walk |
| `mid` | the constant's module |
| `ty` | its declared type, TYPE_NIL for none |
| **returns** | how it reads, or the failure |

### expected

```mach
pub fun expected(r: Reading) mach.front.comptime.value.Expected
```

the type a reading gives the initializer to be evaluated at

| Parameter | |
| :--- | :--- |
| `r` | the reading |
| **returns** | the type, none where the load reads no number type |

### value

```mach
pub fun value(w: *Walk, name: mach.base.intern.StrId, r: Reading, v: mach.front.comptime.value.CTValue) res[mach.front.comptime.value.CTValue, mach.base.fail.Fail]
```

the value a constant holds. an integer its type refuses holds the refusal reading it gives

| Parameter | |
| :--- | :--- |
| `w` | the walk that read its type |
| `name` | the constant |
| `r` | how its type reads |
| `v` | the value of its initializer |
| **returns** | the value as declared, or the failure |

### type_end

```mach
pub fun type_end(w: *Walk, mid: mach.session.module.ModuleId, ty: mach.front.ast.id.TypeId) res[End, mach.base.fail.Fail]
```

how the declared type `ty` of module `mid` ends: a `def` chain is followed across `use` and `fwd`
to the type it names, and a `^` is looked through

| Parameter | |
| :--- | :--- |
| `w` | the walk, whose steps take each spelling the chain passes through |
| `mid` | the module that spells the type |
| `ty` | the type, TYPE_NIL for none |
| **returns** | how it ends, or the failure |

### secret

```mach
pub fun secret(modules: *Modules, mid: mach.session.module.ModuleId, ty: mach.front.ast.id.TypeId) res[bool, mach.base.fail.Fail]
```

whether a declared type holds a secret as far as its syntax shows: a `^` in its spelling, in a
type argument, an element, or a field or case of a type it names, followed through `def`s across
`use` and `fwd`. a pointer's pointee is not the value's storage

| Parameter | |
| :--- | :--- |
| `modules` | the modules it reads |
| `mid` | the module that spells the type |
| `ty` | the type, TYPE_NIL for none |
| **returns** | whether it holds one, or the failure |

### non_integer_message

```mach
pub fun non_integer_message(w: *Walk, name: mach.base.intern.StrId) res[mach.base.intern.StrId, mach.base.fail.Fail]
```

the message that refuses a gate a constant whose type is no integer, naming the chain the walk
followed to it

| Parameter | |
| :--- | :--- |
| `w` | the walk that found how the type ends |
| `name` | the constant |
| **returns** | the message, interned, or the failure |

