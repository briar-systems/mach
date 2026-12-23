[mach](../README.md) / [lower](README.md) / **value**

# mach.lower.value

a value lowering holds: a mirl value of the function being built, or a constant, a
function or a global the builder makes a value of where an instruction uses it. a
value of an aggregate type is the address of storage holding it, typed as the aggregate,
or, where it is `whole`, a mirl value of the aggregate itself with no storage

Source: [`src/lower/value.mach`](../../../src/lower/value.mach)

| Type | | |
| :--- | :--- | :--- |
| [`ValueKind`](#valuekind) | `def` | what lowering holds a value as |
| [`Value`](#value) | `rec` | a value as lowering holds it, a constant or a name until a use puts it into code |

| Functions | |
| :--- | :--- |
| [`none`](#none) | no value, what a call of a function that gives nothing yields |
| [`ssa`](#ssa) | the mirl value `at` of the function being built |
| [`whole`](#whole) | the aggregate mirl value `at` of `ty`, held whole with no storage |
| [`zero_whole`](#zero_whole) | the aggregate of `ty` every byte of which is zero, held whole |
| [`const_int`](#const_int) | an integer constant `ty` is known to hold |
| [`const_float`](#const_float) | a float constant, held as the bits of its binary64 encoding |
| [`const_null`](#const_null) | the value of `ty` every bit of which is zero |
| [`fn`](#fn) | function `index`, an address of `ptr` called through `sig` |
| [`global`](#global) | the address of global `index`, of `ty`, into storage of `space` |
| [`constant`](#constant) | constant `c` of the module |
| [`retype`](#retype) | `v` with its type replaced by `ty`, dropping the bool byte's widened i1 |
| [`is_none`](#is_none) | whether `v` is no value |
| [`int_lit`](#int_lit) | an integer constant's low 64 bits |
| [`is_constant`](#is_constant) | whether `v` is a constant: an integer, a float, every bit zero, or a module constant |
| [`float_lit`](#float_lit) | a float constant's value |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `VAL_NONE` | `ValueKind` | `0` |  |
| `VAL_SSA` | `ValueKind` | `1` |  |
| `VAL_INT` | `ValueKind` | `2` |  |
| `VAL_FLOAT` | `ValueKind` | `3` |  |
| `VAL_NULL` | `ValueKind` | `4` |  |
| `VAL_FN` | `ValueKind` | `5` |  |
| `VAL_GLOBAL` | `ValueKind` | `6` |  |
| `VAL_CONST` | `ValueKind` | `7` |  |

## Types

### ValueKind

```mach
pub def ValueKind: u8
```

what lowering holds a value as

| Field | Type | |
| :--- | :--- | :--- |
| `none` |  | no value, what a call of a function that gives nothing yields |
| `ssa` |  | a mirl value of the function being built |
| `int` |  | an integer constant, its bits in `bits` and zero past its type's width |
| `float` |  | a float constant, the bits of its binary64 encoding in `bits` |
| `null` |  | every bit zero |
| `fn` |  | function `index` of the module, called by name or taken as an address |
| `global` |  | the address of global `index` of the module |
| `const` |  | constant `index` of the module, a scalar or an aggregate laid out as its type |

### Value

```mach
pub rec Value {
    kind:   ValueKind;
    ty:     Type;
    secret: bool;
    id:     mirl.ir.id.Value;
    bits:   u128;
    index:  u32;
    sig:    Type;
    space:  u32;
    held:   Type;
    truth:  mirl.ir.id.Value;
    truthy: bool;
    whole:  bool;
    align:  u64;
    filled: bool;
}
```

a value as lowering holds it, a constant or a name until a use puts it into code

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `ValueKind` | what it is held as |
| `ty` | `Type` | its mirl type |
| `secret` | `bool` | whether it is secret |
| `id` | `mirl.ir.id.Value` | the mirl value of a VAL_SSA |
| `bits` | `u128` | the bits of a constant |
| `index` | `u32` | which function, global or constant of the module it names |
| `sig` | `Type` | the signature a function is called through |
| `space` | `u32` | the address space of the storage an address points into, which a value retyped as its aggregate keeps |
| `held` | `Type` | what a stack slot was made to hold, none for any other value |
| `truth` | `mirl.ir.id.Value` | the i1 a bool byte was widened from, which a branch or a select reads in its place |
| `truthy` | `bool` | whether `truth` is held |
| `whole` | `bool` | an aggregate held as a mirl value of its own type, which has no address |
| `align` | `u64` | the alignment an address is known to have, which a part of a packed aggregate holds below its own type's, 0 where nothing is known past what its pointee's type states |
| `filled` | `bool` | an integer constant wider than the 128 bits of `bits` whose every bit past them is one |

## Functions

### none

```mach
pub fun none() Value
```

no value, what a call of a function that gives nothing yields

| Parameter | |
| :--- | :--- |
| **returns** | a value of kind VAL_NONE typed NONE, every other field at its empty state |

### ssa

```mach
pub fun ssa(at: mirl.ir.id.Value, ty: Type, secret: bool) Value
```

the mirl value `at` of the function being built

| Parameter | |
| :--- | :--- |
| `at` | the mirl value id |
| `ty` | its mirl type |
| `secret` | whether the value is secret |
| **returns** | a value of kind VAL_SSA |

### whole

```mach
pub fun whole(at: mirl.ir.id.Value, ty: Type, secret: bool) Value
```

the aggregate mirl value `at` of `ty`, held whole with no storage

### zero_whole

```mach
pub fun zero_whole(ty: Type) Value
```

the aggregate of `ty` every byte of which is zero, held whole

### const_int

```mach
pub fun const_int(n: u64, ty: Type) Value
```

an integer constant `ty` is known to hold. one whose bits may pass its type's width, or that is
negative, is made by `builder.const_int`, which cuts it to the width

| Parameter | |
| :--- | :--- |
| `n` | the constant, no wider than `ty` |
| `ty` | its mirl type |
| **returns** | a value of kind VAL_INT |

### const_float

```mach
pub fun const_float(f: f64, ty: Type) Value
```

a float constant, held as the bits of its binary64 encoding

| Parameter | |
| :--- | :--- |
| `f` | the constant's value |
| `ty` | its mirl type, which may be narrower than binary64 |
| **returns** | a value of kind VAL_FLOAT |

### const_null

```mach
pub fun const_null(ty: Type) Value
```

the value of `ty` every bit of which is zero

| Parameter | |
| :--- | :--- |
| `ty` | its mirl type |
| **returns** | a value of kind VAL_NULL |

### fn

```mach
pub fun fn(index: u32, ptr: Type, sig: Type) Value
```

function `index`, an address of `ptr` called through `sig`

### global

```mach
pub fun global(index: u32, ty: Type, space: u32) Value
```

the address of global `index`, of `ty`, into storage of `space`

### constant

```mach
pub fun constant(c: mirl.ir.id.Constant, ty: Type) Value
```

constant `c` of the module

| Parameter | |
| :--- | :--- |
| `c` | the module's constant id |
| `ty` | the constant's mirl type |
| **returns** | a value of kind VAL_CONST |

### retype

```mach
pub fun retype(v: Value, ty: Type) Value
```

`v` with its type replaced by `ty`, dropping the bool byte's widened i1

| Parameter | |
| :--- | :--- |
| `v` | the value to retype |
| `ty` | the new mirl type |
| **returns** | a copy of `v` typed `ty` with `truthy` cleared |

### is_none

```mach
pub fun is_none(v: Value) bool
```

whether `v` is no value

| Parameter | |
| :--- | :--- |
| `v` | the value to test |
| **returns** | true for kind VAL_NONE |

### int_lit

```mach
pub fun int_lit(v: Value) u64
```

an integer constant's low 64 bits

### is_constant

```mach
pub fun is_constant(v: Value) bool
```

whether `v` is a constant: an integer, a float, every bit zero, or a module constant

| Parameter | |
| :--- | :--- |
| `v` | the value to test |
| **returns** | true for kind VAL_INT, VAL_FLOAT, VAL_NULL or VAL_CONST |

### float_lit

```mach
pub fun float_lit(v: Value) f64
```

a float constant's value

