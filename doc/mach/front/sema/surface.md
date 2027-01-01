[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **surface**

# mach.front.sema.surface

the typed surface a module publishes to its importers: each public symbol's
type and bound constant, and the field recipes of the types they reach

Source: [`src/front/sema/surface.mach`](../../../../src/front/sema/surface.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.front.comptime.scope`](../comptime/scope.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.fields`](fields.md), [`mach.front.sema.interface`](interface.md), [`mach.front.sema.product`](product.md), [`mach.session.module`](../../session/module.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.kind`](../../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Owner`](#owner) | `rec` | the module whose surface is built: its ids and its load scope |
| [`Declared`](#declared) | `rec` | what typing a module's signatures decided of its own declarations, as its surface reads it |

| Functions | |
| :--- | :--- |
| [`exports`](#exports) | the exports of a module's typed surface: its own as its signatures declared them, and each symbol it forwards as the surface of its origin publishes it |
| [`graph`](#graph) | the field recipes of every type the exports of `surface` reach, and of the type each exported constant names |

---

## Types

### Owner

```mach
pub rec Owner {
    module: mach.session.module.ModuleId;
    stable: mach.session.module.StableModuleId;
    path:   mach.base.intern.StrId;
    ctx:    *mach.front.comptime.scope.ComptimeCtx;
}
```

the module whose surface is built: its ids and its load scope

### Declared

```mach
pub rec Declared {
    decl_type:  *mach.type.kind.TypeId;
    decl_count: u32;
    constants:  *mach.front.comptime.scope.Bindings;
    interface:  *mach.front.sema.interface.Interface;
}
```

what typing a module's signatures decided of its own declarations, as its surface reads it

| Field | Type | |
| :--- | :--- | :--- |
| `decl_type` | `*mach.type.kind.TypeId` | the type of each declaration, `decl_count` of them |
| `decl_count` | `u32` | how many declarations `decl_type` holds |
| `constants` | `*mach.front.comptime.scope.Bindings` | the constants typing bound, over the load's and resolve's |
| `interface` | `*mach.front.sema.interface.Interface` | the module's declarations, with the value of each exported case literal |

## Functions

### exports

```mach
pub fun exports(s: *mach.session.stores.Stores, owner: *Owner, rr: *mach.front.resolve.ResolveResult, declared: *Declared,
    surfaces: *mach.front.sema.product.SurfaceReader, a: *std.allocator.Allocator) res[mach.front.sema.product.ModuleSema, mach.base.fail.Fail]
```

the exports of a module's typed surface: its own as its signatures declared them, and each symbol
it forwards as the surface of its origin publishes it

| Parameter | |
| :--- | :--- |
| `s` | the stores |
| `owner` | the module |
| `rr` | its resolution |
| `declared` | what its signatures decided |
| `surfaces` | reads the surfaces of the modules it forwards from |
| `a` | the allocator the surface is held in |
| **returns** | the surface with no field recipes yet, released with `module_sema_dnit`, or the failure of a read or an allocation |

### graph

```mach
pub fun graph[T](s: *mach.session.stores.Stores, surface: *mach.front.sema.product.ModuleSema, ctx: *T, prepare: fun(*T, mach.type.kind.TypeId) err[mach.base.fail.Fail]) res[mach.front.sema.fields.Graph, mach.base.fail.Fail]
```

the field recipes of every type the exports of `surface` reach, and of the type each
exported constant names

| Parameter | |
| :--- | :--- |
| `s` | the stores whose type table holds the field tables |
| `surface` | the surface, its exports filled |
| `ctx` | the context passed to `prepare` |
| `prepare` | prepares the field table of one of the module's own nominals before it is read |
| **returns** | the recipes, held in the surface's allocator, or the failure of a preparation or an allocation |

