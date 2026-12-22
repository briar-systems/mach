[mach](../README.md) / [base](README.md) / **float**

# mach.base.float

binary floating point as the compiler computes it: formats, rounding, NaNs and decimals

a float type names a row of the format table and nothing else, so a new format is a new row.
comptime folds and float literals are computed in f64 and rounded once to their format, which is
exact for every narrower format. a NaN is carried bit-exactly, and what a target
makes of one is its `Nans` rule in mach.target.facts. a decimal is parsed with its fit reported,
and a value is printed back as the shortest decimal that rounds to it in its own format.

Source: [`src/base/float.mach`](../../../src/base/float.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Format`](#format) | `def` | a row of the format table, named by its index |
| [`Row`](#row) | `rec` | one float format: a sign bit, a biased exponent field and a significand with a hidden leading bit, whose exponent field of all ones holds the infinities and the NaNs |
| [`Fit`](#fit) | `def` |  |
| [`Rounded`](#rounded) | `rec` | a decimal rounded to one format: the value, carried exactly in an f64, and how it fit |
| [`Shortest`](#shortest) | `rec` | the shortest decimal that rounds back to a value in its format: digit values 0..9, and the exponent that places them, value = 0.d1 d2 . |

| Functions | |
| :--- | :--- |
| [`row`](#row-1) | the row of a format |
| [`interchange`](#interchange) | the interchange format ieee 754 names of a width, for a table that states a float by its width |
| [`holds`](#holds) | whether every value of one format is a value of another, so that a conversion is exact |
| [`common`](#common) | the narrowest format that holds every value of two others: one of the two where it holds the other, else a wider one, as binary32 is for binary16 and bfloat16 |
| [`f64_bits`](#f64_bits) | the binary64 encoding of `f` |
| [`bits_f64`](#bits_f64) | the f64 a binary64 encoding holds |
| [`f64_neg`](#f64_neg) | `f` with its sign bit flipped, a NaN and a zero included |
| [`f64_signbit`](#f64_signbit) | whether the sign bit of `f` is set, as it is for -0 and a negative NaN |
| [`round_at`](#round_at) | `f` rounded once, to nearest with ties to even, to a format, and carried back exactly in an f64 |
| [`bits_at`](#bits_at) | the encoding in a format of `v`, a value it holds: the bits `:~` reads |
| [`value_of_bits`](#value_of_bits) | the value an encoding in a format holds, carried exactly in an f64: the value `:~` makes |
| [`formats_agree`](#formats_agree) | whether two formats can meet: equal, or one of them FORMAT_NONE |
| [`unify_formats`](#unify_formats) | the format two agreeing formats meet at: `a`, or `b` when `a` is FORMAT_NONE |
| [`parse_decimal`](#parse_decimal) | the decimal `s`, its first `len` bytes, rounded once to nearest with ties to even in a format by std's parse and carried exactly in an f64, none when the parse refuses the text |
| [`fit_of`](#fit_of) | how the decimal mant * 10^exp10 fit `value`, the value it was rounded to: exact when the two are equal, an overflow when it rounded to infinity and an underflow when a nonzero decimal rounded to zero |
| [`shortest`](#shortest-1) | the shortest round-trip decimal of a positive finite nonzero value representable in the format, by exact bignum arithmetic (Steele and White's dragon4) over that format's own neighbours, ties read the way round-to-nearest-even reads them back |
| [`shortest_text`](#shortest_text) | the shortest digits spelled as a float literal, positional for a modest exponent and in scientific form otherwise, terminated, in a SHORTEST_TEXT_CAP buffer |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FORMAT_NONE` | `Format` | `0` | no format stated, as for a literal with no suffix, computed as binary64 |
| `BINARY16` | `Format` | `1` | ieee 754 binary16, the f16 type |
| `BINARY32` | `Format` | `2` | ieee 754 binary32, the f32 type |
| `BINARY64` | `Format` | `3` | ieee 754 binary64, the f64 type |
| `BFLOAT16` | `Format` | `4` | bfloat16, the bf16 type: binary32 with only the top 7 bits of its stored significand |
| `FORMAT_COUNT` | `u32` | `5` | the number of rows, FORMAT_NONE's included |
| `FIT_EXACT` | `Fit` | `0` |  |
| `FIT_INEXACT` | `Fit` | `1` |  |
| `FIT_OVERFLOW` | `Fit` | `2` |  |
| `FIT_UNDERFLOW` | `Fit` | `3` |  |
| `SHORTEST_TEXT_CAP` | `usize` | `48` |  |

## Types

### Format

```mach
pub def Format: u8
```

a row of the format table, named by its index

### Row

```mach
pub rec Row {
    name:        str;
    bits:        u32;
    precision:   u32;
    exp_bits:    u32;
    interchange: bool;
    debug:       str;
}
```

one float format: a sign bit, a biased exponent field and a significand with a hidden leading
bit, whose exponent field of all ones holds the infinities and the NaNs

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the float type's source spelling |
| `bits` | `u32` | the width of an encoding |
| `precision` | `u32` | the significand's bits, the hidden one counted |
| `exp_bits` | `u32` | the width of the exponent field, whose bias is half its range |
| `interchange` | `bool` | whether ieee 754 names it the interchange format of its width, which a width alone then states |
| `debug` | `str` | the name debuggers tell its base type by, nil where they read it by its width |

### Fit

```mach
pub def Fit: u8
```

### Rounded

```mach
pub rec Rounded {
    value: f64;
    fit:   Fit;
}
```

a decimal rounded to one format: the value, carried exactly in an f64, and how it fit.
an overflow carries +inf and an underflow of a nonzero decimal carries +0

### Shortest

```mach
pub rec Shortest {
    digits: [20]u8;
    len:    usize;
    exp10:  i64;
}
```

the shortest decimal that rounds back to a value in its format: digit values 0..9, and the
exponent that places them, value = 0.d1 d2 .. dn * 10^exp10

## Functions

### row

```mach
pub fun row(fmt: Format) Row
```

the row of a format

### interchange

```mach
pub fun interchange(bits: u32) Format
```

the interchange format ieee 754 names of a width, for a table that states a float by its width

| Parameter | |
| :--- | :--- |
| `bits` | the width |
| **returns** | its format, FORMAT_NONE for a width with none |

### holds

```mach
pub fun holds(wide: Format, narrow: Format) bool
```

whether every value of one format is a value of another, so that a conversion is exact

| Parameter | |
| :--- | :--- |
| `wide` | the format converted to |
| `narrow` | the format converted from |
| **returns** | true when it is, a format of itself included |

### common

```mach
pub fun common(a: Format, b: Format) Format
```

the narrowest format that holds every value of two others: one of the two where it holds the
other, else a wider one, as binary32 is for binary16 and bfloat16

| Parameter | |
| :--- | :--- |
| `a` | one format |
| `b` | the other |
| **returns** | the format both convert to exactly |

### f64_bits

```mach
pub fun f64_bits(f: f64) u64
```

the binary64 encoding of `f`

### bits_f64

```mach
pub fun bits_f64(bits: u64) f64
```

the f64 a binary64 encoding holds

### f64_neg

```mach
pub fun f64_neg(f: f64) f64
```

`f` with its sign bit flipped, a NaN and a zero included

### f64_signbit

```mach
pub fun f64_signbit(f: f64) bool
```

whether the sign bit of `f` is set, as it is for -0 and a negative NaN

### round_at

```mach
pub fun round_at(f: f64, fmt: Format) f64
```

`f` rounded once, to nearest with ties to even, to a format, and carried back exactly in an
f64. binary64 holds every narrower format exactly with more than twice its precision plus two
bits, so a `+ - * /` of two of its values computed in f64 and rounded here is the correctly
rounded result in it

### bits_at

```mach
pub fun bits_at(v: f64, fmt: Format) u64
```

the encoding in a format of `v`, a value it holds: the bits `:~` reads

### value_of_bits

```mach
pub fun value_of_bits(bits: u64, fmt: Format) f64
```

the value an encoding in a format holds, carried exactly in an f64: the value `:~` makes

### formats_agree

```mach
pub fun formats_agree(a: Format, b: Format) bool
```

whether two formats can meet: equal, or one of them FORMAT_NONE

### unify_formats

```mach
pub fun unify_formats(a: Format, b: Format) Format
```

the format two agreeing formats meet at: `a`, or `b` when `a` is FORMAT_NONE

### parse_decimal

```mach
pub fun parse_decimal(s: str, len: usize, fmt: Format) opt[f64]
```

the decimal `s`, its first `len` bytes, rounded once to nearest with ties to even in a format by
std's parse and carried exactly in an f64, none when the parse refuses the text

### fit_of

```mach
pub fun fit_of(value: f64, mant: *std.math.bignum.Big, exp10: i64, trunc: bool) Rounded
```

how the decimal mant * 10^exp10 fit `value`, the value it was rounded to: exact when the two are
equal, an overflow when it rounded to infinity and an underflow when a nonzero decimal rounded to
zero. `trunc` says a nonzero digit past mant was dropped, so the decimal is never exact

### shortest

```mach
pub fun shortest(v: f64, fmt: Format) Shortest
```

the shortest round-trip decimal of a positive finite nonzero value representable in the
format, by exact bignum arithmetic (Steele and White's dragon4) over that format's
own neighbours, ties read the way round-to-nearest-even reads them back

| Parameter | |
| :--- | :--- |
| `v` | the value, carried in an f64 |
| `fmt` | the format whose neighbours bound the round trip |
| **returns** | its shortest digits and their exponent |

### shortest_text

```mach
pub fun shortest_text(s: *Shortest, buf: *u8) str
```

the shortest digits spelled as a float literal, positional for a modest exponent and in
scientific form otherwise, terminated, in a SHORTEST_TEXT_CAP buffer

