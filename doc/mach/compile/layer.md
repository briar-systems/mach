[mach](../README.md) / [compile](README.md) / **layer**

# mach.compile.layer

the stores one job types in while the session's type table and interner are frozen

a job reads what is frozen and makes what is new in tables of its own over it, so jobs share nothing
they write. what a job made is merged into the session's tables afterwards, and what it left is
rewritten to the ids it got there (mach.type.remap)

Source: [`src/compile/layer.mach`](../../../src/compile/layer.mach)

Uses types from [`mach.base.intern`](../base/intern.md), [`mach.session.stores`](../session/stores.md), [`mach.type`](../type.md), [`mach.type.query`](../type/query.md), [`mach.type.query.extent`](../type/query/extent.md).

| Type | | |
| :--- | :--- | :--- |
| [`Layer`](#layer) | `rec` | a job's own tables and the stores it works |

| Functions | |
| :--- | :--- |
| [`make`](#make) | an empty layer |
| [`dnit`](#dnit) | release a layer and everything made in it, nil for none |
| [`is_empty`](#is_empty) | whether a job made nothing in the layer, so all it left names only what was frozen |
| [`lend`](#lend) | what a thread derived from the frozen types handed to the layer for the span of a job |
| [`give_back`](#give_back) | what `lend` handed the layer given back once the job is over |

---

## Types

### Layer

```mach
pub rec Layer {
    types: mach.type.TypeInterner;
    names: mach.base.intern.Interner;
    view:  mach.session.stores.Stores;
    outer: mach.type.query.LengthRule;
}
```

a job's own tables and the stores it works. it points into itself, so it never moves

| Field | Type | |
| :--- | :--- | :--- |
| `types` | `mach.type.TypeInterner` | its types, over the frozen table |
| `names` | `mach.base.intern.Interner` | its strings, over the frozen interner |
| `view` | `mach.session.stores.Stores` | the stores it works: `types` and `names`, the type facts it is lent while it runs, and the session's texts, modules and embedded files, which a job only reads |
| `outer` | `mach.type.query.LengthRule` | how lengths were worked out over those facts before they were lent |

## Functions

### make

```mach
pub fun make(s: *mach.session.stores.Stores, types: *mach.type.TypeInterner, names: *mach.base.intern.Interner, a: *std.allocator.Allocator) res[*Layer, std.allocator.Error]
```

an empty layer

| Parameter | |
| :--- | :--- |
| `s` | the session's stores |
| `types` | its frozen type table |
| `names` | its frozen interner |
| `a` | what the layer and all a job makes in it are held in, which any thread may use |
| **returns** | the layer, released with `dnit`, or the refused allocation |

### dnit

```mach
pub fun dnit(l: *Layer)
```

release a layer and everything made in it, nil for none

| Parameter | |
| :--- | :--- |
| `l` | the layer, lent nothing |

### is_empty

```mach
pub fun is_empty(l: *Layer) bool
```

whether a job made nothing in the layer, so all it left names only what was frozen

| Parameter | |
| :--- | :--- |
| `l` | the layer |
| **returns** | true when it holds no type, string or field table of its own |

### lend

```mach
pub fun lend(l: *Layer, facts: *mach.type.query.Facts, side: *mach.type.Side, laying: *mach.type.query.extent.Laying)
```

what a thread derived from the frozen types handed to the layer for the span of a job

| Parameter | |
| :--- | :--- |
| `l` | the layer |
| `facts` | the thread's type facts |
| `side` | its memos of the frozen types, which the layer holds until `give_back` |
| `laying` | how types are laid out over the build's target, nil where it opened none |

### give_back

```mach
pub fun give_back(l: *Layer, side: *mach.type.Side)
```

what `lend` handed the layer given back once the job is over

| Parameter | |
| :--- | :--- |
| `l` | the layer |
| `side` | where its memos of the frozen types go |

