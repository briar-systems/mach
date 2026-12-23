[mach](../README.md) / [lower](README.md) / **secrecy**

# mach.lower.secrecy

the secrecy lowering states, and holds a declaration to

the secret and public byte ranges of a value come from its source type, laid out as its mirl type is,
and a global, a slot and a function's parameters and result state them.

a call of an `intrinsic` becomes the operation itself, so nothing but its declaration says
which of its values are secret. `:>` is the only way to a public value, so a declaration
is refused where a secret it takes, by value or in the memory an operand points to, would
come out in a public result or in public memory

Source: [`src/lower/secrecy.mach`](../../../src/lower/secrecy.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.lower.context`](context.md), [`mach.lower.signature`](signature.md), [`mach.type.kind`](../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Role`](#role) | `tag` | what an operand is to its operation |
| [`Access`](#access) | `rec` | what an operation does with the memory an operand addresses |
| [`Operand`](#operand) | `rec` | one parameter of a declaration |

| Functions | |
| :--- | :--- |
| [`held`](#held) | a declaration held to the secrecy its operands and result state: no operand is a secret address, and a secret the operation takes reaches a secret result and secret memory alone |
| [`public_ranges`](#public_ranges) | the public byte ranges of a value of source type `tid`, held in `ir` in the address space `space`, into `out`, ascending and none touching another: every byte its secret ranges leave, a tag's discriminant and padding included |
| [`secret_ranges`](#secret_ranges) | the secret byte ranges of a value of source type `tid`, held in `ir` in the address space `space`, laid out from `base`, appended to `out` in no order: a secret's every byte, an aggregate's secret members and elements, every case of a union or a tag's payload, and nothing of a tag's discriminant or of padding |
| [`global_secrecy`](#global_secrecy) | how much of a global of source type `tid`, held in `ir`, is secret as mirl reads a declaration's ranges, in the default space's layout, its ranges held in `ranges`, which must outlive the answer until the module copies it |
| [`declared_secrets`](#declared_secrets) | the secret parameters a function of signature `sig` declares, into `out`, its secret result, into `result`, and the positions of its parameters that point to storage holding no secret, into `pointers`: each as secret as its source type holds a secret in its own bytes, the bytes a pointer reaches being its pointee's and never the pointer's |

---

## Types

### Role

```mach
pub tag Role: u8 {
    value;
    address: Access;
}
```

what an operand is to its operation

| Case | Payload | |
| :--- | :--- | :--- |
| `value` |  | an input, or an address the operation neither reads nor writes through |
| `address` | `Access` | the place of memory the operation reads, writes or both |

### Access

```mach
pub rec Access {
    reads:  bool;
    writes: bool;
}
```

what an operation does with the memory an operand addresses

| Field | Type | |
| :--- | :--- | :--- |
| `reads` | `bool` | it reads the memory |
| `writes` | `bool` | it writes the memory |

### Operand

```mach
pub rec Operand {
    ty:   mach.type.kind.TypeId;
    role: Role;
}
```

one parameter of a declaration

| Field | Type | |
| :--- | :--- | :--- |
| `ty` | `mach.type.kind.TypeId` | its type |
| `role` | `Role` | what it is to the operation |

## Functions

### held

```mach
pub fun held(ctx: *mach.lower.context.LowerContext, span: mach.base.source.Span, name: str, operands: Slice[Operand], result: mach.type.kind.TypeId, unnamed: bool) err[mach.base.fail.Fail]
```

a declaration held to the secrecy its operands and result state: no operand is a secret
address, and a secret the operation takes reaches a secret result and secret memory alone

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering |
| `span` | where a refusal is reported |
| `name` | the operation's name |
| `operands` | the declaration's parameters in order |
| `result` | its return type, nil for none |
| `unnamed` | whether the operation writes memory no operand addresses, which no type says is secret |
| **returns** | ok, or the refusal or internal failure met |

### public_ranges

```mach
pub fun public_ranges(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, ir: Type, space: u32, out: *std.collections.vector.Vector[mirl.ir.global.Range]) err[mach.base.fail.Fail]
```

the public byte ranges of a value of source type `tid`, held in `ir` in the address space `space`, into `out`,
ascending and none touching another: every byte its secret ranges leave, a tag's discriminant and padding included.
padding of a type that holds a secret is written zero wherever a value of it is made or stored whole, and nothing
types a part of it, so it holds no secret

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| `ir` | the mirl type it is held in |
| `space` | the address space it is laid out in |
| `out` | the ranges, appended to |
| **returns** | nothing, or the failure |

### secret_ranges

```mach
pub fun secret_ranges(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, ir: Type, space: u32, base: u64, out: *std.collections.vector.Vector[mirl.ir.global.Range]) err[mach.base.fail.Fail]
```

the secret byte ranges of a value of source type `tid`, held in `ir` in the address space `space`, laid out from
`base`, appended to `out` in no order: a secret's every byte, an aggregate's secret members and elements, every case
of a union or a tag's payload, and nothing of a tag's discriminant or of padding

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| `ir` | the mirl type it is held in |
| `space` | the address space it is laid out in |
| `base` | the offset its ranges start from |
| `out` | the ranges, appended to |
| **returns** | nothing, or the failure |

### global_secrecy

```mach
pub fun global_secrecy(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, ir: Type, ranges: *std.collections.vector.Vector[mirl.ir.global.Range]) res[mirl.ir.global.Secrecy, mach.base.fail.Fail]
```

how much of a global of source type `tid`, held in `ir`, is secret as mirl reads a declaration's ranges, in the
default space's layout, its ranges held in `ranges`, which must outlive the answer until the module copies it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| `ir` | the mirl type it is held in |
| `ranges` | where the ranges are held, empty when given |
| **returns** | how much is secret, or the failure |

### declared_secrets

```mach
pub fun declared_secrets(lc: *mach.lower.context.LowerContext, sig: mach.lower.signature.FnSig, out: *std.collections.vector.Vector[mirl.ir.global.Secrecy], result: *mirl.ir.global.Secrecy, ranges: *std.collections.vector.Vector[mirl.ir.global.Range], pointers: *std.collections.vector.Vector[u32]) err[mach.base.fail.Fail]
```

the secret parameters a function of signature `sig` declares, into `out`, its secret result, into `result`, and the
positions of its parameters that point to storage holding no secret, into `pointers`: each as secret as its source
type holds a secret in its own bytes, the bytes a pointer reaches being its pointee's and never the pointer's. `out`
holds none where no parameter is secret, and their ranges are `ranges`, which must outlive them until the module
copies them. this is the one place a declaration's secrecy is made, of a definition and of a declaration alike, so a
caller and the definition it calls state one contract

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sig` | the function's signature |
| `out` | each parameter's secrecy, appended to |
| `result` | the result's secrecy |
| `ranges` | where the ranges are held |
| `pointers` | the positions of the public pointers, appended to |
| **returns** | nothing, or the failure |

