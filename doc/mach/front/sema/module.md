[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **module**

# mach.front.sema.module

typing one module: its declarations and bodies, the instances they ask for, and the result it
publishes, and typing one instance on its own (instance_sema)

Source: [`src/front/sema/module.mach`](../../../../src/front/sema/module.mach)

Uses types from [`mach.base.diagnostic`](../../base/diagnostic.md), [`mach.base.fail`](../../base/fail.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.comptime.deep`](../comptime/deep.md), [`mach.front.comptime.scope`](../comptime/scope.md), [`mach.front.refusal`](../refusal.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.context`](context.md), [`mach.front.sema.growth`](growth.md), [`mach.front.sema.instance`](instance.md), [`mach.front.sema.product`](product.md), [`mach.front.sema.surface`](surface.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.query.extent`](../../type/query/extent.md).

| Type | | |
| :--- | :--- | :--- |
| [`Open`](#open) | `rec` | one module's typing |

| Functions | |
| :--- | :--- |
| [`open`](#open-1) | start typing a module in a scope over the load's and resolve's, which typing reads and never writes |
| [`open_dnit`](#open_dnit) | release a typing and everything it still holds |
| [`signatures`](#signatures) | type what a module declares: its annotations, its declarations and its constants |
| [`bodies`](#bodies) | type the bodies of a module whose signatures are typed, and check the module as a whole |
| [`instance_sema`](#instance_sema) | types the instance `item` on its own: a generic under its type arguments, a function with comptime value parameters with them bound, a function with a pack over its element types |

---

## Types

### Open

```mach
pub rec Open {
    owner:          mach.front.sema.surface.Owner;
    stores:         mach.session.stores.Stores;
    deps:           mach.front.sema.product.SemaDeps;
    diags:          mach.base.diagnostic.DiagnosticStore;
    scope:          mach.front.comptime.scope.ComptimeCtx;
    values:         mach.front.comptime.deep.Store;
    sc:             mach.front.sema.context.SemaContext;
    uni_reports:    mach.front.sema.context.UniReports;
    handle_reports: mach.front.sema.context.UniReports;
    logical_seen:   std.collections.map.Map[mach.type.kind.TypeId, bool];
    refusal:        mach.front.refusal.Refusal;
    inferred_len:   std.collections.map.Map[u32, u64];
    growth:         mach.front.sema.growth.Analysis;
    tests:          std.collections.map.Map[u32, u32];
    symbols:        std.collections.map.Map[u32, u64];
    functions:      std.collections.map.Map[u32, mach.front.ast.id.DeclId];
    refused:        bool;
}
```

one module's typing. `open` starts it, `signatures` types what the module declares, which is all its
importers read, `bodies` types the rest and gives the result, and `open_dnit` releases it wherever it
stands. the two halves may run on two threads, one after the other. it points into itself, so it
never moves

| Field | Type | |
| :--- | :--- | :--- |
| `owner` | `mach.front.sema.surface.Owner` | the module, with its load's scope |
| `stores` | `mach.session.stores.Stores` | the stores the half that runs works, with the typing's own allocator |
| `deps` | `mach.front.sema.product.SemaDeps` | what it reads of other modules |
| `diags` | `mach.base.diagnostic.DiagnosticStore` | what it reports, in the order it reports it |
| `scope` | `mach.front.comptime.scope.ComptimeCtx` | the scope it evaluates in, over the load's and resolve's |
| `values` | `mach.front.comptime.deep.Store` | the constant values it builds |
| `sc` | `mach.front.sema.context.SemaContext` | its walk |
| `uni_reports` | `mach.front.sema.context.UniReports` | the unions whose secrecy it reported |
| `handle_reports` | `mach.front.sema.context.UniReports` | the handles whose placement it reported |
| `logical_seen` | `std.collections.map.Map[mach.type.kind.TypeId, bool]` | the types it held to logical addressing |
| `refusal` | `mach.front.refusal.Refusal` | why the module is refused, if it is |
| `inferred_len` | `std.collections.map.Map[u32, u64]` | the length each `[_]T` annotation takes |
| `growth` | `mach.front.sema.growth.Analysis` | which generics grow on a cycle of instances |
| `tests` | `std.collections.map.Map[u32, u32]` | the names of its tests |
| `symbols` | `std.collections.map.Map[u32, u64]` | the symbols it defines |
| `functions` | `std.collections.map.Map[u32, mach.front.ast.id.DeclId]` | the functions it defines |
| `refused` | `bool` | the module's resolution or an import refused it, so nothing of it is typed |

## Functions

### open

```mach
pub fun open(s: *mach.session.stores.Stores, alloc: *std.allocator.Allocator, owner: mach.front.sema.surface.Owner, a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult,
    from: mach.front.sema.product.Source) res[*Open, mach.base.fail.Fail]
```

start typing a module in a scope over the load's and resolve's, which typing reads and never writes

| Parameter | |
| :--- | :--- |
| `s` | the stores its signatures are typed in |
| `alloc` | what the typing and its result are held in, which every thread that types it may use |
| `owner` | the module |
| `a` | its syntax tree |
| `rr` | its resolution |
| `from` | how it reads other modules |
| **returns** | the typing, released with `open_dnit`, or the refused allocation |

### open_dnit

```mach
pub fun open_dnit(o: *Open)
```

release a typing and everything it still holds. what a result took is the result's

| Parameter | |
| :--- | :--- |
| `o` | the typing, nil for none |

### signatures

```mach
pub fun signatures(o: *Open) res[mach.front.sema.product.Signature, mach.base.fail.Fail]
```

type what a module declares: its annotations, its declarations and its constants. its importers
read the signature this gives and wait for no body

| Parameter | |
| :--- | :--- |
| `o` | the typing, as `open` gave it, the surfaces of the modules it imports acquired |
| **returns** | the signature, which owns what it holds and is released with `signature_dnit`, or the failure, after which the typing is only released |

### bodies

```mach
pub fun bodies(o: *Open, s: *mach.session.stores.Stores, laying: *mach.type.query.extent.Laying) res[mach.front.sema.product.SemaResult, mach.base.fail.Fail]
```

type the bodies of a module whose signatures are typed, and check the module as a whole

| Parameter | |
| :--- | :--- |
| `o` | the typing, `signatures` done. it is only released afterwards |
| `s` | the stores to work, over the tables its signatures were typed in |
| `laying` | what types are laid out by in those stores, nil where the build opened no target |
| **returns** | the module's typing, released with `result_dnit`, or the failure that ended it |

### instance_sema

```mach
pub fun instance_sema(s: *mach.session.stores.Stores, laying: *mach.type.query.extent.Laying, item: *mach.front.sema.instance.Instance, deps: *mach.front.sema.product.SemaDeps) res[mach.front.sema.product.InstanceResult, mach.base.fail.Fail]
```

types the instance `item` on its own: a generic under its type arguments, a function with
comptime value parameters with them bound, a function with a pack over its element types. it
reads its declaring module's typed definition and the surfaces `deps` acquires, and writes only
its own result: its frames, the instances its body asks for after it in a set of its own,
the constants its body builds, and its reports, those it would make where it is asked for
placed nowhere. who asked for it is no part of its typing, so one typing serves every user

| Parameter | |
| :--- | :--- |
| `s` | the stores to work, whose allocator holds the result |
| `laying` | what types are laid out by in those stores, nil where the build opened no target |
| `item` | the instance |
| `deps` | reads its declaring module and the surfaces of others |
| **returns** | the typed instance, released with `instance_dnit`, or the failure that ended its typing |

