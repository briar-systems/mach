[mach](../README.md) / [lower](README.md) / **irtype**

# mach.lower.irtype

the mirl type a value of a source type is held in, lowered once per type, and where a tag places the
payload of each case

Source: [`src/lower/irtype.mach`](../../../src/lower/irtype.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.lower.context`](context.md), [`mach.type.kind`](../type/kind.md), [`mach.type.shape`](../type/shape.md).

| Functions | |
| :--- | :--- |
| [`lower_type`](#lower_type) | the mirl type a value of the source type `tid` is held in |
| [`tag_case_has_payload`](#tag_case_has_payload) | whether case `i` of the tag `tid` holds a payload |
| [`tag_carried`](#tag_carried) | where the tag `tid` holds the payload of case `i`, which has one: the area of the tag's structure and the member of that area's union, as its placement gives it |
| [`tag_placement`](#tag_placement) | how the tag `tid` places its cases, from the laying the build lays its types out by, which sema's sizes come from too |
| [`tag_payload`](#tag_payload) | the area and member that hold case `i` of the tag `tid`, none for a case that holds nothing |

---

## Functions

### lower_type

```mach
pub fun lower_type(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) res[Type, mach.base.fail.Fail]
```

the mirl type a value of the source type `tid` is held in

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| **returns** | the mirl type, irt.NONE for no type, or the refusal |

### tag_case_has_payload

```mach
pub fun tag_case_has_payload(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, i: u32) bool
```

whether case `i` of the tag `tid` holds a payload

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the tag |
| `i` | the case |
| **returns** | true where it does |

### tag_carried

```mach
pub fun tag_carried(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, i: u32) res[mach.type.shape.Carried, mach.base.fail.Fail]
```

where the tag `tid` holds the payload of case `i`, which has one: the area of the tag's
structure and the member of that area's union, as its placement gives it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the tag |
| `i` | the case |
| **returns** | the area and member, or the failure of a case with none |

### tag_placement

```mach
pub fun tag_placement(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) res[mach.type.shape.Placement, mach.base.fail.Fail]
```

how the tag `tid` places its cases, from the laying the build lays its types out by, which
sema's sizes come from too. the cases it gives are good until the next tag is placed

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the tag |
| **returns** | the placement, or the failure to lay the tag out |

### tag_payload

```mach
pub fun tag_payload(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, i: u32) res[opt[mach.type.shape.Carried], mach.base.fail.Fail]
```

the area and member that hold case `i` of the tag `tid`, none for a case that holds nothing

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the tag |
| `i` | the case |
| **returns** | the area and member, or the failure to lay the tag out |

