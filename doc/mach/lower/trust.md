[mach](../README.md) / [lower](README.md) / **trust**

# mach.lower.trust

what a caller may trust of a function from its declaration alone, and the promises a declaration of one
states to mirl

Source: [`src/lower/trust.mach`](../../../src/lower/trust.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.attribute`](../front/attribute.md), [`mach.front.sema.interface`](../front/sema/interface.md), [`mach.lower.context`](context.md), [`mach.lower.signature`](signature.md), [`mach.session.module`](../session/module.md).

| Type | | |
| :--- | :--- | :--- |
| [`Trusted`](#trusted) | `rec` | what a caller may trust of a function from its declaration alone |
| [`Promising`](#promising) | `rec` | the promises a function's declaration makes, held while its declaration is added, which copies them |
| [`Own`](#own) | `rec` | what a declaration states of itself, past what it promises of its result and its parameters |

| Functions | |
| :--- | :--- |
| [`promising_init`](#promising_init) | no promises yet, which `promising_dnit` gives back |
| [`promising_dnit`](#promising_dnit) | release a promise list |
| [`promises`](#promises) | the promises `p` holds, borrowed from it |
| [`promising`](#promising-1) | the promises a declaration makes, into `out`: the facts `promised` of the result of `sig`, of the result itself where it is a pointer, and of the payload of its one pointer case where it is a tag, at the area and member the tag's placement holds it in, the fact each of `params` its `#[param]` promises, by its place among the parameters a call passes at run time, a `mut` or `ref` one reaching the bytes of what the parameter's type points at, and what `own` states of the function |
| [`declaration_mode`](#declaration_mode) | the mode the declaration `d` states its function holds constant time in: none for one a definition elsewhere may replace, as a `#[weak]` default, since what runs need not be the body that was checked |
| [`declaration_trusted`](#declaration_trusted) | what a caller may trust of the function its entry `d` of the interface `iface` declares: of a `#[weak]` default only that it is cold, since what runs need not be the body it promised of, and a rare call stays rare whichever body runs |
| [`trusted_of`](#trusted_of) | what a caller may trust of the function `decl` of module `origin`, as its module's interface publishes it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NO_PARAMS` | `Slice[mach.front.sema.interface.Param]` | `Slice[sema_interface.Param]{...}` | no parameter a promise is of |
| `UNTRUSTED` | `Trusted` | `Trusted{...}` | a declaration that states nothing a caller may trust |

## Types

### Trusted

```mach
pub rec Trusted {
    timed:    ConstantTime;
    promised: mach.front.attribute.Facts;
    params:   Slice[mach.front.sema.interface.Param];
    cold:     bool;
    pure:     bool;
}
```

what a caller may trust of a function from its declaration alone

| Field | Type | |
| :--- | :--- | :--- |
| `timed` | `ConstantTime` | the constant-time mode it states |
| `promised` | `mach.front.attribute.Facts` | the facts its `#[result]` promises of its result |
| `params` | `Slice[mach.front.sema.interface.Param]` | its parameters as its declaration states them, which hold what its `#[param]` promises of each, borrowed from the module's interface or the caller |
| `cold` | `bool` | it states `#[cold]`, so a call of it is rare. a hint of placement that changes nothing a program computes, so a caller takes it of a `#[weak]` default too |
| `pure` | `bool` | it is an `ext` function that states `#[pure]`, so a call of it reads and writes no memory past its frame |

### Promising

```mach
pub rec Promising {
    list:  std.collections.vector.Vector[Promise];
    at:    [2]u32;
    depth: usize;
}
```

the promises a function's declaration makes, held while its declaration is added, which copies them

| Field | Type | |
| :--- | :--- | :--- |
| `list` | `std.collections.vector.Vector[Promise]` | the promises |
| `at` | `[2]u32` | the members from the result down to the pointer a result promise is of |
| `depth` | `usize` | how many of `at` there are |

### Own

```mach
pub rec Own {
    pure:    bool;
    relaxed: mirl.ir.relaxation.Relaxations;
}
```

what a declaration states of itself, past what it promises of its result and its parameters

| Field | Type | |
| :--- | :--- | :--- |
| `pure` | `bool` | a call of it reads and writes no memory past its frame (`#[pure]`) |
| `relaxed` | `mirl.ir.relaxation.Relaxations` | the float relaxations its own body permits past the build's (`#[relax]`) |

## Functions

### promising_init

```mach
pub fun promising_init(lc: *mach.lower.context.LowerContext) Promising
```

no promises yet, which `promising_dnit` gives back

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | an empty list |

### promising_dnit

```mach
pub fun promising_dnit(p: *Promising)
```

release a promise list

| Parameter | |
| :--- | :--- |
| `p` | the list |

### promises

```mach
pub fun promises(p: *Promising) Slice[Promise]
```

the promises `p` holds, borrowed from it

| Parameter | |
| :--- | :--- |
| `p` | the list |
| **returns** | the promises, NO_PROMISES for none |

### promising

```mach
pub fun promising(lc: *mach.lower.context.LowerContext, sig: mach.lower.signature.FnSig, promised: mach.front.attribute.Facts, params: Slice[mach.front.sema.interface.Param], own: Own, out: *Promising) err[mach.base.fail.Fail]
```

the promises a declaration makes, into `out`: the facts `promised` of the result of `sig`, of the result itself
where it is a pointer, and of the payload of its one pointer case where it is a tag, at the area and member the
tag's placement holds it in, the fact each of `params` its `#[param]` promises, by its place among the parameters a
call passes at run time, a `mut` or `ref` one reaching the bytes of what the parameter's type points at, and what
`own` states of the function. a result sema refused as holding no such pointer promises nothing

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sig` | the function's signature |
| `promised` | the facts of its `#[result]` |
| `params` | its parameters as declared |
| `own` | what it states of itself |
| `out` | the list, emptied first |
| **returns** | nothing, or the failure |

### declaration_mode

```mach
pub fun declaration_mode(d: *mach.front.sema.interface.Declaration) ConstantTime
```

the mode the declaration `d` states its function holds constant time in: none for one a definition elsewhere may
replace, as a `#[weak]` default, since what runs need not be the body that was checked

| Parameter | |
| :--- | :--- |
| `d` | the declaration |
| **returns** | the mode |

### declaration_trusted

```mach
pub fun declaration_trusted(iface: *mach.front.sema.interface.Interface, d: *mach.front.sema.interface.Declaration) Trusted
```

what a caller may trust of the function its entry `d` of the interface `iface` declares: of a `#[weak]` default only
that it is cold, since what runs need not be the body it promised of, and a rare call stays rare whichever body runs

| Parameter | |
| :--- | :--- |
| `iface` | the interface |
| `d` | the function's entry in it |
| **returns** | what a caller may trust |

### trusted_of

```mach
pub fun trusted_of(lc: *mach.lower.context.LowerContext, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId) res[Trusted, mach.base.fail.Fail]
```

what a caller may trust of the function `decl` of module `origin`, as its module's interface publishes it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `decl` | the declaration there |
| **returns** | what a caller may trust, or the failure to find the declaration |

