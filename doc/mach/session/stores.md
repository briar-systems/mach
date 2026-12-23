[mach](../README.md) / [session](README.md) / **stores**

# mach.session.stores

the stores a compile phase works: the names, types, facts, texts, modules and embedded files it reads and writes

a session owns one of each and hands them to a phase as `Stores`, so a phase's signature states
all it can reach of the session: the query database, the overlays, what is retained between
builds and the environment are the driver's alone. a phase that runs apart from the session, as
a unit lowered on a thread of a crew, is handed `Stores` naming its own layers over the
session's (compile/passes).

Source: [`src/session/stores.mach`](../../../src/session/stores.mach)

Uses types from [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.session.embed`](embed.md), [`mach.session.module`](module.md), [`mach.type`](../type.md), [`mach.type.query`](../type/query.md).

| Type | | |
| :--- | :--- | :--- |
| [`Stores`](#stores) | `rec` | what a phase reads and writes, each store named by a handle its owner holds |

---

## Types

### Stores

```mach
pub rec Stores {
    alloc:      *std.allocator.Allocator;
    sources:    *mach.base.source.SourceMap;
    interner:   *mach.base.intern.Interner;
    types:      *mach.type.TypeInterner;
    type_facts: *mach.type.query.Facts;
    modules:    *mach.session.module.Registry;
    embeds:     *mach.session.embed.EmbedCache;
}
```

what a phase reads and writes, each store named by a handle its owner holds

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the allocator the phase's results and scratch come from |
| `sources` | `*mach.base.source.SourceMap` | the texts every location names |
| `interner` | `*mach.base.intern.Interner` | the interned names |
| `types` | `*mach.type.TypeInterner` | the types |
| `type_facts` | `*mach.type.query.Facts` | the facts derived from `types`, read and written only by mach.type.query |
| `modules` | `*mach.session.module.Registry` | the identities of the loaded modules |
| `embeds` | `*mach.session.embed.EmbedCache` | the embedded files |

