[mach](../../README.md) / [front](../README.md) / [load](README.md) / **binder**

# mach.front.load.binder

what binds each name at the scope of a module, as its syntax alone shows

an `Index` files every declaration of a module that binds a name under the declaration list it
stands in, the module's own or one arm of a `$if` chain, and files a chain under each name an arm
of it binds at any depth. a lookup steps from `find` through `inside` and `past`: it answers the
first binder in declaration order and stops at each chain that may bind the name first, so the
caller decides which arm the lookup goes on in and no arm is searched twice.

Source: [`src/front/load/binder.mach`](../../../../src/front/load/binder.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.ast.id`](../ast/id.md).

| Type | | |
| :--- | :--- | :--- |
| [`Kinds`](#kinds) | `def` | the kinds of declaration a lookup takes for its name, a set of the KIND_ bits |
| [`Binder`](#binder) | `rec` | one declaration as a declaration list binds one name through it |
| [`Index`](#index) | `rec` | every module-scope binder of one module's syntax |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an index of nothing, not yet built |
| [`dnit`](#dnit) | release what an index holds |
| [`clear`](#clear) | forget the syntax an index was built from, for a module whose syntax is replaced |
| [`build`](#build) | file every module-scope binder of a module, once for each syntax it has |
| [`find`](#find) | the first binder of a name in a module's own list |
| [`inside`](#inside) | the first binder of a name in the arm a chain selects, or past the chain when the arm has none |
| [`past`](#past) | the next binder of a name after a chain that binds it in no selected arm: in the chain's own list, then after each chain around it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `KIND_VAL` | `Kinds` | `0x01` |  |
| `KIND_DEF` | `Kinds` | `0x02` |  |
| `KIND_NOMINAL` | `Kinds` | `0x04` | a `rec`, `uni`, `tag` or `fun`, which names itself |
| `KIND_USE` | `Kinds` | `0x08` |  |
| `KIND_FWD` | `Kinds` | `0x10` |  |
| `NONE` | `u32` | `0xFFFFFFFF` | no binder, where a lookup ends |

## Types

### Kinds

```mach
pub def Kinds: u8
```

the kinds of declaration a lookup takes for its name, a set of the KIND_ bits

### Binder

```mach
pub rec Binder {
    decl:  mach.front.ast.id.DeclId;
    kinds: Kinds;
    chain: bool;
    next:  u32;
    up:    u32;
    last:  u32;
}
```

one declaration as a declaration list binds one name through it

| Field | Type | |
| :--- | :--- | :--- |
| `decl` | `mach.front.ast.id.DeclId` | the declaration, or the `$if` chain an arm of which binds the name |
| `kinds` | `Kinds` | what the declaration is, or what its arms bind the name as at any depth |
| `chain` | `bool` | `decl` is a chain, which binds nothing itself |
| `next` | `u32` | the next binder of the name in the same list, NONE past the last |
| `up` | `u32` | the chain whose arm the list is, as it binds the name in the list around it, NONE in the module's own list |
| `last` | `u32` | the last binder of the name in the list, kept on the first |

### Index

```mach
pub rec Index {
    first:   std.collections.map.Map[u64, u32];
    binders: std.collections.vector.Vector[Binder];
    root:    u32;
    built:   bool;
}
```

every module-scope binder of one module's syntax

| Field | Type | |
| :--- | :--- | :--- |
| `first` | `std.collections.map.Map[u64, u32]` | the first binder of a name in a list, by the list's first place in the declaration id table and the name (see key) |
| `binders` | `std.collections.vector.Vector[Binder]` | the binders, in the order the lists hold them |
| `root` | `u32` | where the module's own list starts in the declaration id table |
| `built` | `bool` | the index describes the module's current syntax |

## Functions

### init

```mach
pub fun init(alloc: *std.allocator.Allocator) Index
```

an index of nothing, not yet built

| Parameter | |
| :--- | :--- |
| `alloc` | what the index allocates from |
| **returns** | the index |

### dnit

```mach
pub fun dnit(ix: *Index)
```

release what an index holds

| Parameter | |
| :--- | :--- |
| `ix` | the index, not usable after |

### clear

```mach
pub fun clear(ix: *Index)
```

forget the syntax an index was built from, for a module whose syntax is replaced

| Parameter | |
| :--- | :--- |
| `ix` | the index, which `build` fills again |

### build

```mach
pub fun build(ix: *Index, itn: *mach.base.intern.Interner, a: *mach.front.ast.Ast, source: str) err[mach.base.fail.Fail]
```

file every module-scope binder of a module, once for each syntax it has

| Parameter | |
| :--- | :--- |
| `ix` | the index, left as it is when already built |
| `itn` | where the names are interned |
| `a` | the module's syntax |
| `source` | the module's text |
| **returns** | ok, or the failure, which leaves the index empty |

### find

```mach
pub fun find(ix: *Index, name: mach.base.intern.StrId, kinds: Kinds) u32
```

the first binder of a name in a module's own list

| Parameter | |
| :--- | :--- |
| `ix` | the module's index |
| `name` | the name |
| `kinds` | the kinds of declaration to take it from |
| **returns** | the binder, a declaration of one of `kinds` or a chain an arm of which holds one, or NONE |

### inside

```mach
pub fun inside(ix: *Index, at: u32, arm: *mach.front.ast.decl.ComptimeBranch, name: mach.base.intern.StrId, kinds: Kinds) u32
```

the first binder of a name in the arm a chain selects, or past the chain when the arm has none

| Parameter | |
| :--- | :--- |
| `ix` | the module's index |
| `at` | the chain, as a lookup of the name answered it |
| `arm` | the arm of it the lookup goes on in |
| `name` | the name |
| `kinds` | the kinds of declaration to take it from |
| **returns** | the binder, or NONE |

### past

```mach
pub fun past(ix: *Index, at: u32, kinds: Kinds) u32
```

the next binder of a name after a chain that binds it in no selected arm: in the chain's own
list, then after each chain around it

| Parameter | |
| :--- | :--- |
| `ix` | the module's index |
| `at` | the chain, as a lookup of the name answered it |
| `kinds` | the kinds of declaration to take the name from |
| **returns** | the binder, or NONE |

