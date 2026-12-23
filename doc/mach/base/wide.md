[mach](../README.md) / [base](README.md) / **wide**

# mach.base.wide

the 128-bit integer helpers the language does not give

comptime carries every integer as a u128 that each operation reads as signed or unsigned, so this
module holds the sign and width questions asked of one, the multiply-add that reports overflow
and the decimal text.

Source: [`src/base/wide.mach`](../../../src/base/wide.mach)

| Functions | |
| :--- | :--- |
| [`is_negative`](#is_negative) | whether the top bit is set, the value read signed being negative |
| [`trunc`](#trunc) | the low `bits` bits of `a`, `bits` in 1..128 |
| [`sext`](#sext) | the low `bits` bits of `a` sign-extended from bit `bits` - 1, `bits` in 1..128 |
| [`fits_unsigned`](#fits_unsigned) | whether `a`, read unsigned, fits in `bits` bits |
| [`fits_signed`](#fits_signed) | whether `a`, read as signed, lies in the range of a signed `bits`-wide integer, `bits` in 1..128 |
| [`bit_length`](#bit_length) | how many bits `a` takes read unsigned, 0 for 0 |
| [`is_pow2`](#is_pow2) | whether `a`, read unsigned, is a power of two |
| [`mul_add_small`](#mul_add_small) | a * m + d, unsigned, flagging overflow |
| [`text_u`](#text_u) | the decimal text of an unsigned value, terminated, in a FORMAT_CAP buffer |
| [`text_s`](#text_s) | the decimal text of a signed value, terminated, in a FORMAT_CAP buffer |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FORMAT_CAP` | `usize` | `41` | room for any formatted value: a sign, 39 decimal digits and the terminator |

## Functions

### is_negative

```mach
pub fun is_negative(a: u128) bool
```

whether the top bit is set, the value read signed being negative

### trunc

```mach
pub fun trunc(a: u128, bits: u32) u128
```

the low `bits` bits of `a`, `bits` in 1..128

### sext

```mach
pub fun sext(a: u128, bits: u32) u128
```

the low `bits` bits of `a` sign-extended from bit `bits` - 1, `bits` in 1..128

### fits_unsigned

```mach
pub fun fits_unsigned(a: u128, bits: u32) bool
```

whether `a`, read unsigned, fits in `bits` bits

### fits_signed

```mach
pub fun fits_signed(a: u128, bits: u32) bool
```

whether `a`, read as signed, lies in the range of a signed `bits`-wide integer, `bits` in 1..128

### bit_length

```mach
pub fun bit_length(a: u128) u32
```

how many bits `a` takes read unsigned, 0 for 0

### is_pow2

```mach
pub fun is_pow2(a: u128) bool
```

whether `a`, read unsigned, is a power of two

### mul_add_small

```mach
pub fun mul_add_small(a: u128, m: u64, d: u64, overflow: *bool) u128
```

a * m + d, unsigned, flagging overflow

| Parameter | |
| :--- | :--- |
| `a` | the value |
| `m` | the multiplier |
| `d` | the addend |
| `overflow` | set to whether the result left 128 bits |
| **returns** | the result, 0 when the product overflowed and the wrapped sum when only the add did |

### text_u

```mach
pub fun text_u(a: u128, buf: *u8) str
```

the decimal text of an unsigned value, terminated, in a FORMAT_CAP buffer

### text_s

```mach
pub fun text_s(a: u128, buf: *u8) str
```

the decimal text of a signed value, terminated, in a FORMAT_CAP buffer

