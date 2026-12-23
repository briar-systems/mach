[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **measure**

# mach.front.sema.measure

what an intrinsic answers of a type: its size, its alignment, the offset of a member, its element
count or its identity, or why it has none, and whether it is of a shape

Source: [`src/front/sema/measure.mach`](../../../../src/front/sema/measure.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.front.comptime.failure`](../comptime/failure.md), [`mach.front.comptime.intrinsic`](../comptime/intrinsic.md), [`mach.front.comptime.value`](../comptime/value.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.query.extent`](../../type/query/extent.md).

| Functions | |
| :--- | :--- |
| [`answer`](#answer) | the answer of layout intrinsic `id` about type `tid`, whose fields are already elaborated |
| [`shape`](#shape) | whether type `tid` is what `which`, any type query but the one for a name, asks about |

---

## Functions

### answer

```mach
pub fun answer(s: *mach.session.stores.Stores, laying: *mach.type.query.extent.Laying, id: mach.front.comptime.intrinsic.Id, tid: mach.type.kind.TypeId, member: mach.base.intern.StrId) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the answer of layout intrinsic `id` about type `tid`, whose fields are already elaborated

| Parameter | |
| :--- | :--- |
| `s` | the stores holding the types |
| `laying` | what the build lays its types out by, nil where it opened no target |
| `id` | the intrinsic |
| `tid` | the type measured |
| `member` | the member `$offset_of` names, STR_NIL for one named by no identifier and any other intrinsic |
| **returns** | the answer, or its refusal, whose text is static or interned |

### shape

```mach
pub fun shape(s: *mach.session.stores.Stores, tid: mach.type.kind.TypeId, which: u8) res[opt[bool], mach.base.fail.Fail]
```

whether type `tid` is what `which`, any type query but the one for a name, asks about. a secret type
answers false to every question about a shape

| Parameter | |
| :--- | :--- |
| `s` | the stores holding the types |
| `tid` | the type asked about |
| `which` | the query, as `comptime_capability.TYPE_QUERY_*` |
| **returns** | the answer, none for a nil or error type or one that waits on a type parameter |

