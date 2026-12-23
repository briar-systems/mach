[mach](../README.md) / [lower](README.md) / **entry**

# mach.lower.entry

the entries of functions under the other calling convention, made where a function is named across the
convention line, and lowered once the module's own declarations are

Source: [`src/lower/entry.mach`](../../../src/lower/entry.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.lower.context`](context.md), [`mach.lower.signature`](signature.md), [`mach.lower.value`](value.md).

| Functions | |
| :--- | :--- |
| [`entry_function`](#entry_function) | the entry under the convention of `entered` of the function `link`, which `callee` names under its own signature `own`: a function of this module whose body calls it, defined in every object that names it across the line as one merged definition, so its address is one across the link, and weak where the target's objects hold no merged definitions |
| [`entry_of`](#entry_of) | the entry `entry_function` makes, as a function value of the convention of `entered`, or `callee` itself, under its own signature, where the function is its own entry |
| [`emit_entry`](#emit_entry) | the body of entry `e`: a call of its function with every parameter it takes, returning what the call returns |

---

## Functions

### entry_function

```mach
pub fun entry_function(lc: *mach.lower.context.LowerContext, link: mach.base.intern.StrId, callee: mach.lower.value.Value, own: mach.lower.signature.FnSig, entered: mach.lower.signature.FnSig) res[u32, mach.base.fail.Fail]
```

the entry under the convention of `entered` of the function `link`, which `callee` names under its own signature
`own`: a function of this module whose body calls it, defined in every object that names it across the line as one
merged definition, so its address is one across the link, and weak where the target's objects hold no merged
definitions

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `link` | the function's linkage name |
| `callee` | the function, as the call names it |
| `own` | its own signature |
| `entered` | the signature it is named under |
| **returns** | the entry's function index, the callee's own where it is its own entry |

### entry_of

```mach
pub fun entry_of(lc: *mach.lower.context.LowerContext, link: mach.base.intern.StrId, callee: mach.lower.value.Value, own: mach.lower.signature.FnSig, entered: mach.lower.signature.FnSig) res[mach.lower.value.Value, mach.base.fail.Fail]
```

the entry `entry_function` makes, as a function value of the convention of `entered`, or `callee` itself, under its
own signature, where the function is its own entry

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `link` | the function's linkage name |
| `callee` | the function, as the call names it |
| `own` | its own signature |
| `entered` | the signature it is named under |
| **returns** | the function value, or the refusal |

### emit_entry

```mach
pub fun emit_entry(lc: *mach.lower.context.LowerContext, e: mach.lower.context.Entry) err[mach.base.fail.Fail]
```

the body of entry `e`: a call of its function with every parameter it takes, returning what the call returns

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `e` | the entry |
| **returns** | nothing, or the failure |

