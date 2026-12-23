[mach](../README.md) / [lower](README.md) / **queue**

# mach.lower.queue

the class copies and instances the object's code asks to have lowered into it after its own declarations

Source: [`src/lower/queue.mach`](../../../src/lower/queue.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.lower.context`](context.md), [`mach.session.module`](../session/module.md).

| Functions | |
| :--- | :--- |
| [`class_copy`](#class_copy) | the copy of the function `decl` of `origin`, linked as `base`, whose pointer parameters take the classes `sig` states, declared here and lowered once the module's own declarations are, of the instance `instance` of the set being read where it is one |
| [`reach_instance`](#reach_instance) | the instance `id` of the set being read, named `name`, is reached from the code being lowered: it is lowered into this object once the object's own code is, and when `local`, constant-time code calls it, its copy is local, since the walk that verifies the caller reads only the code its object holds |
| [`localize`](#localize) | the instance this object defines under `name`, reached after it was lowered from constant-time code, bound local to the object |

---

## Functions

### class_copy

```mach
pub fun class_copy(lc: *mach.lower.context.LowerContext, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId, base: mach.base.intern.StrId, sig: Type, instance: u32) res[u32, mach.base.fail.Fail]
```

the copy of the function `decl` of `origin`, linked as `base`, whose pointer parameters
take the classes `sig` states, declared here and lowered once the module's own
declarations are, of the instance `instance` of the set being read where it is one. one
name is one copy, so a copy asked for twice is asked for once

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `decl` | the declaration there |
| `base` | the function's linkage name |
| `sig` | the copy's signature |
| `instance` | the instance copied, sema_instance.NONE for a plain function |
| **returns** | the copy's function index, or the refusal |

### reach_instance

```mach
pub fun reach_instance(lc: *mach.lower.context.LowerContext, id: u32, name: mach.base.intern.StrId, local: bool) err[mach.base.fail.Fail]
```

the instance `id` of the set being read, named `name`, is reached from the code being lowered: it
is lowered into this object once the object's own code is, and when `local`, constant-time code
calls it, its copy is local, since the walk that verifies the caller reads only the code its
object holds. reached twice, it is lowered once, local when either reach is. a symbol is one
instance's alone, so another instance reached under it is a fault of the naming, never merged

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `id` | the instance's id in the set being read |
| `name` | its symbol |
| `local` | constant-time code calls it |
| **returns** | nothing, or the failure |

### localize

```mach
pub fun localize(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId)
```

the instance this object defines under `name`, reached after it was lowered from constant-time
code, bound local to the object

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the instance's symbol |

