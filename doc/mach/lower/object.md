[mach](../README.md) / [lower](README.md) / **object**

# mach.lower.object

the functions and globals of the object being built: its definitions, its declarations of what others
define, their alignment and thread model, and its anonymous constants

Source: [`src/lower/object.mach`](../../../src/lower/object.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.sema.interface`](../front/sema/interface.md), [`mach.lower.context`](context.md), [`mach.lower.signature`](signature.md), [`mach.lower.trust`](trust.md), [`mach.lower.value`](value.md), [`mach.session.module`](../session/module.md), [`mach.type.kind`](../type/kind.md).

| Functions | |
| :--- | :--- |
| [`add_function`](#add_function) | add a function to the module with what mach declares of it |
| [`define_function`](#define_function) | the module's definition of a function, whose name the source in scope writes at `span`: a reference earlier in the module declared it, and the definition takes the declaration's place |
| [`promise_pure`](#promise_pure) | state function `f` pure (`mirl.ir.function.Fact.pure`), as a function given to a pure function type is: mirl checks the statement where `f`'s body is in the unit, refusing it with the effect that breaks it, and trusts it where the body is another unit's |
| [`define_global`](#define_global) | the module's definition of the global `name`, in place of a declaration a reference made |
| [`ensure_extern_function`](#ensure_extern_function) | the module's function `name`, declared here with `linkage` when another object defines it, with what its declaration `trusted` states and the secret parameters and result its signature does, which are what a caller may trust of it |
| [`stated_callee`](#stated_callee) | the declaration a call through a value of the function type `tid` states its callee keeps, none for a type marked with no constant-time mode and not pure: the type's mode, its purity, and the secret parameters, secret result and public pointers a function of that signature declares, so the call is trusted as one naming such a function is |
| [`global_align`](#global_align) | the alignment every definition of a global of source type `sem` lowered as `ir` holds, and so the one a declaration of it may assume: the alignment its `#[align]` states, `stated`, 0 for none, the type's, and the floor the target's convention states for an array variable of its size, which a global `#[at]` places, `placed`, at the address its author states, keeps no floor of |
| [`declared_align`](#declared_align) | the alignment every definition of the module global `declaration` declares holds, of source type `sem` lowered as `ir`, as its module's interface states it (`global_align`) |
| [`origin_align`](#origin_align) | `declared_align` of the global `decl` of module `origin` |
| [`ensure_extern_global`](#ensure_extern_global) | the module's global `name` of `ty`, of source type `sem` (TYPE_NIL for bytes no source type describes), declared here with `linkage` when another object defines it, which the program never writes where `constant` holds, and which every definition holds at `align`, stated where it passes the type's own |
| [`thread_model`](#thread_model) | how a thread-local of this lowering's image is reached: an executable's own block sits at an offset the link fixes, and a shared library's at one its loader fixes at start, so a library that loads after start has no static block to hold it (no general-dynamic access is lowered) |
| [`declared_thread`](#declared_thread) | the thread model a reference to the module binding `d` declares takes, none for one that is not thread-local |
| [`add_global`](#add_global) | add a global to the module |
| [`constant_global`](#constant_global) | a read-only literal global of the module's own holding the constant `v`, whose address is the value, placed at its own alignment as literal data is |

---

## Functions

### add_function

```mach
pub fun add_function(lc: *mach.lower.context.LowerContext, data: FunctionData, info: mach.lower.context.FnInfo) res[u32, mach.base.fail.Fail]
```

add a function to the module with what mach declares of it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `data` | the function |
| `info` | what mach declares of it |
| **returns** | its index, or the builder's first failure |

### define_function

```mach
pub fun define_function(lc: *mach.lower.context.LowerContext, data: FunctionData, info: mach.lower.context.FnInfo, span: mach.base.source.Span, what: mach.lower.context.Defines) res[u32, mach.base.fail.Fail]
```

the module's definition of a function, whose name the source in scope writes at `span`: a
reference earlier in the module declared it, and the definition takes the declaration's place

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `data` | the function |
| `info` | what mach declares of it |
| `span` | where the source writes its name |
| `what` | what the object makes of the declaration |
| **returns** | its index, or the refusal of a second definition |

### promise_pure

```mach
pub fun promise_pure(lc: *mach.lower.context.LowerContext, f: u32) err[mach.base.fail.Fail]
```

state function `f` pure (`mirl.ir.function.Fact.pure`), as a function given to a pure function type is: mirl checks
the statement where `f`'s body is in the unit, refusing it with the effect that breaks it, and trusts it where the
body is another unit's

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `f` | the function |
| **returns** | nothing, or the refusal of mirl |

### define_global

```mach
pub fun define_global(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId, g: GlobalData, span: mach.base.source.Span) res[u32, mach.base.fail.Fail]
```

the module's definition of the global `name`, in place of a declaration a reference made

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | its symbol |
| `g` | the global |
| `span` | where the source writes its name |
| **returns** | its index, or the refusal of a second definition |

### ensure_extern_function

```mach
pub fun ensure_extern_function(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId, sig: mach.lower.signature.FnSig, linkage: Linkage, trusted: mach.lower.trust.Trusted) res[u32, mach.base.fail.Fail]
```

the module's function `name`, declared here with `linkage` when another object defines it, with what its declaration
`trusted` states and the secret parameters and result its signature does, which are what a caller may trust of it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | its symbol |
| `sig` | its signature |
| `linkage` | the linkage of its declaration |
| `trusted` | what its declaration states |
| **returns** | the function's index, one already under the name included, or the refusal |

### stated_callee

```mach
pub fun stated_callee(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) res[opt[mirl.ir.id.Stated], mach.base.fail.Fail]
```

the declaration a call through a value of the function type `tid` states its callee keeps, none for a type marked
with no constant-time mode and not pure: the type's mode, its purity, and the secret parameters, secret result and
public pointers a function of that signature declares, so the call is trusted as one naming such a function is. a
value of the type holds only a function declared so, which sema decides, and the declaration names no symbol

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the function type |
| **returns** | the declaration, or the refusal to make it |

### global_align

```mach
pub fun global_align(lc: *mach.lower.context.LowerContext, stated: u64, placed: bool, sem: mach.type.kind.TypeId, ir: Type) res[u64, mach.base.fail.Fail]
```

the alignment every definition of a global of source type `sem` lowered as `ir` holds, and
so the one a declaration of it may assume: the alignment its `#[align]` states, `stated`, 0
for none, the type's, and the floor the target's convention states for an array variable of
its size, which a global `#[at]` places, `placed`, at the address its author states, keeps
no floor of

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `stated` | the alignment its `#[align]` states, 0 for none |
| `placed` | a `#[at]` places it |
| `sem` | its source type |
| `ir` | the mirl type it is held in |
| **returns** | the alignment, or the refusal of its layout |

### declared_align

```mach
pub fun declared_align(lc: *mach.lower.context.LowerContext, declaration: *mach.front.sema.interface.Declaration, sem: mach.type.kind.TypeId, ir: Type) res[u64, mach.base.fail.Fail]
```

the alignment every definition of the module global `declaration` declares holds, of
source type `sem` lowered as `ir`, as its module's interface states it (`global_align`)

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `declaration` | the global's interface entry |
| `sem` | its source type |
| `ir` | the mirl type it is held in |
| **returns** | the alignment, or the refusal of its layout |

### origin_align

```mach
pub fun origin_align(lc: *mach.lower.context.LowerContext, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId, sem: mach.type.kind.TypeId, ir: Type) res[u64, mach.base.fail.Fail]
```

`declared_align` of the global `decl` of module `origin`

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `decl` | the declaration there |
| `sem` | its source type |
| `ir` | the mirl type it is held in |
| **returns** | the alignment, or the refusal |

### ensure_extern_global

```mach
pub fun ensure_extern_global(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId, ty: Type, tls: opt[mirl.ir.global.Tls], sem: mach.type.kind.TypeId, linkage: Linkage, constant: bool, align: u64) res[u32, mach.base.fail.Fail]
```

the module's global `name` of `ty`, of source type `sem` (TYPE_NIL for bytes no source
type describes), declared here with `linkage` when another object defines it, which the
program never writes where `constant` holds, and which every definition holds at `align`,
stated where it passes the type's own

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | its symbol |
| `ty` | its mirl type |
| `tls` | its thread model, none where not thread-local |
| `sem` | its source type, or TYPE_NIL |
| `linkage` | the linkage of its declaration |
| `constant` | the program never writes it |
| `align` | the alignment every definition holds it at |
| **returns** | the global's index, one already under the name included, or the refusal |

### thread_model

```mach
pub fun thread_model(lc: *mach.lower.context.LowerContext, foreign_image: bool) opt[mirl.ir.global.Tls]
```

how a thread-local of this lowering's image is reached: an executable's own block sits
at an offset the link fixes, and a shared library's at one its loader fixes at start,
so a library that loads after start has no static block to hold it (no general-dynamic
access is lowered). a thread-local another image may define is reached as a library's

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `foreign_image` | another image may define it |
| **returns** | the model |

### declared_thread

```mach
pub fun declared_thread(lc: *mach.lower.context.LowerContext, d: mach.lower.context.Declared) opt[mirl.ir.global.Tls]
```

the thread model a reference to the module binding `d` declares takes, none for one
that is not thread-local

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `d` | the binding's interface entry |
| **returns** | the model |

### add_global

```mach
pub fun add_global(lc: *mach.lower.context.LowerContext, g: GlobalData) res[u32, mach.base.fail.Fail]
```

add a global to the module

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `g` | what it is |
| **returns** | its index, or the builder's first failure, lowering's own before mirl's |

### constant_global

```mach
pub fun constant_global(lc: *mach.lower.context.LowerContext, v: mach.lower.value.Value) res[mach.lower.value.Value, mach.base.fail.Fail]
```

a read-only literal global of the module's own holding the constant `v`, whose address is the value, placed at its own
alignment as literal data is

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `v` | the constant |
| **returns** | the global's address, or the failure to make it |

