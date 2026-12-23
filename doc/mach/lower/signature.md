[mach](../README.md) / [lower](README.md) / **signature**

# mach.lower.signature

the mirl signature of a function: from its source type, a C-variadic call of it or a pack instance of it,
each parameter and result with the extension and convention the source states

Source: [`src/lower/signature.mach`](../../../src/lower/signature.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.sema.instance`](../front/sema/instance.md), [`mach.lower.context`](context.md), [`mach.type.kind`](../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`FnSig`](#fnsig) | `rec` | a function's ir signature and the source types it was lowered from, each narrow integer of it stating the extension its source type's signedness gives it |

| Functions | |
| :--- | :--- |
| [`decl_ret_sem`](#decl_ret_sem) | the source result type of the function `did` declares |
| [`bare_sig`](#bare_sig) | the ir signature `sig` with no source types |
| [`returning`](#returning) | the ir signature `sig` whose source result is `result`, which is all a declaration reads of the source types beyond its secrets |
| [`lower_fn_sig`](#lower_fn_sig) | the signature of the function `did` declares |
| [`fn_sig_of_type`](#fn_sig_of_type) | the signature a value of the source function type `tid` is called through |
| [`c_variadic_fixed`](#c_variadic_fixed) | how many parameters the C-variadic function type `tid` names, none for any other type |
| [`variadic_sig_of_type`](#variadic_sig_of_type) | the signature one call of the C-variadic function type `tid` is made through: its named parameters and then the `tail_len` types at `tail` of the arguments it passes unnamed, as mirl states a variadic call |
| [`ext_of`](#ext_of) | the extension a convention gives an integer narrower than a register: its declared signedness |
| [`pack_instance_sig`](#pack_instance_sig) | the signature of a pack instance of the function typed `fn_ty`: its fixed parameters, then one per element of the pack |
| [`instance_ref_sig`](#instance_ref_sig) | the signature an instance is referenced under: the one sema settled when it asked for it |

---

## Types

### FnSig

```mach
pub rec FnSig {
    sig:       Type;
    sem:       mach.type.kind.TypeId;
    fixed:     u32;
    extra:     *mach.type.kind.TypeId;
    extra_len: u32;
    ret:       mach.type.kind.TypeId;
}
```

a function's ir signature and the source types it was lowered from, each narrow integer of it
stating the extension its source type's signedness gives it

| Field | Type | |
| :--- | :--- | :--- |
| `sig` | `Type` | its ir signature |
| `sem` | `mach.type.kind.TypeId` | the source function type, type_kind.TYPE_NIL for a signature no source type states, as a class copy's |
| `fixed` | `u32` | how many of its parameters are the source type's own |
| `extra` | `*mach.type.kind.TypeId` | the source type of each parameter past those, a pack instance's element types |
| `extra_len` | `u32` | how many there are |
| `ret` | `mach.type.kind.TypeId` | the source type of its result, type_kind.TYPE_NIL where no source type states it |

## Functions

### decl_ret_sem

```mach
pub fun decl_ret_sem(lc: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId) mach.type.kind.TypeId
```

the source result type of the function `did` declares

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `did` | the declaration |
| **returns** | the result type, TYPE_NIL for no result or a declaration that is no function |

### bare_sig

```mach
pub fun bare_sig(sig: Type) FnSig
```

the ir signature `sig` with no source types

| Parameter | |
| :--- | :--- |
| `sig` | the ir signature |
| **returns** | the signature |

### returning

```mach
pub fun returning(sig: Type, result: mach.type.kind.TypeId) FnSig
```

the ir signature `sig` whose source result is `result`, which is all a declaration reads of the source types beyond
its secrets

| Parameter | |
| :--- | :--- |
| `sig` | the ir signature |
| `result` | the source type of its result |
| **returns** | the signature |

### lower_fn_sig

```mach
pub fun lower_fn_sig(lc: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId) res[FnSig, mach.base.fail.Fail]
```

the signature of the function `did` declares

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `did` | the declaration |
| **returns** | the signature, or the refusal |

### fn_sig_of_type

```mach
pub fun fn_sig_of_type(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) res[FnSig, mach.base.fail.Fail]
```

the signature a value of the source function type `tid` is called through

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the function type, secret or not |
| **returns** | the signature, or the refusal of a type that is no function |

### c_variadic_fixed

```mach
pub fun c_variadic_fixed(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) opt[u32]
```

how many parameters the C-variadic function type `tid` names, none for any other type

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| **returns** | the count |

### variadic_sig_of_type

```mach
pub fun variadic_sig_of_type(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, tail: *mach.type.kind.TypeId, tail_len: u32) res[FnSig, mach.base.fail.Fail]
```

the signature one call of the C-variadic function type `tid` is made through: its
named parameters and then the `tail_len` types at `tail` of the arguments it passes
unnamed, as mirl states a variadic call

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the C-variadic function type |
| `tail` | the types of the unnamed arguments |
| `tail_len` | how many there are |
| **returns** | the signature, or the refusal |

### ext_of

```mach
pub fun ext_of(lc: *mach.lower.context.LowerContext, sem: mach.type.kind.TypeId) mirl.ir.type.table.Extension
```

the extension a convention gives an integer narrower than a register: its declared
signedness. a bool is a byte read unsigned

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sem` | the source type |
| **returns** | the extension, none for a type that takes none |

### pack_instance_sig

```mach
pub fun pack_instance_sig(lc: *mach.lower.context.LowerContext, fn_ty: mach.type.kind.TypeId, elems: *mach.type.kind.TypeId, elem_len: u32) res[FnSig, mach.base.fail.Fail]
```

the signature of a pack instance of the function typed `fn_ty`: its fixed parameters, then
one per element of the pack

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `fn_ty` | the generic function's type, its last parameter the pack |
| `elems` | the element types |
| `elem_len` | how many there are |
| **returns** | the signature, or the refusal |

### instance_ref_sig

```mach
pub fun instance_ref_sig(lc: *mach.lower.context.LowerContext, item: *mach.front.sema.instance.Instance) res[FnSig, mach.base.fail.Fail]
```

the signature an instance is referenced under: the one sema settled when it asked for it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `item` | the instance |
| **returns** | the signature, or the refusal |

