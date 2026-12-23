[mach](../README.md) / [lower](README.md) / **setup**

# mach.lower.setup

making the `LowerContext` of a unit's requests, moving it from one module to the next and releasing it

Source: [`src/lower/setup.mach`](../../../src/lower/setup.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.lower.context`](context.md).

| Functions | |
| :--- | :--- |
| [`init_context`](#init_context) | make a lowering context for the `count` requests at `reqs`, which builds into `m` from the first and records its functions' facts in `unit` |
| [`module_enter`](#module_enter) | the context moved into the module `req` names, whose declarations it lowers next into the same mirl module: its scope, the instance set its code is read through and how it reads instances |
| [`dnit_context`](#dnit_context) | release a lowering context |

---

## Functions

### init_context

```mach
pub fun init_context(lc: *mach.lower.context.LowerContext, reqs: *mach.lower.context.LowerRequest, count: usize, m: *mirl.ir.module.Module, unit: *mach.lower.context.Unit) err[mach.base.fail.Fail]
```

make a lowering context for the `count` requests at `reqs`, which builds into `m` from the first
and records its functions' facts in `unit`

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `reqs` | the lowering requests, one per module the unit lowers, borrowed |
| `count` | how many there are |
| `m` | the mirl module built into, borrowed |
| `unit` | the unit the facts go to, borrowed |
| **returns** | nothing, or the refusal, which leaves nothing for dnit_context to release |

### module_enter

```mach
pub fun module_enter(lc: *mach.lower.context.LowerContext, req: *mach.lower.context.LowerRequest)
```

the context moved into the module `req` names, whose declarations it lowers next into the same
mirl module: its scope, the instance set its code is read through and how it reads instances.
what the context already lowered and reached stays, so a unit of several modules defines each
symbol once

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `req` | the module's request |

### dnit_context

```mach
pub fun dnit_context(lc: *mach.lower.context.LowerContext)
```

release a lowering context. a nil context holds nothing

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context, or nil |

