[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **convention**

# mach.front.sema.convention

calling conventions: what `#[convention]` may state, the function types a platform signature may name, and the
functions named across the convention line

a function type is called by mach's own convention or the platform's (`mach.type.CONVENTIONS`). a symbol boundary
defaults to the platform's (`sema_declared.boundary`), so the function types its signature names are those other
code calls too, and each is refused unless it is the platform's as well. a function named where a function type of
the other convention is expected crosses the line (`check.named_across`), and its value is an entry of that
convention the lowering makes

Source: [`src/front/sema/convention.mach`](../../../../src/front/sema/convention.mach)

Uses types from [`mach.base.source`](../../base/source.md), [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.sema.context`](context.md), [`mach.type.kind`](../../type/kind.md).

| Functions | |
| :--- | :--- |
| [`validate`](#validate) | `#[convention]` on a function, or on an alias of a function type, which a C-variadic one holds only as the platform's |
| [`check_decl`](#check_decl) | a function or an alias of a function type called by the platform's convention names in its signature only function types the platform's convention calls, as code other than mach's calls or hands them on |
| [`addressed`](#addressed) | note a cast between a function type mach's convention calls and an address or an integer, either way: one from the function type gives the address of mach-convention code, and one to it calls whatever the address holds by mach's convention |

---

## Functions

### validate

```mach
pub fun validate(sc: *mach.front.sema.context.SemaContext, d: *mach.front.ast.decl.Decl, attr: *mach.front.ast.decl.Attribute)
```

`#[convention]` on a function, or on an alias of a function type, which a C-variadic one holds only as the
platform's

### check_decl

```mach
pub fun check_decl(sc: *mach.front.sema.context.SemaContext, d: *mach.front.ast.decl.Decl)
```

a function or an alias of a function type called by the platform's convention names in its signature only function
types the platform's convention calls, as code other than mach's calls or hands them on

### addressed

```mach
pub fun addressed(sc: *mach.front.sema.context.SemaContext, from: mach.type.kind.TypeId, to: mach.type.kind.TypeId, span: mach.base.source.Span)
```

note a cast between a function type mach's convention calls and an address or an integer, either way: one from the
function type gives the address of mach-convention code, and one to it calls whatever the address holds by mach's
convention. either is wrong wherever the other side is the platform's, which nothing checks, so the note lists every
place it might be. every build raises it and keeps it with the module, and the store drops it unless the request
asks for the audit (BuildRequest.convention_audit)

