[mach](../README.md) / [lower](README.md) / **handle**

# mach.lower.handle

the mirl handle a source handle type is, held to the parts, word ties and texel numbers the target's
handle catalog states for its kind

Source: [`src/lower/handle.mach`](../../../src/lower/handle.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.lower.context`](context.md), [`mach.type`](../type.md), [`mach.type.kind`](../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Lowered`](#lowered) | `def` | how the mirl type of a source type is had, which lowers a handle's type operands |

| Functions | |
| :--- | :--- |
| [`lower_handle_type`](#lower_handle_type) | a target handle as the kind the target's family mints, held to that kind's parts in mirl's handle catalog: as many operands as it states at least and at most, each a word among the values its part lists or a type its part admits |
| [`texel_number`](#texel_number) | the number the texels of the handle type `ty` are, as the target's catalog relates them to a word operand of its kind, none for a handle whose kind relates none, one whose operand names any, or another type |

---

## Types

### Lowered

```mach
pub def Lowered: fun(*mach.lower.context.LowerContext, mach.type.kind.TypeId) res[Type, mach.base.fail.Fail]
```

how the mirl type of a source type is had, which lowers a handle's type operands. `mach.lower.irtype`
gives its own, since it lowers handles through this module

## Functions

### lower_handle_type

```mach
pub fun lower_handle_type(lc: *mach.lower.context.LowerContext, t: *mach.type.Type, lowered: Lowered) res[Type, mach.base.fail.Fail]
```

a target handle as the kind the target's family mints, held to that kind's parts in
mirl's handle catalog: as many operands as it states at least and at most, each a word
among the values its part lists or a type its part admits

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `t` | the handle type's entry |
| `lowered` | how a type operand is lowered |
| **returns** | the mirl handle, or the refusal of an operand |

### texel_number

```mach
pub fun texel_number(lc: *mach.lower.context.LowerContext, ty: Type) opt[mirl.target.capability.Number]
```

the number the texels of the handle type `ty` are, as the target's catalog relates them to a word
operand of its kind, none for a handle whose kind relates none, one whose operand names any, or
another type

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `ty` | the mirl handle type |
| **returns** | the number |

