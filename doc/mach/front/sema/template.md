[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **template**

# mach.front.sema.template

the template part of a module's interface: what an importer's lowering reads to emit an
instance of one of the module's generic, comptime-parameter or pack functions, or a copy of
one of its functions taking a pointer where pointers name a storage class. it holds an owned
copy of the module's syntax, its resolution, its typing, the frames of that typing and the
constants each stage bound, every node at the id it has in the module, so an importer's
instance typing, keyed by those ids, reads against it. a module with no such function holds
none

Source: [`src/front/sema/template.mach`](../../../../src/front/sema/template.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.front.ast`](../ast.md), [`mach.front.comptime.scope`](../comptime/scope.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.instance`](instance.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.remap`](../../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`Typing`](#typing) | `rec` | the module's own typing of its syntax, by node id |
| [`Template`](#template) | `rec` | load, resolved, typed: the constants and decisions the load, resolve and sema stages bound env:       the build and module the module's comptime reads instances: the frames of the module's own typing and the instances they name, which a copy            of one of its plain functions is read through as the module's own lowering reads it |
| [`Captured`](#captured) | `rec` | what a template is captured from, all of which it copies |

| Functions | |
| :--- | :--- |
| [`none`](#none) | the template of a module with no generic, comptime-parameter or pack function: empty tables and `present` false |
| [`dnit`](#dnit) | release a template set; a nil one, or one never made, holds nothing |
| [`remap`](#remap) | the ids `t` holds rewritten to where a merge put them |
| [`typing_remap`](#typing_remap) | the ids of a module's own typing rewritten to where a merge put them |
| [`capture`](#capture) | an owned copy of everything `from` names, from `alloc` |

---

## Types

### Typing

```mach
pub rec Typing {
    expr_type:        *mach.type.kind.TypeId;
    guard_case:       *u32;
    type_resolved_ty: *mach.type.kind.TypeId;
    decl_type:        *mach.type.kind.TypeId;
    expr_count:       u32;
    type_count:       u32;
    decl_count:       u32;
}
```

the module's own typing of its syntax, by node id

### Template

```mach
pub rec Template {
    alloc:     *std.allocator.Allocator;
    present:   bool;
    a:         mach.front.ast.Ast;
    source:    str;
    rr:        mach.front.resolve.ResolveResult;
    typing:    Typing;
    instances: mach.front.sema.instance.Set;
    load:      mach.front.comptime.scope.Bindings;
    resolved:  mach.front.comptime.scope.Bindings;
    typed:     mach.front.comptime.scope.Bindings;
    env:       mach.front.comptime.scope.ComptimeEnv;
}
```

load, resolved, typed: the constants and decisions the load, resolve and sema stages bound
env:       the build and module the module's comptime reads
instances: the frames of the module's own typing and the instances they name, which a copy
           of one of its plain functions is read through as the module's own lowering reads it

### Captured

```mach
pub rec Captured {
    a:         *mach.front.ast.Ast;
    source:    str;
    rr:        *mach.front.resolve.ResolveResult;
    typing:    Typing;
    instances: *mach.front.sema.instance.Set;
    load:      *mach.front.comptime.scope.Bindings;
    resolved:  *mach.front.comptime.scope.Bindings;
    typed:     *mach.front.comptime.scope.Bindings;
    env:       mach.front.comptime.scope.ComptimeEnv;
}
```

what a template is captured from, all of which it copies

## Functions

### none

```mach
pub fun none(alloc: *std.allocator.Allocator) Template
```

the template of a module with no generic, comptime-parameter or pack function: empty
tables and `present` false

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator its empty tables are held in |
| **returns** | the template, released with `dnit` |

### dnit

```mach
pub fun dnit(t: *Template)
```

release a template set; a nil one, or one never made, holds nothing

### remap

```mach
pub fun remap(t: *Template, r: *mach.type.remap.Remap) err[mach.base.fail.Fail]
```

the ids `t` holds rewritten to where a merge put them. its syntax, resolution and build were made
before any layer, so they name nothing one made

| Parameter | |
| :--- | :--- |
| `t` | the template |
| `r` | where the merged layer's ids landed |
| **returns** | ok, or the refused allocation, after which the template is only released |

### typing_remap

```mach
pub fun typing_remap(typing: *Typing, r: *mach.type.remap.Remap)
```

the ids of a module's own typing rewritten to where a merge put them

| Parameter | |
| :--- | :--- |
| `typing` | the typing |
| `r` | where the merged layer's ids landed |

### capture

```mach
pub fun capture(alloc: *std.allocator.Allocator, from: Captured) res[Template, mach.base.fail.Fail]
```

an owned copy of everything `from` names, from `alloc`

