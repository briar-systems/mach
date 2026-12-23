[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **recipe**

# mach.front.sema.recipe

type recipes: the canonical encoding behind `$type_id` and the names of anonymous types

a recipe names a nominal type by its owning module and name, so every unit of one program
encodes a type alike. `identity` is the first 64 bits of sha-256 over a domain tag and the
recipe, worked out once per type and kept in the type table, which `$type_id` answers and debug
information keys types by. `anonymous` interns the recipe of an anonymous aggregate's fields
as its name.

Source: [`src/front/sema/recipe.mach`](../../../../src/front/sema/recipe.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.field`](../../type/field.md), [`mach.type.kind`](../../type/kind.md).

| Functions | |
| :--- | :--- |
| [`anonymous`](#anonymous) | the name of an anonymous record, union or tag: its kind and the name and type recipe of each field, interned |
| [`identity`](#identity) | the first 64 bits of sha-256 over a domain tag and the type's canonical recipe; the recipe names nominal types by owning module and name, so every unit of one program derives the same value |

---

## Functions

### anonymous

```mach
pub fun anonymous(s: *mach.session.stores.Stores, kind: mach.type.kind.TypeKind,
    fields: *mach.type.field.Entry, count: u32) res[mach.base.intern.StrId, mach.base.fail.Fail]
```

the name of an anonymous record, union or tag: its kind and the name and type recipe of
each field, interned

| Parameter | |
| :--- | :--- |
| `s` | the stores whose type table and interner are read |
| `kind` | the aggregate's type kind |
| `fields` | the aggregate's fields, `count` of them |
| `count` | how many fields it has |
| **returns** | the interned recipe, or the failure of encoding a field type or of interning |

### identity

```mach
pub fun identity(s: *mach.session.stores.Stores, tid: mach.type.kind.TypeId) res[u64, mach.base.fail.Fail]
```

the first 64 bits of sha-256 over a domain tag and the type's canonical recipe; the recipe
names nominal types by owning module and name, so every unit of one program derives the same value.
it is worked out once per type and kept in the type table

