[mach](../README.md) / [target](README.md) / **facts**

# mach.target.facts

what a program may ask of its target while it compiles, read once from the back end a
build opens: the tag ids of mink's rows, masc's selection, and what mirl's assembled
target lays out and guarantees

Source: [`src/target/facts.mach`](../../../src/target/facts.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.float`](../base/float.md), [`mach.target.assembled`](assembled.md), [`mach.target.ct`](ct.md), [`mach.target.resolved`](resolved.md).

| Type | | |
| :--- | :--- | :--- |
| [`VaList`](#valist) | `tag` | what mirl says of the `va_list` of the target's own convention |
| [`Listed`](#listed) | `rec` | the size and alignment of a `va_list` |
| [`Registers`](#registers) | `rec` | the vector registers a vector aligns to: `narrow` the narrowest and `widest` the widest the build meets, in bits |
| [`Nans`](#nans) | `rec` | the nan a target's float operations return in each of mirl's formats, by the format's row, as mirl's folder reads it |
| [`Facts`](#facts) | `rec` | what a program may ask of its target while it compiles: the tag ids, the extents of its primitives and vectors, the selection its extensions are read against and the one its system's floor holds, what a float operation makes of a NaN, and whether its functions take `asm`, as mirl's capabilities of the target state it |

| Functions | |
| :--- | :--- |
| [`nans_none`](#nans_none) | no format's rule stated, as where no target is selected |
| [`nans_at`](#nans_at) | the rule of a float format, unstated for one mirl has no row for |
| [`nans_held`](#nans_held) | whether any format's rule is stated, as it is wherever a target is selected |
| [`traps`](#traps) | whether the target has an instruction that ends execution, which a run-time check's failure runs, as mirl declares its `unreachable`: false where it is undefined behaviour, as SPIR-V's |
| [`of`](#of) | the facts of the target `t` mirl assembled as `x`: mink's rows by their tag ids, masc's selection, and what mirl lays out and guarantees |
| [`none`](#none) | no target's facts, as where no target is selected |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FORMATS` | `usize` | `types_format.ROW_COUNT::usize` | the rows of mirl's float format table |

## Types

### VaList

```mach
pub tag VaList: u8 {
    listed: Listed;
    unlisted;
    refused: str;
}
```

what mirl says of the `va_list` of the target's own convention

| Case | Payload | |
| :--- | :--- | :--- |
| `listed` | `Listed` | its size and alignment under the target's data layout |
| `unlisted` |  | the convention has no `va_list` |
| `refused` | `str` | mirl answers none for the target, with why |

### Listed

```mach
pub rec Listed {
    size:  u32;
    align: u32;
}
```

the size and alignment of a `va_list`

### Registers

```mach
pub rec Registers {
    narrow: u32;
    widest: u32;
}
```

the vector registers a vector aligns to: `narrow` the narrowest and `widest` the widest
the build meets, in bits

### Nans

```mach
pub rec Nans {
    formats: [FORMATS]mirl.ir.type.format.Nans;
}
```

the nan a target's float operations return in each of mirl's formats, by the format's row, as
mirl's folder reads it

### Facts

```mach
pub rec Facts {
    os_id:         u32;
    arch_id:       u32;
    abi_id:        u32;
    pointer_width: u32;
    vector_bits:   u32;
    register_bits: u32;
    selected:      mach.target.resolved.Selected;
    floor:         mach.target.resolved.Selected;
    has_assembly:  bool;
    # whether a pointer is an address, or on a logical target a reference to a declared type
    flat_addressing: bool;
    # the nan each float format's operations return, which comptime folds by
    nans: Nans;
    # the `va_list` of the target's convention, which `abi_type("va_list")` declares
    va_list: VaList;
    # whether the target's C convention states how a 128-bit integer crosses a call, so an
    # `ext fun` may take or return one
    wide_stated: bool;
    # whether C compiled for the target has a 16-bit float, so an `ext fun` may take or return one,
    # which a target of no C convention refuses none of
    half_stated: bool;
    # the scalar multiplies mirl runs in time independent of their operands, which
    # `$mach.build.ct_mul` reads
    multiplies: mach.target.ct.CtMulMask;
    # the build guarantees every timing mode a soft constant-time function's code may be held
    # under, so a hard function may call a soft one
    soft_guaranteed: bool;
    # the target's convention row, whose floors align a global array variable, nil where
    # its family names none
    convention: *mink.catalog.arch.Abi;
    # whether the target's trap ends execution, as mirl declares its `unreachable`, read through `traps`
    trap_ends: bool;
}
```

what a program may ask of its target while it compiles: the tag ids, the
extents of its primitives and vectors, the selection its extensions are read
against and the one its system's floor holds, what a float operation makes of a NaN, and whether its functions take `asm`,
as mirl's capabilities of the target state it

## Functions

### nans_none

```mach
pub fun nans_none() Nans
```

no format's rule stated, as where no target is selected

### nans_at

```mach
pub fun nans_at(n: *Nans, fmt: mach.base.float.Format) mirl.ir.type.format.Nans
```

the rule of a float format, unstated for one mirl has no row for

### nans_held

```mach
pub fun nans_held(n: *Nans) bool
```

whether any format's rule is stated, as it is wherever a target is selected

### traps

```mach
pub fun traps(f: *Facts) bool
```

whether the target has an instruction that ends execution, which a run-time check's failure
runs, as mirl declares its `unreachable`: false where it is undefined behaviour, as SPIR-V's

### of

```mach
pub fun of(a: *std.allocator.Allocator, x: *mach.target.assembled.Assembled, t: *mach.target.resolved.Target) res[Facts, mach.base.fail.Fail]
```

the facts of the target `t` mirl assembled as `x`: mink's rows by their tag ids, masc's
selection, and what mirl lays out and guarantees

### none

```mach
pub fun none() Facts
```

no target's facts, as where no target is selected

