[mach](../README.md) / [lower](README.md) / **operation**

# mach.lower.operation

an `#[intrinsic("mirl", "ir", name, options...)]` declaration held to its operation's row

the declaration states the row whole: one parameter per fixed operand, in the row's order,
and the row's first result as its return type. its options are the row's orderings and a
type immediate is its result's type. mirl's checker types the row over the parameters'
types, so what the operation takes and gives is the row's alone, never a list here. each
break is refused where the function is declared, the count with `op.operand_count` and any
other with `op.signature`, whether or not anything calls it. what the declaration states
secret is held to where the operation puts it (`mach.lower.secrecy`)

Source: [`src/lower/operation.mach`](../../../src/lower/operation.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.front.sema.interface`](../front/sema/interface.md), [`mach.lower.builder`](builder.md), [`mach.lower.context`](context.md), [`mach.lower.value`](value.md), [`mach.type.kind`](../type/kind.md).

| Functions | |
| :--- | :--- |
| [`declared`](#declared) | the declaration of the operation `op`, of function type `fn`, held to the operation's row at `span` |
| [`emitted`](#emitted) | the operation `op` over the `n` values at `args`, `result` the type of its result where its row takes that type as an immediate |
| [`result_type`](#result_type) | the type in mirl of `t`, a declaration's result, the zero type where it returns nothing |

---

## Functions

### declared

```mach
pub fun declared(ctx: *mach.lower.context.LowerContext, span: mach.base.source.Span, op: mach.front.sema.interface.Operation, fn: mach.type.kind.TypeId) err[mach.base.fail.Fail]
```

the declaration of the operation `op`, of function type `fn`, held to the operation's row
at `span`

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `span` | where a refusal is reported |
| `op` | the operation |
| `fn` | its function type |
| **returns** | nothing, or the refusal |

### emitted

```mach
pub fun emitted(b: *mach.lower.builder.Builder, op: mach.front.sema.interface.Operation, args: *mach.lower.value.Value, n: u32, result: Type) res[mach.lower.value.Value, mach.base.fail.Fail]
```

the operation `op` over the `n` values at `args`, `result` the type of its result where its
row takes that type as an immediate. an atomic access or a fence is made by its own builder,
and one that gives nothing gives none

| Parameter | |
| :--- | :--- |
| `b` | the builder |
| `op` | the operation |
| `args` | the values it is over |
| `n` | how many there are |
| `result` | the type of its result |
| **returns** | the result, or the builder's failure |

### result_type

```mach
pub fun result_type(ctx: *mach.lower.context.LowerContext, t: mach.type.kind.TypeId) res[Type, mach.base.fail.Fail]
```

the type in mirl of `t`, a declaration's result, the zero type where it returns nothing

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `t` | the declaration's result type, nil for none |
| **returns** | the mirl type, or the refusal |

