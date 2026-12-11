[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **convention**

# mach.front.sema.convention

calling conventions: what `#[convention]` may state

a function type is called by mach's own convention or the platform's (`mach.type.CONVENTIONS`), and a function named
where a function type of the other convention is expected crosses the line (`check.named_across`)

Source: [`src/front/sema/convention.mach`](../../../../src/front/sema/convention.mach)

Uses types from [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.sema.context`](context.md).

| Functions | |
| :--- | :--- |
| [`validate`](#validate) | `#[convention]` on a function, or on an alias of a function type, which a C-variadic one holds only as the platform's |

---

## Functions

### validate

```mach
pub fun validate(sc: *mach.front.sema.context.SemaContext, d: *mach.front.ast.decl.Decl, dec: *mach.front.ast.decl.Decorator)
```

`#[convention]` on a function, or on an alias of a function type, which a C-variadic one holds only as the
platform's

