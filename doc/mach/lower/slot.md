[mach](../README.md) / [lower](README.md) / **slot**

# mach.lower.slot

the stack slots the walk makes for locals and temporaries, each stating the bytes its source type lays
out as public

Source: [`src/lower/slot.mach`](../../../src/lower/slot.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.lower.context`](context.md), [`mach.lower.value`](value.md), [`mach.type.kind`](../type/kind.md).

| Functions | |
| :--- | :--- |
| [`local_for`](#local_for) | a slot for a local whose storage begins here and ends where control leaves its block (`end_scopes_from`) |
| [`slot_for`](#slot_for) | a stack slot for a temporary of the source type `tid`, held in `ir`, with the bytes `tid` lays out as public stated, its storage scoped to the statement making it (`builder.temp_alloca`) |
| [`state_slot`](#state_slot) | state on the alloca of `slot`, which holds a value of source type `tid` held in `ir`, the bytes `tid` lays out as public (`secrecy.public_ranges`), nothing for a type that is no type |

---

## Functions

### local_for

```mach
pub fun local_for(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, ir: Type) res[mach.lower.value.Value, mach.base.fail.Fail]
```

a slot for a local whose storage begins here and ends where control leaves its block (`end_scopes_from`)

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the local's source type |
| `ir` | the ir type the slot holds |
| **returns** | the slot's address, or the failure of making it or of stating where its storage begins |

### slot_for

```mach
pub fun slot_for(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, ir: Type) res[mach.lower.value.Value, mach.base.fail.Fail]
```

a stack slot for a temporary of the source type `tid`, held in `ir`, with the bytes `tid` lays out as public stated,
its storage scoped to the statement making it (`builder.temp_alloca`)

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the temporary's source type |
| `ir` | the ir type the slot holds |
| **returns** | the slot's address, or the failure to make it |

### state_slot

```mach
pub fun state_slot(lc: *mach.lower.context.LowerContext, slot: mach.lower.value.Value, tid: mach.type.kind.TypeId, ir: Type) err[mach.base.fail.Fail]
```

state on the alloca of `slot`, which holds a value of source type `tid` held in `ir`, the bytes `tid` lays out as
public (`secrecy.public_ranges`), nothing for a type that is no type

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `slot` | the slot's address |
| `tid` | the source type of the value it holds |
| `ir` | the ir type it holds |
| **returns** | nothing, or the failure |

