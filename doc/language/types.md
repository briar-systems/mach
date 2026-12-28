# Types

Mach has a small set of compiler-shipped concrete types plus a uniform
type-construction grammar for pointers, arrays, and function types. There
are no compiler-known type aliases. Names like `bool`, `usize`, and `str`
are stdlib `def`s, and a module that does not import one cannot spell it.

## Primitive scalars

| Family | Members |
|---|---|
| Truth value | `u1` |
| Unsigned int | `u8`, `u16`, `u32`, `u64`, `u128`, `u256`, `u512` |
| Signed int | `i8`, `i16`, `i32`, `i64`, `i128`, `i256`, `i512` |
| Float | `f16`, `bf16`, `f32`, `f64` |
| Untyped pointer | `ptr` |

These names are the complete set of compiler-seeded primitive types.

A **type** may not take one of these names. `rec`, `uni`, `tag`, `def` and a
generic parameter named after a primitive are refused with `name.builtin_type`,
because every use of the name in type position resolves to the primitive, so the
declaration would be unreachable. The refusal holds for every primitive the
compiler ships, so a primitive added later refuses an existing type of its name
rather than silently changing what the name means:

```mach error is a built-in type
pub def f16: u16; # error: `f16` is a built-in type
```

A `use` or `fwd` binds a name as a declaration does, so one that gives a type
such a name is refused the same way, also where importers would reach it as
`m.f16`. A name spelled as a vector (`f32x4`) is refused for a type with
`decl.vector_spelled_name`, declared or imported.

A value, function or field may take the name, since it never stands in type
position:

```mach
val f16: i64 = 7;  # fine: values are a different position
```

### Half precision

