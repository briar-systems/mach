[mach](../../README.md) / [type](../README.md) / [query](README.md) / **secrecy**

# mach.type.query.secrecy

whether two types laid over one storage keep every byte's secrecy class: a cast or
retype from one to the other, or two union variants

Source: [`src/type/query/secrecy.mach`](../../../../src/type/query/secrecy.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.type`](../../type.md), [`mach.type.kind`](../kind.md), [`mach.type.query`](../query.md), [`mach.type.query.extent`](extent.md).

| Type | | |
| :--- | :--- | :--- |
| [`Verdict`](#verdict) | `rec` | an answer and the field it turned on |

| Functions | |
| :--- | :--- |
| [`area_agrees`](#area_agrees) | whether two case payloads of the tag `placing` may share an area: every byte both cover has one class on both sides |
| [`cast_allowed`](#cast_allowed) | whether a `::` or `:~` from `from` to `to` keeps every byte's secrecy class or only makes public bytes secret in a value |
| [`overlay_agrees`](#overlay_agrees) | whether two union variants overlaying one storage agree on every byte they share |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `AGREE` | `Agreement` | `0` | the three answers of an `Agreement` |
| `DISAGREE` | `Agreement` | `1` |  |
| `UNDECIDABLE` | `Agreement` | `2` |  |
| `NO_FIELD` | `u32` | `0xFFFFFFFF` | a verdict that names no field |
| `UNBOUNDED_VARIANTS_MSG` | `str` | `"cannot prove that overlapping union fields agree on secrecy"` | what a union is refused with where its variants cannot be compared |
| `UNBOUNDED_CAST_MSG` | `str` | `"cannot prove that the two types agree on secrecy"` | what a cast is refused with where its two types cannot be compared |

## Types

### Verdict

```mach
pub rec Verdict {
    agreement: Agreement;
    owner:     mach.type.kind.TypeId;
    field:     u32;
}
```

an answer and the field it turned on

| Field | Type | |
| :--- | :--- | :--- |
| `agreement` | `Agreement` | how the two storages compare |
| `owner` | `mach.type.kind.TypeId` | for a disagreement, the aggregate holding the first byte whose class differs, and for an undecidable comparison the instance that grows. TYPE_NIL when no field is known |
| `field` | `u32` | the field of `owner` holding that byte, or the one whose laid arguments differ in size or alignment between the sides. NO_FIELD when the other side of an instance that grows holds storage of another shape |

## Functions

### area_agrees

```mach
pub fun area_agrees(mz: *mach.type.query.extent.Measure, placing: mach.type.kind.TypeId, a: mach.type.kind.TypeId, b: mach.type.kind.TypeId) res[bool, mach.base.fail.Fail]
```

whether two case payloads of the tag `placing` may share an area: every byte both cover
has one class on both sides

| Parameter | |
| :--- | :--- |
| `mz` | the layout walk |
| `placing` | the tag being placed, whose layout the comparison does not ask |
| `a` | one payload |
| `b` | the other |
| **returns** | the answer, or the refusal when a pointee's fields are still being decided |

### cast_allowed

```mach
pub fun cast_allowed(types: *mach.type.TypeInterner, facts: *mach.type.query.Facts, laying: *mach.type.query.extent.Laying, from: mach.type.kind.TypeId, to: mach.type.kind.TypeId) res[Verdict, mach.base.fail.Fail]
```

whether a `::` or `:~` from `from` to `to` keeps every byte's secrecy class or only makes public bytes secret in a value

| Parameter | |
| :--- | :--- |
| `types` | the type store |
| `facts` | the facts derived from it, which the query consults and records |
| `laying` | what the build lays its types out by |
| `from` | the type cast |
| `to` | the type it is cast to |
| **returns** | the verdict, or the internal failure or refusal the query met |

### overlay_agrees

```mach
pub fun overlay_agrees(types: *mach.type.TypeInterner, facts: *mach.type.query.Facts, laying: *mach.type.query.extent.Laying, a: mach.type.kind.TypeId, b: mach.type.kind.TypeId) res[Verdict, mach.base.fail.Fail]
```

whether two union variants overlaying one storage agree on every byte they share

| Parameter | |
| :--- | :--- |
| `types` | the type store |
| `facts` | the facts derived from it, which the query consults and records |
| `laying` | what the build lays its types out by |
| `a` | one variant |
| `b` | the other |
| **returns** | the verdict, or the internal failure or refusal the query met |

