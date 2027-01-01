[mach](../README.md) / [type](README.md) / **remap**

# mach.type.remap

where the types and strings a layer made landed once it was merged

work off the owner names types in a layer of its own and strings in a child interner (mach.type,
mach.base.intern). what it leaves behind holds those ids, so once the two are merged each table it
left is rewritten through one of these. every table that holds an id has a `remap` beside its
definition, which rewrites it in place. it is called once per merge, since an id it gave may itself
lie in the layer's range

Source: [`src/type/remap.mach`](../../../src/type/remap.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.type`](../type.md), [`mach.type.deprecation`](deprecation.md), [`mach.type.kind`](kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Remap`](#remap) | `rec` | where a merged layer's ids landed |

| Functions | |
| :--- | :--- |
| [`merge`](#merge) | a layer's strings, then its types, merged into the tables its base is under, in the order it made them |
| [`dnit`](#dnit) | release a remap |
| [`ty`](#ty) | where the type `tid` landed |
| [`name`](#name) | where the string `id` landed |
| [`tys`](#tys) | the `len` types at `held` rewritten |
| [`notice`](#notice) | the notice `d` rewritten |

---

## Types

### Remap

```mach
pub rec Remap {
    types: mach.type.Remap;
    names: mach.base.intern.Remap;
}
```

where a merged layer's ids landed

| Field | Type | |
| :--- | :--- | :--- |
| `types` | `mach.type.Remap` | where each type landed |
| `names` | `mach.base.intern.Remap` | where each string landed |

## Functions

### merge

```mach
pub fun merge(types: *mach.type.TypeInterner, names: *mach.base.intern.Interner, from_types: *mach.type.TypeInterner, from_names: *mach.base.intern.Interner, a: *std.allocator.Allocator) res[Remap, mach.base.fail.Fail]
```

a layer's strings, then its types, merged into the tables its base is under, in the order it made them

| Parameter | |
| :--- | :--- |
| `types` | the table that receives the types, which answers every type the layer's base holds |
| `names` | the interner that receives the strings, likewise |
| `from_types` | the layer |
| `from_names` | its interner. neither is written |
| `a` | what the remap is held in |
| **returns** | where everything landed, released with `dnit`, or the failure of the merge |

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, r: *Remap)
```

release a remap

| Parameter | |
| :--- | :--- |
| `a` | the allocator `merge` was given |
| `r` | the remap |

### ty

```mach
pub fun ty(r: *Remap, tid: mach.type.kind.TypeId) mach.type.kind.TypeId
```

where the type `tid` landed

| Parameter | |
| :--- | :--- |
| `r` | the remap |
| `tid` | an id the layer gave or read |
| **returns** | the id it has now |

### name

```mach
pub fun name(r: *Remap, id: mach.base.intern.StrId) mach.base.intern.StrId
```

where the string `id` landed

| Parameter | |
| :--- | :--- |
| `r` | the remap |
| `id` | an id the layer gave or read |
| **returns** | the id it has now |

### tys

```mach
pub fun tys(r: *Remap, held: *mach.type.kind.TypeId, len: u32)
```

the `len` types at `held` rewritten

| Parameter | |
| :--- | :--- |
| `r` | the remap |
| `held` | the first, nil for none |
| `len` | how many |

### notice

```mach
pub fun notice(r: *Remap, d: *mach.type.deprecation.Deprecation)
```

the notice `d` rewritten

| Parameter | |
| :--- | :--- |
| `r` | the remap |
| `d` | the notice |