`f16` is IEEE 754 binary16: a sign bit, 5 exponent bits and 10 significand
bits, with `$size_of` 2 and `$align_of` 2, which is what C's `_Float16` has on
every ABI mach targets. Its largest finite value is 65504, its smallest normal
2^-14 and its smallest subnormal 2^-24. It is a float like the other two:
`$is_float(f16)` holds, every float operator applies with the result correctly
rounded to binary16, literals take the `f16` suffix
([literals.md](literals.md#typed-suffixes)), and compile-time evaluation
computes in binary16 exactly, with the rounding, subnormals and overflow to
infinity of the emitted code:

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val a:   f16 = 1.5;
    val b:   f16 = a * 2.0 + 0.25f16;  # 3.25, rounded once to binary16
    val max: f16 = 65504.0;            # the largest finite f16
    val inf: f16 = max + max;          # overflows to infinity
    if (b:~u16 != 0x4280 || inf:~u16 != 0x7C00)    { ret 1; }
    if ($size_of(f16) != 2 || $align_of(f16) != 2) { ret 2; }
    ret 0;
}
```

Every target realizes `f16`, including one with no half-precision hardware:
where the target has no instruction for an operation, the compiler emits it as
inline integer and binary64 code, never a call to a runtime helper, so a
freestanding link needs nothing extra. Which targets compute natively, and why
the result is the same bits either way, is on
[operators.md](operators.md#half-precision-arithmetic). The conversions are on
[operators.md](operators.md#f16-conversions), the lane form `f16xN` under
[SIMD vectors](#simd-vectors) below, and the calling conventions on
[ext-fun.md](ext-fun.md#f16-and-_float16).

### bfloat16

`bf16` is bfloat16: a sign bit, 8 exponent bits and 7 significand bits, the top
half of an `f32`. `$size_of` and `$align_of` are 2, which is what C's `__bf16`
has. It has the range of `f32` at the precision of about two decimal digits: its
largest finite value is about 3.39e38, its smallest normal 2^-126 and its
smallest subnormal 2^-133. Infinities, NaNs and subnormals are as in the other
floats, and no operation flushes a subnormal to zero except on spirv, where a
Vulkan device may flush an `f32` subnormal and with it a `bf16` one.

It behaves as `f16` does. `$is_float(bf16)` holds, every float operator applies
with the result correctly rounded to bfloat16, literals take the `bf16` suffix,
`bf16xN` is a vector, and compile-time evaluation gives the bits of the emitted
code:

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val a:   bf16 = 1.5;
    val b:   bf16 = a * 2.0 + 0.25bf16;  # 3.25
    val big: bf16 = 3.0e38;              # far past the largest f16
    val inf: bf16 = big + big;           # overflows to infinity
    if (b:~u16 != 0x4050 || inf:~u16 != 0x7F80)      { ret 1; }
    if ($size_of(bf16) != 2 || $align_of(bf16) != 2) { ret 2; }
    ret 0;
}
```

`bf16` and `f16` are different types of one size. `::` converts between them and
rounds, `:~` moves the bits, and neither happens implicitly. Every target realizes
`bf16`: the arithmetic is on
[operators.md](operators.md#bfloat16-arithmetic), the conversions on
[operators.md](operators.md#bf16-conversions) and the calling conventions on
[ext-fun.md](ext-fun.md#bf16-and-__bf16).

### Floats on a target with no float unit

`f16`, `bf16`, `f32` and `f64` and every float operator are available on every target,
whatever unit its instruction set selects. Where the selection computes a width
in no unit, as a RISC-V selection without `f` and `d` (`rv32imc` or `rv32imac`
under `ilp32`, `rv64imac` under `lp64`) computes every width, or one with `f`
alone computes `f64`, each operation on that width is a call of a helper the
compiler writes into the program as integer code: the arithmetic operators,
`%`, the comparisons, and the conversions to and from integers and between
widths, each correctly rounded to nearest with ties to even. A value of such a
width crosses a call or a return as its encoding, where the calling convention
places it (`ilp32` and `lp64` in integer registers). Nothing is refused for the
missing unit and nothing extra is linked. Which widths a selection computes in a
unit is on [manifest.md](manifest.md), under the RISC-V instruction sets.

### 128-bit integers

`u128` and `i128` are integers like the others: every arithmetic, bitwise,
shift, comparison and conversion operator applies, literals take the `u128`
and `i128` suffixes, comptime evaluates them exactly, and `$size_of` is 16
with `$align_of` 16, which is what C's `__int128` has on every ABI mach
targets. SPIR-V has no C ABI, and its `$align_of` is 8, its 64-bit word's.

No target has a 128-bit register. A 128-bit value is **realized** as words of
the widest width the target computes at, the way a vector wider than the
vector register is realized as pieces: two 64-bit words on x86-64, aarch64,
riscv64 and wasm32, and four 32-bit words on riscv32. Addition and subtraction
carry across the words, shifts move bits between them, and a comparison decides
on the high word first. The width a target computes at is a declaration of its
machine model, not a consequence of its name, and every target realizes every
integer width this way, so no target refuses a 128-bit integer. SPIR-V
splits a 128-bit integer into 64-bit words as it does any integer wider than its
widest arithmetic, so it needs `Int64`, and since SPIR-V has no 128-bit type
it holds one in memory as an array of its two words, low word first: a local,
a global, an initializer, a member and a block member are each that array
(`OpTypeArray` of the 64-bit integer, with an `ArrayStride` of 8 in a block),
and each access reaches its words as the array's elements.

Three operations have a shape worth knowing:

- **Widening multiply.** `(a::u128) * (b::u128)` with `a` and `b` 64-bit is
  recognized as the full 64 x 64 product and compiles to the target's one
  widening instruction, never to a 128 x 128 multiply. Its high half,
  `(... >> 64)::u64`, is one high-multiply instruction (`mul` on x86-64,
  `umulh` on aarch64, `mulhu` on riscv64) and its low half `(...)::u64` is
  the plain multiply. The same holds for `i128` from `i64` operands, with the
  signed forms. A `u128 * u128` product that is not of that shape is the
  schoolbook over its lanes, three multiplies and the widening one.
- **Division and remainder** at 128 bits have no instruction on any target
  and are calls into helpers the compiler provides with the program.
- **Vectors** have lanes of 8 to 64 bits, so `u128x2` is not a vector type.
  It is refused with `vector.invalid_type`, naming the lane rule.

The secrecy page states which 128-bit operations a secret may reach
([secrecy.md](secrecy.md)), and the calling conventions for `u128` and `i128`
across an `ext fun` boundary are on [ext-fun.md](ext-fun.md).

### 256 and 512-bit integers

`u256`, `i256`, `u512` and `i512` are integers like the narrower widths: every
operator applies at run time, and conversions to and from every other integer
width follow the same rules. Size and alignment are mirl's layout of the width
on the target, and code generation is mirl's legalisation of the width over
the target's registers. A target whose layout holds no such width refuses the
type where it is laid out.

Constants at these widths are held in 128 bits:

- No literal suffix names them, and a literal or constant of one of them
  reaches what an `i128` holds: `-2^127` to `2^127 - 1` for `i256` and `i512`,
  and `0` to `2^127 - 1` for `u256` and `u512`. A literal outside that range is
  refused with `const.out_of_range`. A signed one extends to the full width by
  its sign.
- Comptime evaluation reads a value of one of them as an untyped integer, exact
  to 128 bits, with any overflow past that refused. So a comptime cast of a `u128` past
  `2^127 - 1` to one of them is refused with `comptime.cast_range`.

`u1` is the truth value: one byte holding 0 or 1, with its layout read from mirl's
row of the one-bit integer. Comparisons, `&&`, `||`, `!` and `sel` produce it, and a
condition requires it. It has `&`, `|`, `^`, `==` and `<` but no arithmetic, so it stays
0 or 1. Arithmetic and `~` on a `u1` are refused with `type.mismatch`, and a
condition of any other type with `condition.type`. `x::u1` asks whether the
integer `x` is non-zero. A float cast to `u1` is refused with `cast.invalid`, so
a float is compared instead (`x != 0.0`). There is no `i1`.

There is no compiler `bool`. `bool` is a stdlib alias, `def bool: u1;`, with `true` /
`false` as stdlib `val`s (`1` / `0`), see [def.md](def.md).

## SIMD vectors

A vector type is a **form**, not a fixed list: any primitive numeric element
followed by `x` and a lane count.

On a 128-bit target the spellings that fill one vector register are:

```mach fragment
f16x8  bf16x8  f32x4  f64x2     # float lanes
i8x16  i16x8  i32x4  i64x2      # signed integer lanes
u8x16  u16x8  u32x4  u64x2      # unsigned integer lanes
```

The spelling is `<u|i|f|bf><width>x<count>` with a **single** `x`. A name like
`f32x4x4` is not a vector type (it resolves as an ordinary identifier). A matrix
is an algorithm over vectors and belongs in a library over vector elements, not
the language.

A vector spelling is recognized only in **type position**, so a *value* may still
be named `f32x4` without colliding with the type:

```mach
val f32x4: i64 = 7;  # fine: values are a different position
```

A **type** may not. `rec`, `uni`, `tag`, `def` and a generic parameter reject a name
spelled as a vector form with `decl.vector_spelled_name`, because a type declared
with a vector's name would be silently unreachable. Every use in type position
resolves to the vector instead:

```mach error is spelled as a vector type
rec f32x3     { x: f32; } # error: `f32x3` is spelled as a vector type
tag f32x4: u8 { empty; } # error: `f32x4` is spelled as a vector type
```

This holds for any well-formed spelling, so the name cannot be claimed by a type
and then collide with the vector it spells.

Two rules bound the form, and **neither depends on the target**. Each is refused
with `vector.invalid_type`, as is a lane type outside the lane rule below:

- **At least 2 lanes.** `f32x1` is refused. A one-lane vector is just its scalar.
- **At most 65535 lanes.** A compiler limit, not a machine one: the lane count is
  carried as a 16-bit field through code generation.

Everything else is legal at every width. `f32x3` is 96 bits, `f32x8` is 256, and
both compile on every target, including one with no vector unit at all.

**Width is a realization question, not a legality one.** How a shape is realized
does depend on the target, and there are three answers. A shape that fits a
vector register is one packed instruction where the operation has a packed form.
A shape wider than the register is one packed instruction per register-width
piece. Per-lane scalar code serves where the operation has no packed form for the
lane shape, or on a target with no vector unit (rv64gc today). All three
compute identical lanes (the expansion is a fixed unroll, never a reassociation),
so only performance varies. The `simd` manifest lever (see
[manifest.md](manifest.md)) reports or refuses the scalar cases if a project
cannot afford them.

**A shape wider than the register is split into register-width pieces.** On
x86-64 and aarch64, whose vector register is 128 bits, an `i32x8` is two `i32x4`
pieces, each its own register, and one `+` is two packed adds. The last piece
holds whatever lanes are left, so an `i32x9` is two `i32x4` pieces and a
one-lane piece. A lane-wise operation (arithmetic, bitwise, compare, select,
shift, a conversion that keeps its lanes in place) runs on each piece. One that
moves lanes between pieces has its own lowering over the pieces: a range
`v[start, count]` reads the pieces it crosses and joins them, a widening
conversion or multiply writes each half of a source piece into its own result
piece (`i16x8` to `i32x8` is `pmullw`/`pmulhw` with `punpcklwd`/`punpckhwd` on
x86-64, and `smull` with `smull2` on aarch64), and a narrowing one joins the
narrowed lanes of its pieces. A reduction written over the lanes reads each lane
from its piece. An operation with no packed form for the lane shape (a 64-bit
lane multiply on x86-64) runs lane by lane on each piece, and a build with debug
information warns at its site (`vector.scalarize`), or every build refuses it
under `simd = "require"` (see
[operators.md](operators.md#legality-is-target-independent-realization-is-not)).

The piece width is the target's **declared** vector width, not its name, so a
target that gains wider vector registers gets **better code**, not new
spellings: one that declares a 256-bit register holds an `i32x8` whole. x86-64
declares one per lane kind: with `avx` its float lanes (`f16`, `f32`, `f64`)
compute at 256 bits, and with `avx2` (`x86-64-v3`) its integer lanes do too, so
under `x86-64-v3` an `i32x8`, an `i16x16` or an `f64x4` is one `ymm` register
and one VEX.256 instruction per operation, and an `i32x16` is two such pieces.
SPIR-V, whose vectors are values rather than registers, splits nothing. A secret
vector keeps its secrecy on every piece.

`ptr` is not a lane element: its width is target-defined rather than a scalar bit
count, so `ptrx2` is not a vector spelling. A lane is an integer of 8 to 64 bits,
an `f16`, a `bf16`, an `f32` or an `f64`.

**`f16` lanes.** `f16xN` is a vector like any other: `+ - * /` and the
comparisons apply lane-wise, a comparison gives a `u16xN` mask, `::` converts each
lane with the scalar `f16` rule, and `:~` reads the bits (`f16x8:~u16x8`). Every
lane is bit for bit what the scalar operation gives on the same target, whichever
way the target realizes the shape:

| target | `f16` lane arithmetic | `f16` lane comparisons |
|---|---|---|
| aarch64, x86-64, riscv64, riscv32 | each lane widened to `f32` as integer code on its encoding, computed by the scalar `f32` operation and narrowed back. x86-64 with `f16c` converts the whole vector by instruction and computes on `f32` lanes | each lane widened to `f32` and compared there by the scalar comparison |
| spirv with `Float16` | the core float instructions on an `f16` vector | the same |
| spirv without `Float16` | the lanes widened to `f32` lanes as integer code on their encodings, computed there and narrowed back, at the vector's width | the lanes widened to `f32` lanes and compared there |

The widening and narrowing are the inline expansion (see
[operators.md](operators.md#half-precision-arithmetic)), except on x86-64 with
`f16c`, where a cast of the whole vector to or from `f32` lanes is one
`vcvtph2ps` or `vcvtps2ph` and arithmetic converts whole vectors with them. A
fused multiply-add stays lane by lane, as one packed rounding would not give its
result. A comparison makes no NaN and every widening is exact, so comparing in
`f32` gives the scalar mask. x86-64 has no packed `f16`
arithmetic below AVX-512 FP16, and mach does not emit AVX-512 FP16.

**`bf16` lanes.** `bf16xN` has the operators of `f16xN`, a comparison gives a
`u16xN` mask and `:~` reads the bits (`bf16x8:~u16x8`). On every target the lanes
are widened to `f32`, computed or compared there and narrowed back once, so each
is bit for bit what the scalar operation gives.

### Size and alignment

`$size_of` is **lane-derived**: the lanes are packed, `lanes x element size`
bytes, and that extent is rounded up to a multiple of `$align_of`, as every
type's size is. A vector that aligns to a single lane has no padding, so
`f32x3` is 12 bytes. One that aligns to a register width is padded when its
lanes are not a multiple of that width: `f32x5` holds 20 bytes of lanes, aligns
to 16 and is 32 bytes.

| type | `$size_of` | `$align_of` |
|---|---|---|
| `f16x4`, `bf16x4` | 8 | 2 |
| `f16x8`, `bf16x8` | 16 | 16 |
| `f32x2` | 8 | 4 |
| `f32x3` | 12 | 4 |
| `f32x4` | 16 | 16 |
| `i16x4` | 8 | 2 |
| `f32x5` | 32 | 16 |
| `f32x8` | 32 | 16 (32 where the target's vector register is 256 bits) |
| `i32x9` | 48 (64 where the register is 256 bits) | 16 (32 there) |

`$align_of` has **two rungs, each for its own reason**. A vector *narrower* than
the vector register is a packed aggregate that loads piecewise, so it aligns to a
single lane. One that *fills* the register aligns to its whole size, because the
machine's vector load requires it. One *wider* than the register is split into
register-width pieces, each loaded and stored on its own, so it aligns to the
register width (16 for `f32x8`, not 32), because each piece is one 16-byte load
and a larger alignment would serve none of them.

The register is the widest the target's selected extensions give it. On x86-64
with `avx` it is the 32-byte `ymm`, and a vector aligns to the widest register it
fills: 32 for `f32x8`, `i32x8` and every wider vector, 16 for `f32x4` and for a
vector of 20 to 31 bytes of lanes (which is then 32 bytes in size), and a lane
for one narrower than 16 bytes, matching the psABI alignment of `__m256` and
`__m128`.

The first rung is what makes `[N]f32x3` a usable packed vertex buffer: padding
`f32x3` to 16 bytes would make it indistinguishable from `f32x4` in memory.

A record holding a vector keeps that layout, so it is not always the record C
lays out: C aligns a vector type to its whole size. A `u8` followed by one of
these has this size and alignment:

| member after the `u8` | Mach | C |
|---|---|---|
| `f32x2` | 12, 4 | 16, 8 |
| `u16x4` | 10, 2 | 16, 8 |
| `u8x32`, 16-byte vector register | 48, 16 | 64, 32 |

A record shared with C states the alignment on a record around the vector, since
`#[align]` applies to a type and not to a field:

```mach
#[align(8)]
rec Float2 {
    v: f32x2;
}

rec Vertex {
    kind: u8;
    uv:   Float2;  # at offset 8, as a C two-float vector member is
}
```

Arrays of vectors (`[4]f32x4`) and pointers to vectors (`*f32x4`) are ordinary
composite types over a vector element.

**Literals** are full-arity: one initializer per lane, mirroring array literals.
The lane count must match exactly. Too few or too many lanes is refused with
`vector.literal_length`.

```mach fragment
val v: f32x4 = f32x4{1.0, 2.0, 3.0, 4.0};
val w: i32x4 = i32x4{1, 2, 3, 4};
```

An uninitialized vector local default-initializes to all-zero lanes:

```mach
var z: i32x4;  # every lane is 0
```

A literal is for a constant or for lanes assembled from unrelated scalars, and it
is built lane by lane whatever its lanes read. Loads, stores and halves are ranges.
**A window onto memory is a range converted to a vector.** `p[i, 4]` is the four
elements at `p[i]` as a `[4]f32` value, and `::` between `[N]T` and `TxN` moves
those elements into the lanes and back. The store is the same range as the
assignment target:

```mach fragment
val a: f32x4 = p[i, 4]::f32x4;          # load the four floats at p[i]
p[i, 4] = (a * a)::[4]f32;              # store four floats at p[i]
```

The load is one unaligned vector load and the store one vector store (`movups` on
x86-64), with no array value in between, so any element offset is valid. Nothing
requires `i` to be a multiple of the lane count. `::` between an array and a
vector is type-checked like every other `::`: the element type and the count must
be the same on both sides, so `[4]i32` does not convert to `f32x4`
(`cast.vector_element`) and `[8]i16` does not convert to `i32x4`
(`cast.vector_shape`). The range and the conversion are described with the
index and cast operators in [operators.md](operators.md#range).

**The reinterpret is the bit-level view.** `@((?A[i]):~*f32x4)` reads the sixteen
bytes at `A[i]` as an `f32x4` and stays legal. It lowers to the same load. It
reads bytes, so the pointer's element type and the vector's lane type must agree
in size and meaning: `(?A[i]):~*f32x4` over a `*f32` is the four floats at `i`,
over a `*i32` it is their bits.

**Half a vector is a range of its lanes.** `v[start, count]` on a vector is the
vector of those `count` lanes, so `v[4, 4]` on an `i16x8` is an `i16x4`. Widening
a half lane by lane is the range followed by a vector `::`:

```mach fragment
val lo: i32x4 = v[0, 4]::i32x4;         # widen the low half of an i16x8
val hi: i32x4 = v[4, 4]::i32x4;         # widen the high half
```

Where the target packs the lane-halving extension (x86-64, aarch64) each line is
that one instruction, signed or unsigned by the source lanes, and elsewhere it is the
lane path. A vector range's start is a comptime constant, as a lane index is, and
it takes at least 2 lanes (one lane is `v[i]`). A one-lane range is refused with
`vector.range_width`.

**Lane access** `v[i]` reads or writes a single lane. The index must be a
comptime constant in `[0, lanes)`. A dynamic (runtime) lane index is not
supported in this increment and is refused with `vector.lane_index_dynamic`. The
bound is the same compile-time rule an array gets, reported the same way:
`v[4]` on a `u32x4` is `index 4 is out of bounds for `u32x4` of length 4`.

```mach fragment
var v: f32x4 = f32x4{1.0, 2.0, 3.0, 4.0};
val x: f32 = v[0];              # read lane 0
v[3] = 9.0;                     # write lane 3
```

There are no casts between a scalar and a vector in this increment: neither an
implicit scalar-to-vector conversion nor a `1.0::f32x4` reinterpret is legal. Between
two vectors with the same lane count, `::` converts each lane with the scalar
rule (a lane of `-7` becomes `-7.0` in `i32x4::f32x4`), and `:~` reads the
bits of any vector of the same byte size. The lane-wise operators and the
comparison-to-mask rule are in [operators.md](operators.md), including the
shifts, whose two forms are `v << w` with `w` a count of the same shape,
shifting each lane by its own count, and `v << n` with `n` any scalar integer,
shifting every lane by `n`. A shift's count is a parameter of the shift, not an
operand combined with the value, so it is the one place a scalar meets a
vector. What a target without hardware SIMD does with a vector
operator is the `simd` profile lever ([manifest.md](manifest.md),
[policy.md](policy.md)).

## Handles

A **handle** is a type whose representation is not the program's: the owning target
mints it. Most kinds name a **resource** the pipeline binds, and a shader reads a texture
through one. A kind may instead be a **value** the program holds, as a SPIR-V cooperative
matrix is, and the target's handle catalog states which each kind is.

The language knows only the machinery. A handle is a **bodyless `def`** carrying
`#[handle(target, constructor, operands...)]`, and which constructors exist, what
operands each takes, and what an operand means all belong to the named target:

```mach fragment
#[handle("spirv", "image", f32, "2D", 0, 0, 0, 1, "Unknown")]
pub def Texture2D;

#[handle("spirv", "sampled_image", Texture2D)]
pub def Sampler2D;

#[handle("spirv", "sampler")]
pub def Sampler;
```

`def` is the carrier because it already means "this name denotes a type" and
promises no fields and no storage, which is exactly what a handle is. There is no
body because the target supplies the definition.

The spirv `image` constructor takes the seven operands of `OpTypeImage` in its
order: the texel scalar, written as the type itself (`f32`, `i32`, `u32`, `i64` or `u64`), `Dim`, `Depth`, `Arrayed`, `MS`, `Sampled` and the
`Image Format`, then the optional `Access Qualifier`. An operand SPIR-V defines as an
enumerant, `Dim`, `Image Format` and `Access Qualifier`, is written as the string
SPIR-V's grammar names it by, such as `"2D"`, `"Cube"`, `"Unknown"` or `"Rgba8"`, and a
name the grammar does not state is refused with the names it does. `Depth`,
`Arrayed`, `MS` and `Sampled` are numbers. The format is required, and `"Unknown"` is
the usual choice for a sampled image. `Sampled` `1` is an image read through a sampler and `2` a storage
image, read and written directly and bound through `#[gpu.storage]` (see
[attributes.md](attributes.md)). A storage image of a known format needs no device
feature to read or write, and a format other than `Rgba32f`, `Rgba16f`, `R32f`,
`Rgba8`, `Rgba8Snorm` and the `Rgba32`, `Rgba16`, `Rgba8` and `R32` integer forms
declares `StorageImageExtendedFormats`. An `Unknown` storage image is read and
written under `StorageImageReadWithoutFormat` and `StorageImageWriteWithoutFormat`,
which `vulkan1.3` accepts and an earlier `env` accepts only with the
`StorageImageReadWithoutFormat` and `StorageImageWriteWithoutFormat` extensions (see
[manifest.md](manifest.md#instruction-set-extensions)). A format must match the
texel scalar: a float or normalized format is read as `f32`, a signed integer
format as `i32` and an unsigned one as `u32`, `R64i` as `i64` and `R64ui` as `u64`
(Vulkan's image format and type matching, `VUID-StandaloneSpirv-Image-04965`). Each
format's number and component count is masc's typing data, which the target's handle
catalog reads, and a declaration whose texel scalar is not its format's number is refused
with `handle.arguments`, naming the format operand. A module declares its integer types without
signedness, except the `Sampled Type` of an image of signed texels, which is a signed
integer: one of a signed integer format, or one of `Unknown` format whose texel scalar is
`i32` or `i64`, so every access to its texels is signed as Vulkan requires (the
signedness of an access is its image's `Sampled Type`'s where it sets neither `SignExtend`
nor `ZeroExtend`), in every `env`. Each texel the instruction reads or writes, or an
atomic reaches through a texel pointer, is that signed integer, reinterpreted from or to
the `i32` the program holds. `R64ui` and `R64i` hold 64-bit texels,
the texel scalar `u64` or `i64`, and declare `Int64ImageEXT`, which needs the
`Int64ImageEXT` and `SPV_EXT_shader_image_int64` extensions.

`Depth` `1` is a **depth image**, the shadow map a depth comparison samples, and
`0` any other. Only a depth image is sampled by the `OpImage*Dref*` comparisons
(see [attributes.md](attributes.md)), and it is read without one like any other
image. Vulkan places no `Depth` constraint on a storage image, so a storage image
may declare `1` too, though no comparison reads it: a comparison samples through a
sampler. `2` states no indication either way, which SPIR-V's `OpTypeImage` admits and
Vulkan places no rule on, so it is accepted, and a comparison reads it as it reads a
depth image, since a comparison asks only that `Depth` is not `0`.

```mach fragment
#[handle("spirv", "image", f32, "2D", 1, 0, 0, 1, "Unknown")]
pub def ShadowMap;

#[handle("spirv", "sampled_image", ShadowMap)]
pub def ShadowSampler;
```

`MS` `1` is a **multisampled** image. SPIR-V's `OpTypeImage` places no rule on which
`Dim` holds one, and states each multisample rule on the instruction that reads the
image, so each is refused at the call with `op.operand_value`: a sample, a gather and a
level-of-detail query take only an image whose `MS` is `0`, `OpImageQuerySamples` only a
`2D` one whose `MS` is `1`, and a fetch or read of one takes the `Sample` image operand
(see [attributes.md](attributes.md)). A `sampled_image` may compose over one, which
`OpImageFetch` then reads through `OpImage`, though no sampling instruction takes it. A
multisampled sampled image needs no capability. A multisampled storage image
declares `StorageImageMultisample`, and an arrayed one `ImageMSArray` too, each
under the extension of its name: Vulkan's `shaderStorageImageMultisample` enables
both, so a target whose consumer enables it names both.

The operands are ordinary comptime constants, except where the constructor's part
takes a **type name**. An image's texel scalar is the scalar itself (`f32`) or an
alias of it, and a constructor that composes over another handle names that handle,
so `Sampler2D` names the image it wraps rather than restating that image's operands
and cannot disagree with it. These are the only places an attribute argument is read
as a type, and a name there that is neither a scalar nor a handle is refused.

Every rule a handle carries follows from its kind, and the set is fixed and closed
rather than varied per declaration:

- no fields, no indexing, no construction
- it cannot be a record or union field, or a tag's payload
- it cannot sit inside an array or behind a pointer to a pointer
- its extent is declared by the owning target
- a resource is a module binding with a descriptor, never a local, and reaches an
  operation only by being passed to one
- a value is a local, assigned, passed and returned as any value is, zero in a `var` with
  no initializer, and never a module binding (see
  [gpu.md](gpu.md#cooperative-matrices))

A handle anywhere its kind does not allow is refused with `handle.storage`, and a
resource bound by no descriptor with `handle.unbound`.

A generic function takes a handle as a type argument, and each instance is held to
these rules as the same function written out would be: the handle is passed by value,
behind a pointer to it, or returned, never placed in an array, and named as a local only
where it is a value. A generic record, union or tag is refused a type argument that would put a handle
in one of its fields or payloads, directly or behind a pointer, array or secret, since
that instance is a record holding a handle.

A pointer to a handle is the address of its binding, or of the local a value is in, and
that is the only indirection a handle takes. A pointer to a pointer to a handle, or any deeper chain, is refused in
every annotation (a parameter, a result, a local, a field or a type argument), since
the inner pointer would be one the program stores and may reassign, so the handle
would trace to no binding.

`$size_of` a resource's handle is the target's pointer size, and `$align_of` its alignment: it is
a name for a resource, and a pointer is the shape every target already has for that, so
a handle sizes as `ptr` does on the same build. On SPIR-V that is the physical pointer's
8 bytes where the target selects `PhysicalStorageBufferAddresses`, as `vulkan1.3` and no
`env` do, and under logical addressing alone, where a pointer has no size, `$size_of` a
handle is refused with `spirv.unsupported` as `$size_of(ptr)` is. On a target that mints
no such type the declaration is **inert**: it still denotes a type and still sizes, and
an operation over it is an undefined symbol at link. `$size_of` and `$align_of` a handle
that is a value are refused with `handle.storage` on every target, since only the target's
driver knows how one is held.

An `image` of `Dim` `SubpassData` is a **subpass input**, which reads the attachment a
previous subpass wrote at the fragment's own place. It is declared with `Sampled` `2`,
the `Unknown` format and `Arrayed` `0`, its `MS` matching the attachment's samples, and
a module binding of one carries `#[gpu.storage(set, binding)]` and
`#[gpu.attachment(index)]`, the input attachment it reads. It is read by `OpImageRead`
at the coordinate (0, 0), from a fragment stage alone (see
[gpu.md](gpu.md#gpuattachmentindex-and-subpass-inputs)):

```mach fragment
#[handle("spirv", "image", f32, "SubpassData", 0, 0, 0, 2, "Unknown")]
pub def SubpassInput;

#[gpu.storage(0, 0)] #[gpu.attachment(0)] var albedo: SubpassInput;
```

A target refuses an operand combination its constructor spells but it cannot emit,
naming the operand rather than the declaration, with `handle.arguments`. The SPIR-V
target's handle catalog refuses a `Depth` other than `0`, `1` or `2`, an `MS` or
`Arrayed` other than `0` or `1`, a `Dim` the grammar does not state, a `Sampled` other
than `1` or `2` (Vulkan's `VUID-StandaloneSpirv-OpTypeImage-04657`), a texel scalar that
is not its format's number, a `SubpassData` image whose `Sampled` is not `2`, whose format
is not `Unknown` (SPIR-V 1.6, `OpTypeImage`) or whose `Arrayed` is not `0`
(`VUID-StandaloneSpirv-OpTypeImage-06214`), and a `sampled_image` over an image whose
`Sampled` is not `1` (`VUID-StandaloneSpirv-OpTypeSampledImage-06671`), or, where the
target's version is SPIR-V 1.6 or later, as `vulkan1.3` and no `env` are, over an image of
`Dim` `Buffer` (SPIR-V 1.6, `OpTypeSampledImage`), the refusal naming the version. A texel
buffer is read with `OpImageFetch` of the image itself.

See [attributes.md](attributes.md) for `#[handle]` and `#[gpu.sampler(set, binding)]`,
and the shader library for the handles a SPIR-V target declares.

## ABI types

An **ABI type** is a C type whose size and alignment come from the **selected
target** and whose contents the program never reaches. It is a bodyless `def`
carrying `#[abi_type(name)]`, and `va_list` is the only name:

```mach
#[abi_type("va_list")]
pub def VaList;
```

It exists for the one C type that has no correct spelling in mach source.
`va_list` is a plain pointer on System V x86-64, Apple arm64, Microsoft x64 and
RISC-V lp64d, and a 32-byte 8-aligned composite under AAPCS64, so `ptr` binds
correctly on four platforms and silently corrupts on the fifth, where the psABI
passes the composite indirectly with the caller owning the copy.

Unlike a handle, an ABI type is an **aggregate** of the declared extent rather than
a pointer-shaped name for a resource. That is the whole mechanism: an aggregate over
16 bytes rides AAPCS64's by-reference path, which makes the caller copy and pass an
address, and an eight-byte one reduces on every other platform to the single register
a pointer would have taken.

What a program may do with one is bounded to the opposite end from a handle's:

- it may be a **parameter**, and it may be **passed on** to another function
- it cannot be read: no fields, no indexing, no cast in either direction
- it cannot be constructed, and no function may return one
- it cannot be a local binding, a global, or a record or union field
- it cannot sit behind a pointer or inside an array

Each use the list forbids is refused with `abi_type.opaque`, and a name other
than `va_list` with `abi_type.unknown`.

Reading one needs `va_arg`, and no mach function walks its own argument tail:
variadics are a C FFI form and a comptime pack, never a runtime callee shape. `$size_of` and `$align_of`
answer with the target's declared numbers, which are published psABI facts rather
than anything about a value.

A target that declares no layout for the named type **refuses** the declaration,
naming the exclusion. There is no inert outcome, because every default available
would be a pointer and a pointer is wrong under AAPCS64.

See [ext-fun.md](ext-fun.md) for the binding recipe and
[attributes.md](attributes.md) for `#[abi_type]`.

## Pointer

`*T` is a pointer to a value of type `T`.

```mach fragment
var x: i64;
var p: *i64 = ?x;       # address-of yields a pointer
val v: i64  = @p;       # dereference reads through it
```

A pointer carries no qualifiers: there is no `const` or `volatile` pointer.
Immutability is a property of the binding (`val`), and volatility is a property
of a declared record, union or tag (`#[volatile]`, see
[attributes.md](attributes.md#volatile--every-access-to-the-type-is-a-volatile-access)),
so an access through `*T` is volatile exactly when `T`'s storage is.

Indexing or stepping a pointer (`p[i]`, `?p[i]`) computes an address by adding
`i` times the pointee's size. An address computed past either end of the address
space is not defined: nothing promises that it wraps, so a target may form the
address in a way that traps where the plain sum would wrap, as WebAssembly's
memory offsets do. Arithmetic on an address cast to an integer (`p::u64 + n`)
follows the integer's own wrapping rules.

`ptr` is an address with no pointee type. Nothing is read or written through it:
a dereference, an index or a member access on a `ptr` is refused with
`ptr.untyped_access`. Cast it to a typed pointer (`p::*u64`) first.

### Pointers on SPIR-V

A SPIR-V target has two kinds of pointer, and mach spells both `*T`. The compiler
works out which one a pointer is from where it comes from, the same way it works out
the storage class of every pointer on that target.

- A **logical** pointer names memory the module declares: a local, a shader
  interface variable, or an element or member of one. `?place` makes one, and so
  does an access through one. It has no address. It can be handed to a function,
  but it cannot be stored in memory, returned, compared, ordered, cast to an
  integer or stepped across whole objects. Indexing one at a constant `0` steps nothing,
  so `p[0]` is `@p` and `p[0][i]` indexes the array `p` points to.
- A **physical** pointer is an address in a buffer the host passes by its device
  address (`vkGetBufferDeviceAddress`). A pointer read from memory is one, since
  memory holds no logical pointer. So is one made from an integer (`addr::*Node`),
  one a function returns, one passed for a physical pointer parameter, `nil`, and
  one reached through a physical pointer.

The walk below compares a physical pointer with `nil`, which reads its address as a
`u64`, so it builds only on a target that selects `Int64` as well as
`PhysicalStorageBufferAddresses`, as `env = "vulkan1.3"` with `ext = ["Int64"]`
does. The paragraph after it says which uses need which.

```mach fragment
rec Node { next: *Node; value: u32; }
rec Head { first: *Node; total: u32; }
#[gpu.storage(0, 0)] var head: Head;

#[gpu.stage("compute")]
#[gpu.workgroup(1, 1, 1)]
fun walk() {
    var p:   *Node = head.first;
    var sum: u32   = 0;
    for (p != nil) {
        sum = sum + p.value;
        p   = p.next;
    }
    head.total = sum;
}
```

A physical pointer is a full `*T`. It is dereferenced, indexed, stepped (`?p[i]`),
compared, ordered as an unsigned 64-bit address and cast to and from `u64`, and it
can be held in memory, passed and returned. Comparing, ordering, casting and adding
a byte offset read the address as the `u64` it is, so they need `Int64` as any `u64`
does. The rest need nothing past `PhysicalStorageBufferAddresses`. Its pointee is
laid out by the std430 rules a `#[gpu.storage]` block follows (see [attributes.md](attributes.md)), relaxed
for vectors where the environment states relaxed block layout, and refused with
`spirv.interface` at the first access that reaches it where mach's layout disagrees with them. The stride
it is indexed and stepped by is the pointee's size rounded up to its alignment, held to the same rules
as an array's in a storage block is, and refused at the first index or step where they disagree, but for a constant `0`, which steps nothing. A
`*Rec` of `rec Rec { a: f32x4; b: f32; }` is 20 bytes at a stride of 20 where std430 strides it by 32, so
`p[i]` is refused and `p.b` is not: pad the record to 32 bytes, or raise it with `#[align(16)]`. A record that reaches itself through
pointers, like `Node` above, is a recursive type, and so is a set of records that
reach each other. A tag behind one is held as it is in a storage buffer, its
discriminant first and its payloads in the bytes they share (see [tag.md](tag.md#tags-in-shaders)). An 8- or 16-bit scalar or an `f16`
behind one needs the storage feature of its width, as in a storage buffer, and the width's own
feature (`Int8`, `Int16` or `Float16`) as well, since the module makes the pointer to it with
`OpBitcast`, and the storage features make a pointer to such a type only as the result of a
variable or an access chain (SPIR-V 2.16.1, "Data rules").

Every load and store through a physical pointer carries the pointee's alignment, so
an address made from an integer must be aligned for the type it points at. An atomic
through one takes no memory operands and carries no alignment, so its address is held
to the same rule, and the semantics passed to it name its memory `UniformMemory`, as
on a storage buffer. A 64-bit or float atomic needs the capability of its
operation (see [gpu.md](gpu.md)). The module holds a physical pointer as its
address, two 32-bit words with the low one first, in memory, in a variable, as a
parameter and as a result, and makes a `PhysicalStorageBuffer` pointer of it with
`OpBitcast` at each access, since a `PhysicalStorageBuffer` pointer has no null
constant for `nil`. So no variable or parameter holds a SPIR-V pointer to decorate,
and mach makes no promise that two pointers do not overlap. An access through one is
private under the Vulkan memory model, and no `"coherent"` qualifier of a binding
reaches the memory it points at. A record declared `#[gpu.coherent]` makes every access
of its storage coherent, through a physical pointer as through a binding, under either
memory model (see [gpu.md](gpu.md)). The access decides by its path: one through a
`*Table` to a coherent `Table` is coherent, a member record inside it included
(`p.inner.flag`), but a pointer taken to that member, a `*Inner` to an `Inner` not
declared coherent, no longer goes through `Table`, so an access through it is private unless
`Inner` is declared coherent as well.

A pointer `var` is logical or physical as its initializer is. One declared with no
initializer starts at `nil`, as every `var` starts at zero, and `nil` is physical,
since a logical pointer has no null to start at. Where the first statement of its
block that names the `var` assigns the whole of it, from a value that does not read
it, nothing can read that `nil`, so the `var` takes its kind from the assignment as
it would from an initializer. Anywhere else the `nil` can be read, so the `var` is
physical, and a logical pointer written to it is refused, saying that it holds `nil`:
initialize it with the pointer where it is declared.

```mach fragment
rec Total { n: u32; }
#[gpu.storage(0, 0)]
var total: Total;

#[gpu.stage("compute")]
#[gpu.workgroup(1, 1, 1)]
fun count() {
    var sum: u32 = 0;
    var p:   *u32;
    p  = ?sum;  # logical: nothing reads `p` before this
    @p = @p + 1;
    var q: *u32;
    if (sum > 1) {
        q = ?sum;  # refused: `q` is still `nil` where `sum > 1` is false
    }
    total.n = sum;
}
```

A register that one path makes logical and another physical is refused, as is
every operation a logical pointer has no form for, each naming why. Physical
pointers need the `PhysicalStorageBufferAddresses` device feature (see
[manifest.md](manifest.md#finished-module-targets)). A module that holds no physical
pointer keeps the Logical addressing model and is unchanged by them.

## Array

`[N]T` is an array of exactly `N` values of type `T`. Nested: `[N][M]T`.

```mach
val a: [4]i64    = [4]i64{1, 2, 3, 4};
val g: [2][2]i64 = [2][2]i64{[2]i64{1, 2}, [2]i64{3, 4}};
```

The length may read a constant. One read by the length of an array in a function's
signature cannot name that function, since the constant's type then waits for the
length, and the length is refused with `array.length_not_const`.

An array of `u8` is also initialized by a string literal, which holds its bytes
and nothing else, so a terminator is stored only when written:

```mach fragment
val A: [3]u8    = "abc";                       # 61 62 63
val B: [4]u8    = "abc\0";                     # 61 62 63 00
val C: [4]u8    = "abc";                       # error: the string literal holds 3 bytes and the array 4
val P: [2][3]u8 = [2][3]u8{"abc", "def"};
```

The literal's byte count must be the array's length, and the element must be
`u8` or an alias of it. The same literal bound to `*u8` stores a terminator
after its bytes, so `"abc"` is 4 bytes there and 3 in `[3]u8`. See
[literals.md](literals.md#string).

An array aligns to its element. A module `val` or `var` of array type also takes
the floor its target's `abi` states for a global array variable: `sysv64` and
`basic` align one of at least 16 bytes to 16, `aapcs64win` aligns
one of at least 2, 8 and 64 bytes to 4, 8 and 16, and the other conventions
state none. The floor never lowers an alignment, `#[align]` raises it further,
and it leaves local arrays, the anonymous data of literals and a global `#[at]`
places as they are.

### Inferred length `[_]T`

`[_]T` leaves the length for an array literal to give. It is legal only
where an array literal of known element count fixes it: the literal's own
type spelling, and the annotation of a `val` or `var` initialized by one. The
length is the literal's element count, the same count `array.literal_length`
checks. A string literal initializing a `val` or `var` gives its byte count
the same way, after escapes and with no terminator unless one is written.

```mach fragment
val NAMES: [_]str = [_]str{"a", "b", "c"};   # [3]str
val K:     [_]u8  = [2]u8{1, 2};              # [2]u8
val S:     ^[_]u8 = [2]u8{1, 2};              # ^[2]u8
val GRID:  [_][2]u8 = [_][2]u8{[2]u8{1, 2}, [2]u8{3, 4}}; # [2][2]u8
val D:     [_]u8  = "abc";                    # [3]u8
val Z:     [_]u8  = "abc\0";                  # [4]u8
```

Every other `[_]` is refused with `array.inferred_length`: a parameter, a field,
a result, a `var` with no initializer, an initializer that is not an array or
string literal, and a `[_]` nested in another type, whether as the element of an array
(`[_][_]T`, `[3][_]T`) or behind a pointer (`*[_]T`). A `val` or `var`
annotation may wrap the `[_]` in a secret (`^[_]T`), since an array length is public.
Only the outermost length is inferred, since one literal counts only its own
elements. An `#[embed]` declaration takes its length from the file instead (see
[attributes.md](attributes.md#embedstr--compile-time-file-embedding)). The
inferred type is an ordinary `[N]T`, so a generic body, a comptime `val` and a
secret element type (`[_]^T`) behave as the written length would.

**Constant indices are bounds-checked at compile time.** `N` is part of the
type, so an index the compiler can fold must land in `[0, N)`:

```mach error index 4 is out of bounds for `[4]i32` of length 4
fun read() i32 {
    var xs: [4]i32;
    val a:  i32 = xs[3]; # ok
    val b:  i32 = xs[4]; # error: index 4 is out of bounds for `[4]i32` of length 4
    val c:  i32 = xs[-1]; # error: index -1 is out of bounds for `[4]i32` of length 4
    ret a + b + c;
}
```

The rule is keyed on the length the type carries, not on how the array was
spelled, so a `def` alias, an array field of a generic instance, an array nested
in a record or in another array, and a `^`-qualified array are all checked the
same way. It is exactly the length `$length_of` reports
([comptime-intrinsics.md](comptime-intrinsics.md)), and a vector's lane count
takes the identical rule.

An index out of bounds is refused with `index.out_of_bounds`, and a range with
`range.out_of_bounds`. That refusal covers a **constant** index alone.

**A run-time index is checked where the run-time checks are on.** With checks on,
an index into a `[N]T` the compiler cannot fold traps unless it is below `N`, and
a range `x[start, count]` with a run-time `start` traps unless `start + count` is
at most `N`. The check is the same run-time check a guarded tag payload read gets
([tag.md](tag.md)), and the profile's `checks` key decides both
([manifest.md](manifest.md#profilename)). A profile that states no `checks` checks
exactly when it does not optimise and its target can trap, so `optimize = false`
checks and `optimize = true` does not, and `debug` plays no part. `checks = true` checks in an optimised
build too, where the optimiser removes only a check it proves cannot trip, and
`checks = false` checks nothing in an unoptimised one. With checks off the code
is the same as with no check at all.

- It holds of an array place however it is reached: a local, a record member, an
  element of another array, or the array a pointer points to, as `(@p)[i]` with
  `p: *[N]T`.
- An index may be any integer type, signed or unsigned. A signed one narrower
  than the index width is sign-extended to it first, so the one unsigned compare
  against `N` traps on a negative index and a too large one alike.
- A pointer carries no length, so `p[i]` and `p[start, count]` on a `*T` are not
  checked. That includes `p[i]` on a `*[N]T`, which steps `p` by whole arrays.
- Taking an element's address is indexing, so `?a[i]` traps when `i` is `N`: the
  one-past-the-end address is not below `N`. A constant `?a[N]` is refused as
  `index.out_of_bounds` by the same rule. To form an end pointer, take the first
  element's address and index the pointer, which is not checked:
  `val first: *T = ?a[0]; val end: *T = ?first[N];`.
- A vector's lane index and a vector range's start are constants, so the compile-time
  rule above covers them, and nothing is checked at run time.
- A secret index is refused (`secret.index`), so inside a `#[constant_time]`
  function the check branches on a public value.

The trap is the target's trap instruction, and nothing is printed: `ud2` on
x86-64 and `udf #0` on aarch64, so the process dies of `SIGILL` on Linux and macOS
and with `STATUS_ILLEGAL_INSTRUCTION` on Windows; `unimp` on RISC-V, `SIGILL`; and
`unreachable` on WebAssembly, a trap of the runtime. SPIR-V has no instruction
that ends execution in every shader stage: the SPIR-V specification says of
`OpUnreachable` "Behavior is undefined if this instruction is executed", and
`OpTerminateInvocation` ends only a fragment shader's invocation. A check that
ended in `OpUnreachable` would cost the compare and promise nothing. A SPIR-V build therefore emits no run-time check, and a profile or command line
stating `checks = true` for it is refused where it is stated
(`target.unsupported_op`). Whether a target can trap is mirl's declaration of the
target (`mirl.target.capability.Unreachable`), not a rule mach keeps by name. The
trap instruction carries the indexing
expression's source location, so with debug info on a debugger or a core dump
maps the faulting address to the indexing line.

**A range** `x[start, count]` is `count` consecutive elements from `start`, as a
`[count]T` value, over an array or through a pointer. `count` is a comptime
constant of at least 1 (a count of 0 is refused with `range.count_invalid`), and
`start` is any index. A constant `start` is checked the
way a constant index is, against the whole range: `start + count` may reach `N`
and may not pass it.

```mach error range [3, 2] is out of bounds for `[4]i32` of length 4
fun window() i32 {
    var xs: [4]i32;
    val a:  [2]i32 = xs[2, 2]; # ok: elements 2 and 3
    val b:  [2]i32 = xs[3, 2]; # error: range [3, 2] is out of bounds for `[4]i32` of length 4
    ret a[0] + b[0];
}
```

A range is also an assignment target, storing `count` elements from `start`: the
stored value's type is exactly `[count]T`. A range read is a value, not a view:
`?xs[0, 2]` is an error (`address.temporary`), and writing into a range
(`xs[0, 2][1] = 3`) is too (`assign.not_place`). With
`::` to a vector of the same shape it is the vector load and store in
[SIMD vectors](#simd-vectors).

### Run-time array `[]T`

`[]T` is a GPU storage buffer's trailing array, whose length the program learns only
from the buffer bound at run time. SPIR-V calls it `OpTypeRuntimeArray`, GLSL and HLSL
write it as an unsized last member, and C99 calls it a flexible array member. It is
spelled in one place: **the last field of a record bound as `gpu.storage`**.

```mach
rec Particles { count: u32; items: []f32x4; }

#[gpu.storage(0, 0)]
var particles: Particles;

#[intrinsic("spirv", "core", "OpArrayLength")]
fun length(p: *Particles, member: u32) u32;

#[gpu.stage("compute")]
#[gpu.workgroup(64, 1, 1)]
fun main() {
    particles.count    = length(?particles, 1);  # the elements the bound buffer holds
    particles.items[0] = f32x4{0.0, 0.0, 0.0, 1.0};
}
```

Neither the array nor a record ending in one has a size, so neither is ever a value.
An element is indexed in place, through the binding or through a pointer to the record
(`p.items[i]`). Everything that would copy, size or lay one out is refused:

- `[]T` anywhere but a record's last field is `array.runtime.place`: a field before
  the last, a local, a parameter, an alias, an array element or behind a pointer
  (`*[]T`).
- A record ending in one is `array.runtime.value` as a local, a parameter, a result, a
  literal, a whole assignment, a field of another record, an array element, a tag
  payload, a type argument, the operand of `$size_of`, or the pointee of an indexed
  pointer (`p[1]` steps by a size it does not have).
- A module binding of such a record that is not `#[gpu.storage(set, binding)]` is
  `array.runtime.binding`, since a storage buffer is the one place it has memory.
- On a target with no storage buffers, every target but SPIR-V, indexing one or
  binding one is `array.runtime.target`.

A pointer to the record is a pointer like any other. Its bounds are the buffer's, so
an index into `[]T` is never checked, at compile time or at run time.

mach has no slice type. On the CPU, and on the GPU outside a storage buffer, a sequence
whose length the program sets is a pointer and a length (`items: *T, count: usize`), and
an array whose length the program knows is `[N]T`. `[0]T` is that array with no
elements: it has a size of 0, is a value like any other array, and is not a run-time
array, so `OpArrayLength` refuses a record ending in one (`op.signature`).

## Function type

`fun(T1, T2) R` is a first-class function-pointer type.

```mach
use std.print;
use std.runtime;

fun add(a: i64, b: i64) i64 {
    ret a + b;
}

def BinOp: fun(i64, i64) i64;
val op: BinOp = add;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val r: i64 = op(2, 3);
    print.printlnf("{}", r);
    ret 0;
}
```

### Function pointers on WebAssembly

A wasm module has no code addresses, so a function's address is its slot in the
module's indirect call table, and a call through a `fun(...)` value is a call
through that slot. Slots start at 1, one for each function whose address the program
takes. Two function values are equal when they name the same slot, and they order
as the unsigned slot numbers, which carry no meaning beyond that. An address of a function at an offset
has no slot and is refused.

## Record and union types

`rec` and `uni` declarations produce named types. See [rec.md](rec.md) and
[uni.md](uni.md).

## Tag types and the std failure tags

A `tag` declaration introduces a named tagged value type that holds exactly one
active case, selected by an explicitly typed discriminator. A case may be
payloadless or carry one explicitly typed payload:

```mach
tag Reply: u8 {
    empty;
    value: i64;
}
```

The failure types every std API answers with are three ordinary std tags with
fixed generic arities, declared in `std.types.result`, `std.types.option` and `std.types.error` and imported like any
other declaration (`use std.types.result.res;`):

- `res[T, E]` is an outcome with error case `err: E` first and success case `ok: T` second
- `opt[T]` is presence with payloadless `none` first and `some: T` second
- `err[E]` is an outcome with error case `err: E` first and payloadless success `ok` second

`err[E]` is not an alias of `opt[E]`. There are no defaulted generic
arguments, no general type inference and no dummy success types. The compiler
has no knowledge of the three names, so a module that imports none of them
cannot spell them, and a module may declare its own.

The case names `ok`, `err`, `some`, and `none` are members of their tags, not
keywords.

Numeric vector spellings such as `f32x4` denote SIMD vector types and require
full-lane initialization, whereas a tag value names one case and its payload
(`Reply.empty{}` or `res[i64, ParseError].ok{42}`). Construction, the `sel`
case test and the lexical payload guards are in [tag.md](tag.md).

## Type aliases

`def NAME: TYPE;` introduces an alias. See [def.md](def.md).

## See also

- [secrecy.md](secrecy.md): the `^` secret qualifier over any of these types
- [operators.md](operators.md): what operations work on each type
- [comptime-intrinsics.md](comptime-intrinsics.md): `$size_of`, `$align_of`
