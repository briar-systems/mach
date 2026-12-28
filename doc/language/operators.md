# Operators

## Arithmetic

`+` `-` `*` `/` `%` — work on integer and floating-point scalars. On the seeded
vector types they apply lane-wise, with the honest per-lane table in
[SIMD vectors](#simd-vectors) below (`+ - * /`, no vector `%`).

```mach
val s: i64 = 10 + 20;
val q: f32 = 1.5 * 2.0;
```

`%` is the remainder. On integers it is the native truncated remainder, taking
the sign of the dividend (`-7 % 3 == -1`). On floats it is the truncated (C
`fmod`) remainder `a - trunc(a / b) * b`, likewise taking the sign of the
dividend (`5.5 % 3.0 == 2.5`, `-5.5 % 3.0 == -2.5`). For finite operands and a
nonzero divisor, this applies across the finite operand range, including
quotients beyond the `i64` range. A zero divisor or an infinite dividend gives
NaN on every target, as IEEE 754 and C `fmod` do. So does a NaN operand. A
finite dividend over an infinite divisor gives the dividend unchanged, its sign
and a zero dividend's sign included, as C `fmod` does. Where the result is NaN,
only the NaN is defined, not its sign or payload. In a constant expression a
zero divisor is refused as division by zero, and the other cases fold to the
same results as at run time, except a NaN on a target that leaves it unspecified
([A NaN in a constant on a target that leaves it unspecified](#a-nan-in-a-constant-on-a-target-that-leaves-it-unspecified)).
On `spirv` a float `%` is computed to this definition by code the compiler
provides, not by `OpFRem`, which is an `intrinsic`'s
([gpu.md](gpu.md#which-instructions-an-intrinsic-may-name)).

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val r: f64 = 5.5 % 3.0;   # 2.5
    val s: f64 = -5.5 % 3.0;  # -2.5
    val t: i64 = -7 % 3;      # -1
    print.printlnf("{} {} {}", r, s, t);
    ret 0;
}
```

**Widening multiply.** A multiply whose operands are both conversions from
one narrower integer type to a type exactly twice as wide is the full
product of the narrow operands, and compiles to the target's widening
instruction rather than a multiply at the wide width. This is how a 64 x 64
product is written at 128 bits, and the two halves a program selects from
it are single instructions on every 64-bit target:

```mach fragment
val full: u128 = (a::u128) * (b::u128);       # a, b: u64; one widening multiply
val hi:   u64  = (full >> 64)::u64;            # the high-half multiply
val lo:   u64  = full::u64;                    # the plain multiply
```

Both operands must be the same conversion (both zero-extensions or both
sign-extensions); a mixed-sign product is an ordinary multiply at the wide
width. See [types.md](types.md#128-bit-integers).

**`*` on a secret operand.** `^T * T` and `^T * ^T` are the same wrapping,
same-width product with a `^T` result: the operator means the same thing on a
secret, and nothing declassifies. What the operand's secrecy changes is
whether the target may execute it. A secret `/` or `%` is always refused, and a
secret `*` compiles in any function. Inside a `#[constant_time]` function it
compiles only where mirl's selection emits rows that masc classifies as
data-independent-timing under the function's mode for the exact multiply (the
low half, a high half or the widening product, at that operand width): on
x86-64 every scalar cell unconditionally, on aarch64 under PSTATE.DIT, which
the function holds as its mode says, and on riscv64 with `m` and `zkt`
selected. Any other is a compile error, never a slower substitute. The
widening form above carries through: `(a::^u128) * (b::^u128)` over 64-bit
secrets is the 64-bit widening cell, and its halves are `^u64`. The
per-instruction-set table and the conditions are in
[secrecy.md](secrecy.md#constant-time-multiply-by-instruction-set), and
`$mach.build.ct_mul(op, width)` answers the question at comptime
([comptime-mach.md](comptime-mach.md)).

### Half-precision arithmetic

`+ - * /` on `f16` give the correctly rounded binary16 result, to nearest with
ties to even, on every target. `%` is the truncated remainder of the other float
widths, computed on the operands' exact widening to the format the operation
runs in; the remainder of two `f16` values is itself an `f16`, so narrowing it
back does not round. Unary `-`
flips the sign bit, and a comparison relates the exact values, against an `f16`
or any other float width ([Comparison](#comparison)). No operator is added or
removed for the width, and a secret `f16` operand is refused in each of them as
it is at every float width ([secrecy.md](secrecy.md)).

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val third: f16 = 1.0f16 / 3.0;                   # 0.333251953125, the nearest binary16
    val r:     f16 = 5.5f16 % 3.0;                   # 2.5, exact
    val lt:    u1  = third < 0.3333333333333333f64;  # 1: compared exactly, not rounded
    if (third:~u16 != 0x3555 || r != 2.5 || lt != 1) { ret 1; }
    ret 0;
}
```

The target's own half-precision instructions compute where it has them. Where it
does not, the operands are widened exactly, the operation runs once in binary32
or binary64 and the result is narrowed once. binary32 carries 24 significand
bits, more than twice binary16's 11 plus two, so that single rounding is already
the correctly rounded binary16 result for `+ - * /`; binary64 carries more. A
widening or narrowing the target has no instruction for is inline integer code,
never a call:

| target | `+ - * /` | comparisons |
|---|---|---|
| x86-64 | binary64, the conversions inline | binary64, the widening inline |
| x86-64 with `f16c` (`x86-64-v3` and up) | binary32 through `vcvtph2ps` and `vcvtps2ph` | binary32 through `vcvtph2ps` |
| aarch64 | binary64, the operands widened inline and the result narrowed by `fcvt` | binary32 through `fcvt` |
| aarch64 with `fp16` | native on the `h` registers (`fadd`, `fsub`, `fmul`, `fdiv`) | native (`fcmp`) |
| riscv64, riscv32 | binary64, the conversions inline | binary64, the widening inline |
| riscv with `zfhmin` | binary32 through `fcvt.s.h` and `fcvt.h.s` | binary32 through `fcvt.s.h` |
| riscv with `zfh` | native (`fadd.h`, `fsub.h`, `fmul.h`, `fdiv.h`) | native (`feq.h`, `flt.h`, `fle.h`) |
| riscv without `f` or `d` | binary16 helpers, integer code ([types.md](types.md#floats-on-a-target-with-no-float-unit)) | binary16 helper |
| spirv with `Float16` | native, the core float instructions on `OpTypeFloat 16` | native |
| spirv without `Float16` | binary32, the conversions inline | binary32, the widening inline |

aarch64 without `fp16` computes in binary64 even though `fcvt` converts to
binary32, because that conversion quiets a signaling operand and the half unit
would give a signaling NaN priority. Where the NaN the operation makes is the
target's (see [A NaN between float widths](#a-nan-between-float-widths)), every
path above makes the one the target's native half instruction would.
x86-64 takes the rows above with or without AVX-512 FP16, which mach does not
emit.

That was proven, not assumed: an exhaustive proof checked every pair of `f16` operands for each operator, and every input of
the `f16` conversions, against a reference computed in integers. On x86-64 with
and without `x86-64-v3`, aarch64 with and without `fp16`, and riscv64 with and
without `zfh` (under qemu-user), every result is bit-identical to it, NaNs by the
target's rule, and so is the same operation widened to binary32 by hand and
narrowed once. binary32 is enough for all four operators, and none needs binary64
for its rounding.

### bfloat16 arithmetic

`+ - * / %`, unary `-` and the comparisons on `bf16` follow the rules of `f16`
above, with the result correctly rounded to bfloat16, to nearest with ties to
even, on every CPU target. The operands widen exactly to binary32, the operation runs
there once and the result is narrowed once. binary32's 24 significand bits are
more than twice bfloat16's 8 plus two, and its exponent range is the same, so that
one rounding is the correct one, subnormal results included. On spirv the binary32
operation is only as precise as Vulkan holds a device to, which lets it miss a
quotient's last bit and flush a subnormal to zero. `%` is exact, as it is at every
float type. Unary `-` flips the sign bit and converts nothing.

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val third: bf16 = 1.0bf16 / 3.0;                 # 0.333984375, the nearest bf16
    val r:     bf16 = 5.5bf16 % 3.0;                 # 2.5, exact
    val gt:    u1   = third > 0.3333333333333333f64; # 1: compared exactly
    if (third:~u16 != 0x3EAB || r != 2.5 || gt != 1) { ret 1; }
    ret 0;
}
```

An instruction that computes in bfloat16 and flushes subnormals or accumulates
without rounding, such as a dot product, is not what an operator means, so no
operator emits one.

## Bitwise

`&` `|` `^` `~` `<<` `>>` — work on integer scalars. On integer-lane vectors
all six apply lane-wise, and a vector shift's count is a vector of the same
shape or a scalar integer (see [SIMD vectors](#simd-vectors)).

```mach fragment
val x: i64    = (a & b) | (c ^ d);
val y: i64    = x << 2;
```

A shift's result has the left operand's type, and its count is any integer
type. `<<` shifts zeros in from the right; `>>` on an unsigned operand shifts
zeros in from the left and on a signed operand copies the sign bit in. A count
at or above the left operand's width **saturates**: `<<` and an unsigned `>>`
answer `0`, a signed `>>` answers the sign fill (`0` or `-1`). A negative run-time count
saturates the same way, whatever its type's width. A count that is
a compile-time constant at or above the width, or negative, is a compile
error, since a program never means the saturated value by it:

```mach fragment
val a: u32 = x << 31;        # ok
val b: u32 = x << 32;        # error: shift count 32 is at least the width of `u32` (32 bits)
val c: u32 = x >> n;         # n: u8 at run time; 0 when n >= 32
val d: i32 = y >> n;         # -1 or 0 when n >= 32, the sign of y
```

The saturation is branch-free, so a secret count admitted by the constant-time
gates (see [secrecy.md](secrecy.md)) stays admitted. A count the compiler
proves below the width needs no saturation and compiles to the bare shift:
one masked below it, such as `x << (n & 31)` on a `u32`, a loop counter its
guard bounds, as `plane` in `for (plane < 8) { x >> plane }`, and a count a
dominating compare bounds, as in `if (n < 32) { x << n }`, or sums, differences
and products of such values, such as `(i & 3) * 16 + (i >> 2) * 4` under
`i < 16`. A count a loop does not change has its range test computed once,
before the loop.

## Comparison

`==` `!=` `<` `>` `<=` `>=` produce `u1` (`1` or `0`). `bool` is a stdlib
alias, not a compiler type. Comparisons relate **mathematical
values**, so the result is identical in either operand order:

- **integer vs integer** — any signedness and width mix is legal and compares
  the true values (e.g. a negative `i64` is never equal to, and always less
  than, any `u64`). Width aliases (`usize`, `isize`) follow their backing type.
- **float vs float** — any mix is legal; both operands widen exactly to the
  narrowest type that holds the values of both. That is the wider operand's type,
  except for `f16` against `bf16`, which meet in `f32`.
- **integer vs float** — a compile error; cast one operand explicitly with
  `::`. An implicit widening would hide `f64` rounding above `2^53`.

- **pointer vs pointer** — every one of the six operators accepts two
  pointer-like operands (a pointer, a `ptr`, a function, or `nil`), whatever
  their pointee types and whatever their pointees' secrecy. Addresses order as
  unsigned values of pointer width, and the result is a public `u1` even when
  both pointees are secret: ordering reveals no more than the `==` beside it,
  and no address comes back out of it. See
  [secrecy.md](secrecy.md#comparing-and-ordering-addresses).
- **pointer vs integer** — a compile error. Ordering relates two addresses; it
  is not a route from an address to an integer.

On the seeded vector types, a comparison produces a
same-shape unsigned **mask** vector (lane-wise) — see [SIMD vectors](#simd-vectors).

On `spirv` a comparison of numbers is one instruction: `==` and `!=` on integers
are `OpIEqual` and `OpINotEqual`, `<` and `<=` are `OpULessThan`, `OpSLessThan` and
their `Equal` forms, and `>` and `>=` are the same instructions with the operands
exchanged. On floats `==`, `<` and `<=` are the ordered `OpFOrdEqual`,
`OpFOrdLessThan` and `OpFOrdLessThanEqual`, `>` and `>=` exchange their operands
the same way, and `!=` is the unordered `OpFUnordNotEqual`. The comparisons no
operator writes, the greater-than instructions and the other ordered and unordered
float relations, are an `intrinsic`'s
([gpu.md](gpu.md#which-instructions-an-intrinsic-may-name)).

`==` / `!=` on an **aggregate value** (a `rec`, `uni`, or whole `tag`) is a compile error.
Comparing representations would silently relate padding bytes and unwritten union
variants, so no whole-value structural equality is provided. Write an explicit field-wise
comparison for records. Comparing pointers to aggregates is unaffected, and the rejection
applies to a generic instantiated at an aggregate type as well as to a concrete one.

For tagged values, `==` and `!=` are rejected entirely: there is no whole-tag
equality, no payload equality and no ordering. Test which case is active with the
`sel place.case` expression instead. See [tag.md](tag.md).

## Logical

`&&` `||` `!` — short-circuiting. Operands are `u1`; the result is `u1` (`1` or
`0`).

```mach fragment
val ok: u1 = (x > 0) && (y < 100);
```

## Unary

- `-` numeric negation, lane by lane on a vector
- `~` bitwise NOT (integer), lane by lane on a vector of integers
- `!` logical NOT (`u1`)

On a float, `-` is the IEEE-754 sign-bit flip and is exact for every operand, so
`-0.0` is negative zero — a constant distinct from `0.0`, whether it is folded at
comptime or negated at run time. The two compare **equal** (`-0.0 == 0.0` is
true), so code that must tell them apart compares bit patterns: `(-0.0):~u64` is
`0x8000000000000000`. Note that `0.0 - x` is subtraction, not negation: it yields
positive zero for either zero.

## Pointer

- `?place` — address-of; produces a pointer to the operand. The operand must be a place: a binding, a field, an element, or a dereference (a field or element reached through a pointer counts). Taking the address of a call result, a literal, a cast, an operator result, or any other temporary is an error naming the operand kind.
- `@ptr` — dereference; reads through the pointer.

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var x: i64  = 9;
    var p: *i64 = ?x;
    @p = 11;          # write through
    val v: i64 = @p;  # read through
    print.printlnf("{}", v);
    ret 0;
}
```

```mach error cannot take the address of a call result. `?` needs a place, such as a binding, a field, an element or a dereference
fun g() i64 {
    ret 1;
}

fun addresses(x: i64) {
    val b: *i64 = ?g(); # error: cannot take the address of a call result
    val c: *i64 = ?42; # error: cannot take the address of a literal
    val d: *u64 = ?(x::u64); # error: cannot take the address of a cast result
    val e: *i64 = ?(x + 1); # error: cannot take the address of an operator result
}
```

Each of those reads, in full, `` cannot take the address of a call result. `?`
needs a place, such as a binding, a field, an element or a dereference ``. Bind
the temporary to a `var` and take that binding's address.

### Where locals lie

A program cannot know where a call's locals are placed. A pointer to a local
comes only from taking its address with `?`, and a pointer value that existed
before a call began does not point into that call's locals. So a program may
not reach a local by arithmetic on another address: a pointer made from an
integer, from another local's address or from a parameter, that happens to land
on a local whose address was never taken or on a local of a call that began
after the pointer was made, has no defined result. The compiler may keep such a
local in a register, or copy to and from it as though nothing else could
overlap it.

## Index

- `x[i]`: one element of an array, an element through a pointer, or one lane of
  a vector. A lane index is a comptime constant, and a constant index into an
  array or a vector is bounds-checked at compile time ([types.md](types.md#array)).
- `x[start, count]`: a **range** of `count` consecutive elements or lanes from
  `start`.

### Range

`count` is a comptime constant of at least 1, a length and never an end index:
there are no absolute ranges, no negative counts and no runtime counts, and each
of those is an error at the count. `start` is any index expression, as for `x[i]`.

| object | `x[start, count]` is |
|---|---|
| `TxN` | a `Txcount` vector of those lanes (`v[4, 4]` on an `i16x8` is an `i16x4`), with a constant `start` and a `count` of at least 2 |
| `[N]T` | a `[count]T` value |
| `*T` | a `[count]T` value, read through the pointer |

A constant `start` over an array or a vector keeps the whole range inside it:
`start + count` may equal `N` and may not pass it, reported as
`range [3, 2] is out of bounds for `[4]i32` of length 4`. A pointer carries no
length, so a range through one is not checked.

A range is an assignment target: `x[start, count] = value` stores `count` elements
or lanes starting at `start`, and `value` has exactly the range's type. A range
read is a value, not a view onto the memory, so its address cannot be taken
(`cannot take the address of a range`) and it cannot be written into.

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var xs: [6]f32 = [6]f32{1.0, 2.0, 3.0, 4.0, 5.0, 6.0};
    val p:  *f32   = ?xs[0];
    val a:  f32x4  = p[1, 4]::f32x4;  # the four floats at p[1]
    p[2, 4] = (a * a)::[4]f32;        # stored at p[2]
    val tail: [2]f32 = xs[4, 2];
    print.printlnf("{} {} {}", xs[2], tail[0], tail[1]);
    ret 0;
}
```

The comma form cannot be confused with generic arguments: a comma list after a
name reads both ways (`f[T, U]` is also a list of type arguments), and name
resolution picks by what the name is, exactly as it does for `f[x]`
([grammar.md](grammar.md#postfix)).

## Cast

Two postfix cast operators, both written `expr OP Type`:

- `expr::Type` — **value conversion**. Resizes integers (sign- or zero-extend,
  truncate), converts between integer and float (a numeric `CVT`), and is the
  identity on a same-type operand. Value-preserving where representable. Two
  vectors with the same lane count convert lane by lane with the scalar rule. An
  array and a vector (`[N]T` and `TxN`, either way) convert element by element and
  need the same element type and count, so `[8]i16::i32x4` is an error. Any other
  pair where either type is nonnumeric needs equal sizes, and the bits are
  reinterpreted.
  Constant expressions follow these rules at every nesting depth, including casts
  through type aliases.
- `expr:~Type` — **bit reinterpret**. Reads the operand's exact bits as the
  target type with no conversion. Legal only when `Type` has the same byte size
  as the operand's type (a size mismatch is a compile error). The `~` recalls
  its bitwise heritage, so `:~` reads as "bit cast".

Every cast (`::`, `:~` and the `:>` strip cast) is a
[postfix](grammar.md#postfix), and a prefix operator (`@`, `?`, `-`, `~`, `!`)
takes its operand together with the whole postfix chain that follows it
([grammar.md](grammar.md#prefix-atoms-and-unary)). So `@p::T` is `@(p::T)`: it
casts the pointer `p` and then dereferences the result. To dereference first
and convert the value read, parenthesize the dereference: `(@p)::T`. The same
holds for `-x::T`, which is `-(x::T)`.

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var x:    i64  = -1;
    val p:    *i64 = ?x;
    val bits: u64  = @p::*u64;    # @(p::*u64): retype the pointer, read a u64
    val wide: i128 = (@p)::i128;  # read the i64, then sign-extend it
    print.printlnf("{:x} {}", bits, wide);
    ret 0;
}
```

Reading `@p::u64` as dereference-then-convert is refused, because the cast
applies to `p` and a `u64` cannot be dereferenced:

```mach error only a pointer can be dereferenced
fun widen(p: *i64) u64 {
    ret @p::u64; # error: @(p::u64) dereferences a u64
}
```

On two vector types, `::` converts lane by lane: each lane goes through exactly
the scalar `::` above, so `i32x4::f32x4` converts every lane numerically and
`i8x4::i64x4` sign-extends every lane. Both sides need the same lane count
(`i32x4::i64x2` is an error even though the two are the same size), and any
pair of lane types is allowed, including equal-size integer and float lanes
and a signedness change. A lane converts exactly as its scalar would,
including NaN, the infinities and values outside the
destination type. There is no cast between a vector and a scalar. The raw
bits of a vector are `:~`, which, like every `:~`, needs only equal byte
sizes (`i32x4:~f32x4`, `i32x4:~i64x2`).

Between an array and a vector of the same shape, `[N]T` and `TxN`, `::` converts
element by element in either direction. The element type and the count must be
the same on both sides: `[4]i32::f32x4` and `[8]i16::i32x4` are errors, and a lane
type change is a separate vector `::` after the array's lanes are in a vector. An
array that lives in memory converted to a vector is one vector load, and a vector
converted to an array and stored into a place is one vector store, which makes a
[range](#range) with `::` the load and store idiom:

```mach fragment
val a: f32x4 = p[i, 4]::f32x4;          # one vector load
p[i, 4] = (a * a)::[4]f32;              # one vector store
```

The two differ sharply on int<->float. `::` runs a numeric conversion, while
`:~` reinterprets the raw bit pattern:

```mach
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val some_i64: i64 = -1;
    val a:        u64 = some_i64::u64;  # value conversion (resize)
    val p:        *u8 = argv::*u8;      # pointer value, retyped

    val n: u64 = 1.5::u64;  # 1                  (float -> int conversion)
    val b: u64 = 1.5:~u64;  # 0x3FF8000000000000 (raw IEEE-754 bits)
    val f: f64 = b:~f64;    # 1.5                (bits read back as a float)
    print.printlnf("{} {:x} {}", n, b, f);
    ret 0;
}
```

### Float to integer

`::` from a float to an integer truncates toward zero. When the truncated value
lies outside the integer type's range, or the float is a NaN, the result
depends on when the cast is evaluated:

- **At compile time** the cast is refused (`comptime.cast_range`), the way a
  division by zero is, and the error names the value and the type. This holds
  for every integer width and both signednesses: `300.5::u8`, `(-1.0)::u32` and a
  NaN cast to `i32` in a constant expression are errors. The parentheses matter:
  `-1.0::u32` is `-(1.0::u32)` ([Cast](#cast)), a negation of the in-range `1`
  that wraps to `4294967295`.
- **At run time** the cast saturates: a value below the type's minimum gives
  the minimum, one above its maximum gives the maximum, and a NaN gives 0, the
  same on every target.

### A NaN in a constant on a target that leaves it unspecified

A compile-time float operation whose result is a NaN gives the NaN the target's
own operation returns, by the rule mirl's target model states for the result's
format: the canonical NaN on riscv, with hardware floats or without, the first
NaN operand, quieted, on x86-64, and on aarch64 the first signaling NaN operand,
or else the first NaN operand, quieted. An invalid operation with no NaN operand gives the target's
default NaN, negative on x86-64 and positive on aarch64. binary16 takes the rule
of the format the target computes it in. Where the model gives no defined NaN
result, a float operation whose result would be a NaN, arithmetic or a
conversion between float widths, is not folded at compile time, so it is never
miscompiled. SPIR-V and wasm32 are the targets that leave it unspecified: Vulkan
defines no NaN result unless the module states a float-controls execution mode,
and mach never states one, and WebAssembly lets the engine choose the NaN an
operation returns. A format whose rule mirl's target model does not state yet
is refused the same way, as a toolchain gap that closes when mirl states the
rule.

- **Where a constant is required**, a module `val`, an array length, a `$if`
  condition or a comptime argument, it has no value and is refused
  (`comptime.nan_unspecified`). The error names the target, and says whether
  the target model states the NaN as unspecified or states no rule for the
  format yet. This holds for a NaN anywhere in the expression, so `$if` over a
  comparison of such a NaN is refused too.
- **In a function body** on spirv or wasm32 the operation runs on the device or
  in the engine, as it would with operands known only at run time.

`:~` is not an operation on the value, so a NaN read from its bits is a constant
on every target.

### `f16` conversions

`::` to and from `f16` follows the rule of the other float widths:

- **`f16` to `f32` or `f64`** is exact: every binary16 value, subnormals
  included, is a binary32 and a binary64 value.
- **`f32` or `f64` to `f16`** rounds once, to nearest with ties to even, straight
  from the source (never through binary32 on the way from binary64). A value past
  the largest finite `f16`, 65504, by half a unit or more rounds to infinity of
  its sign, and a nonzero value of at most half the smallest subnormal, 2^-25,
  rounds to zero of its sign.
- **An integer to `f16`** rounds to nearest with ties to even, and one of
  magnitude 65520 or more overflows to infinity. Every integer width converts,
  `u8` to `u64` and `i8` to `i64`.
- **`f16` to an integer** truncates toward zero. A value out of the integer's
  range, an infinity or a NaN follows the rule of every float width
  ([Float to integer](#float-to-integer)).
- **`:~`** reads an `f16`'s bits as a `u16` or an `i16` and back, exactly, NaN
  payloads included.

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val d:    f64 = 0.1;
    val h:    f16 = d::f16;           # 0.0999755859375, rounded once
    val back: f64 = h::f64;           # exact: the f16 value itself
    val n:    i32 = (-2.75f16)::i32;  # -2, truncated toward zero
    val big:  f16 = 100000::f16;      # past 65504: infinity
    val bits: u16 = h:~u16;           # 0x2E66
    if (back != 0.0999755859375 || n != -2 || big:~u16 != 0x7C00 || bits != 0x2E66) { ret 1; }
    ret 0;
}
```

The target's own conversion instruction runs where it has one, and it gives the
same result:

- x86-64 with `f16c`: `vcvtph2ps` and `vcvtps2ph` to and from `f32`;
- aarch64: `fcvt` to and from `f32` and `f64` on every aarch64 target, and with
  `fp16` the integer conversions on the `h` registers (`fcvtzs`, `fcvtzu`,
  `scvtf`, `ucvtf`);
- riscv with `zfhmin`: `fcvt.s.h` and `fcvt.h.s`, and with `d` also `fcvt.d.h`
  and `fcvt.h.d`; with `zfh` the integer conversions (`fcvt.w.h`, `fcvt.h.w` and
  their unsigned and, on riscv64, 64-bit forms);
- spirv with `Float16`: `OpFConvert` from `f16`, with a subnormal made by integer code, since
  a Vulkan device may read one as zero there. A cast to `f16` is integer code, since Vulkan
  leaves the direction `OpFConvert` rounds in to the device. A target that names
  `"DenormPreserve"` in its `ext` converts from `f16` by the instruction alone.

Every other conversion is inline integer code on the binary16 encoding, joined to
the target's binary64 conversion for an integer, never a call. Vectors convert lane by lane with the
same rule ([types.md](types.md#simd-vectors)).

### `bf16` conversions

`::` to and from `bf16` follows the same rule:

- **`bf16` to `f32` or `f64`** is exact.
- **`f32` or `f64` to `bf16`** rounds once, to nearest with ties to even, straight
  from the source, so an `f64` never rounds through `f32` on the way. A value that
  rounds past the largest finite `bf16` becomes infinity of its sign, and a nonzero
  value of at most half the smallest subnormal, 2^-134, zero of its sign.
- **`f16` to `bf16` and back** each round once, since neither type holds every
  value of the other. `bf16` has 3 significand bits less than `f16`, and `f16` has
  far less range than `bf16`, so a `bf16` past 65504 may become infinity and a small
  one zero.
- **An integer to `bf16`** rounds once, straight from the integer, at every width.
- **`bf16` to an integer** truncates toward zero, under the rule of every float type
  ([Float to integer](#float-to-integer)).
- **`:~`** reads a `bf16`'s bits as a `u16`, an `i16` or an `f16` and back, exactly.

aarch64 with `bf16` narrows an `f32` by `bfcvt`, and riscv with `zfbfmin` converts by
`fcvt.bf16.s` and `fcvt.s.bf16`. x86-64 uses no instruction, since `vcvtneps2bf16`
flushes subnormals to zero. Every other conversion is inline integer code on the
encodings, spirv's included, so a driver chooses no rounding there.

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val b:    bf16 = 0.1f64::bf16;    # 0.10009765625, rounded once
    val n:    bf16 = 100000::bf16;    # 99840, the nearest bf16
    val h:    f16  = b::f16;          # 0.10009765625, which f16 holds
    val over: f16  = n::f16;          # past 65504: infinity
    val one:  bf16 = 1.0009765625f16::bf16; # 1.0
    if (b:~u16 != 0x3DCD || n:~u16 != 0x47C3 || h != 0.10009765625) { ret 1; }
    if (over:~u16 != 0x7C00 || one != 1.0) { ret 2; }
    ret 0;
}
```

### A NaN between float widths

`::` between two float types (`f16`, `bf16`, `f32`, `f64`) rounds a number once, to nearest
with ties to even, the same on every target. What it makes of a NaN is the target's,
because it is what the target's own conversion instruction does:

| target | a NaN converted to another float type |
|---|---|
| x86-64, aarch64 | keeps its sign and the top of its payload, with the quiet bit set |
| riscv32, riscv64 | the canonical NaN, positive and quiet with an empty payload |
| spirv | unspecified: a device may return any NaN |
| wasm32 | unspecified: an engine may return any NaN |

A conversion folded at compile time follows the build target's rule, so a folded
`::` gives the bits the same `::` gives at run time on that target. Where the
toolchain's target model gives no defined NaN for the format converted to, the
NaN has no rule to follow, so a constant that converts one is refused
([A NaN in a constant on a target that leaves it unspecified](#a-nan-in-a-constant-on-a-target-that-leaves-it-unspecified)). An `f16`
or `bf16` conversion the target has no instruction for follows the same rule, and
one between `f16` and `bf16` is a conversion to `f32` and one from it. `:~` never
converts, so it reads and writes a NaN's bits exactly on every target.

`::` and `:~` may add the `^` secret qualifier to a value, a by-value aggregate
or a pointer value, but never to what a pointer reaches, and neither may drop it.
Neither can erase a secret-welded pointer to `ptr`. Representation-changing `::` and `:~` casts
are rejected when either by-value representation contains a tag, including through
records, arrays, or union variants. Transparent aliases preserve the tag type.
The only secrecy downgrade is the `:>T` strip cast, which removes outer secrecy
from `^Tag` without altering the active case or inner payload qualifiers.
See [secrecy.md](secrecy.md) and [tag.md](tag.md).

## SIMD vectors

Vector types (see [types.md](types.md)) carry lane-wise operators at every lane
count, not only the 128-bit shapes. **Which operators are legal is
target-independent.** The table below is the whole surface, and it is identical on
every target and at every width — a `f32x8` add is as legal as a `f32x4` one, and
the two differ only in how they are realized.

| Lane family | `+` `-`, unary `-` | `*` | `/` | `%` | `& \| ^ ~` | `<< >>` | `== != < > <= >=` |
|---|---|---|---|---|---|---|---|
| float — `f16x8`, `bf16x8`, `f32x4`, `f64x2` | yes | yes | yes | no | — | no | → same-shape unsigned mask |
| integer — `i8x16` `i16x8` `i32x4` `i64x2` (+ unsigned) | yes | yes | yes | no | yes | yes, by a same-shape or a scalar count | → same-shape unsigned mask |

Both operands of a binary operator must be the **same** vector shape: there is no
implicit scalar↔vector mixing and no cross-shape widening, so `v + 3` is an
error. A shift's count is the exception, because it is a parameter of the shift
rather than data combined with the value, as it is for a scalar shift. Anything
the table marks `no` is a compile error, not a silent fallback:

- no vector `%` on any lane type;
- bitwise `& | ^ ~` and the shifts `<< >>` require integer lanes;
- a shift takes one of two counts. `v << w` and `v >> w`, with `w` a vector of
  `v`'s type, shift each lane by the count in the same lane. `v << n` and
  `v >> n`, with `n` a scalar of any integer type, shift every lane by `n`. The
  result has `v`'s type either way, and a scalar shifted by a vector count is
  an error.

Unary `-` negates each lane as the scalar operator does: an integer lane wraps, so
the least signed value and an unsigned lane negate modulo the lane width, and a
float lane flips its sign bit alone, so `0.0` becomes `-0.0`.

Each lane of a vector shift follows the scalar operator exactly: `>>` is
arithmetic on signed lanes and logical on unsigned ones, a count at or above
the lane width saturates (`0`, or the sign fill for an arithmetic `>>`), a
scalar count wider than the lane included, and a count that is a compile-time
constant at or above the width, a scalar or any lane of a literal, is an error.
Whether a target packs a shift depends on its lane type alone, never on what
the count holds. A uniform count, a scalar or the same count in every lane of a
literal, can take a shorter sequence, as one instruction on every baseline
instruction set:

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val x: u32x4 = u32x4{1, 2, 0x80000000, 0xF0};
    val n: u32   = argc::u32 + 31;          # 32 at run time
    val h: u32x4 = x >> 4;                  # one psrld on x86_64
    val k: u32x4 = x << n;                  # at the lane width: every lane is 0
    val m: u32x4 = x << u32x4{0, 1, 2, 3};  # a count per lane
    if (h[3] != 0x0F || k[2] != 0 || m[1] != 4) { ret 1; }
    ret 0;
}
```

```mach error shift count 32 is at least the width of `u32` (32 bits)
fun f(x: u32x4) u32x4 {
    ret x << 32;
}
```

Integer division uses each lane's signedness and scalar division behavior, including
truncation toward zero for signed quotients and the scalar behavior for division by
zero or signed overflow. A secret dividend or divisor is rejected because integer
division has variable latency. x86_64 and aarch64 realize integer vector division
as scalar lane operations, as does RISC-V without a vector unit.

### Legality is target-independent; realization is not

A legal operator means the same thing on every target, but not every target has a
packed instruction for every one. The backend picks, in order: the packed form
where the target has one, else a **defined unrolled scalar expansion** with
lane-identical results (see [policy.md](policy.md)). Neither choice changes the
answer, so nothing about the surface depends on it.

The cost does change, so a build with debug information says where it is paid.
An operation whose lanes a vector unit of the target holds, but which no unit
the build selects computes, is taken one lane at a time, and each such
operation is one warning at its own site, never one per lane. The warning names
the operation, its lane count and its lane type:

```
warning[vector.scalarize] the vector divide over 4 lanes of 32-bit integers is split into scalar operations, because no vector unit of the target computes it
  @ src/main.mach:3:41
3 | fun div(a: i32x4, b: i32x4) i32x4 { ret a / b; }
  |                                         ^
```

The warning says that what the source wrote as one vector operation is not one
on this target, where another type or another target may make it one. A lane type no
unit holds is no such case: on a target with no vector unit at all, as riscv64
without `v`, every vector operation is scalar code and none of them warns. The
site comes from the debug information, so a build without it (`debug = false`
in the profile, or `--no-debug`) reports none. Code that is portable on purpose
silences the key with `allow = ["vector.scalarize"]` in its profile, and a
declaration that scalarizes on purpose acknowledges it with
[`#[expect("vector.scalarize")]`](attributes.md#expectkey--acknowledge-a-warning).

[`simd = "require"`](manifest.md#profilename) makes every scalar expansion an
error, `vector.scalarize_refused`, in every build, with debug information or
without. It covers more than the warning does: an operation a unit computes
for none of its lanes, one whose lanes no unit holds (an `i32x5` on x86-64),
on a target with no vector unit, every vector operation, and an operation of a
constant-time function that the function computes lane by lane because the
target does not time the vector form against the lanes under the modes the
function is checked under (riscv64 with `zkt` and without `zvkt`, see
[secrecy](secrecy.md#soft-and-hard)). The error names
the function and the operation, and stands at the operation's site where the
build records one:

```
error[vector.scalarize_refused] 'example.main.div' has a vector divide over 4 lanes of 32-bit integers that no vector unit of the target computes, so `simd = "require"` refuses its scalar expansion
  @ src/main.mach:3:41
3 | fun div(a: i32x4, b: i32x4) i32x4 { ret a / b; }
  |                                         ^
```

An operation no target has an instruction for, as an integer vector divide,
is scalar code everywhere, so `require` refuses it on every target. Code that
builds under `require` writes those lanes itself, as a loop or one scalar
operation per lane, where the cost is in plain sight.

Integer `*` is where this is most visible today:

| shape | x86_64 (SSE2) | aarch64 (NEON) | riscv64 (no vector unit) |
|---|---|---|---|
| `i8x16 * i8x16` | scalar expansion | packed `mul .16b` | scalar expansion |
| `i16x8 * i16x8` | packed `pmullw` | packed `mul .8h` | scalar expansion |
| `i32x4 * i32x4` | packed `pmuludq` pair (`pmulld` under `sse41`) | packed `mul .4s` | scalar expansion |
| `i64x2 * i64x2` | scalar expansion | scalar expansion (NEON has no `.2d` multiply) | scalar expansion |

A shift is packed or expanded by its operator, its lane type and the
target's features, so a debug build and an optimised one, and a count written
in the shift or held in a local or a parameter, all get the same answer under
`simd = "require"`. What the count holds only picks the sequence: on x86_64 a
count the backend sees is the same value in every lane shifts every lane by
that one value in one instruction. It sees one where the count is a scalar
(`x >> n`) or a literal of one value in every lane (`x >> u32x4{n, n, n, n}`), or, in a build
that promotes locals to registers (`-O`), a local holding one. Any other count
is shifted in the vector registers once per lane, by that lane's count, and
the lanes merged by packed shuffles, so no lane passes through a general
register.

| shape | x86_64 (SSE2) | aarch64 (NEON) | riscv64 (no vector unit) |
|---|---|---|---|
| `<<`, `>>` on 32- and 64-bit lanes (not arithmetic `>>` on 64-bit lanes) | packed `vpsllv*` / `vpsrlv*` / `vpsravd` under `avx2`, else one `psll*` / `psrl*` / `psra*` by a register per lane merged by `punpck*qdq` and `pshufd`, or one of them for a uniform count | packed `ushl` / `sshl` | scalar expansion |
| `<<`, `>>` on 16-bit lanes | packed: one `psllw` / `psrlw` / `psraw` by a register per lane, paired into doublewords by `pslld`, `psrld` and `por` and merged as above, or one of them for a uniform count (`vpsllvw` is AVX-512BW) | packed `ushl` / `sshl` | scalar expansion |
| arithmetic `>>` on 64-bit lanes | scalar expansion (`vpsraq` and `vpsravq` are AVX-512) | packed `sshl` | scalar expansion |
| `<<`, `>>` on 8-bit lanes | scalar expansion (SSE has no byte shift) | packed `ushl` / `sshl` | scalar expansion |

The x86_64 packed instructions saturate a count at or above the lane width on
their own: `psll`, `psrl` and `psra` read the whole low quadword of the count
register as unsigned, and `vpsllv`, `vpsrlv` and `vpsravd` each lane's count,
so they need none of the scalar shift's range test. aarch64's `ushl` and
`sshl` read only a count's low byte, as a signed amount that shifts right when
negative, so `<<` and a logical `>>` clear every lane whose count is past the
width less one (`cmhi` against a splat of it, then `bic`), shifting by the
count, negated for `>>`, which is exact below the width, and an arithmetic
`>>` shifts by the count clamped to the width less one (`umin`, or `cmhi` and
`bsl` on 64-bit lanes) and negated, which fills with the sign past it. SPIR-V leaves an
`OpShift*` by the component width or more undefined, so it packs the shift
beside an `OpULessThan` against the width and an `OpSelect` of 0, or of the
shift by the width less one for an arithmetic `>>`, where the count is out of
range. A uniform count is splatted by `OpCompositeConstruct`, since `OpShift*`
takes a count per component.

A comparison is one packed compare where the target has one, its result already
the mask, and a short fixed sequence otherwise. `>` and `>=` are `<` and `<=`
with the operands exchanged, and the float compares give the scalar operators'
answer on a nan: `==`, `<` and `<=` are false and `!=` is true.

| shape | x86_64 | aarch64 (NEON) | riscv64 (no vector unit) |
|---|---|---|---|
| `==` on 8-, 16-, 32-bit lanes | `pcmpeqb` / `pcmpeqw` / `pcmpeqd` | `cmeq` | scalar expansion |
| `==` on 64-bit lanes | `pcmpeqq` under `sse41`, else `pcmpeqd`, `pshufd` and `pand` | `cmeq` | scalar expansion |
| `!=` | `==`, then `pxor` with all ones | `cmeq` and `not` | scalar expansion |
| signed `<`, `<=` on 8-, 16-, 32-bit lanes | `pcmpgt*`, and `pxor` with all ones for `<=` | `cmgt`, `cmge` | scalar expansion |
| signed `<`, `<=` on 64-bit lanes | `pcmpgtq` under `sse42`, else scalar expansion | `cmgt`, `cmge` | scalar expansion |
| unsigned `<`, `<=` on 8-bit lanes | `pminub` and `pcmpeqb`, and `pxor` with all ones for `<` | `cmhi`, `cmhs` | scalar expansion |
| unsigned `<`, `<=` on 16-bit lanes | `pminuw` and `pcmpeqw` under `sse41`, else `psubusw` and a compare with zero | `cmhi`, `cmhs` | scalar expansion |
| unsigned `<`, `<=` on 32-bit lanes | `pminud` and `pcmpeqd` under `sse41`, else both sign bits flipped and `pcmpgtd` | `cmhi`, `cmhs` | scalar expansion |
| unsigned `<`, `<=` on 64-bit lanes | both sign bits flipped and `pcmpgtq` under `sse42`, else scalar expansion | `cmhi`, `cmhs` | scalar expansion |
| `==`, `!=`, `<`, `<=` on `f32` and `f64` lanes | `cmpps` / `cmppd` with `eq`, `neq`, `lt` and `le` | `fcmeq`, `fcmeq` and `not`, `fcmgt`, `fcmge` | scalar expansion |

The complement `~` is `pxor` with all ones on x86_64 and `not` on aarch64.

Operators never widen implicitly, so a widening multiply is spelled as two lane
casts and a multiply: `a::i32x4 * b::i32x4` for `a, b: i16x4`. When both operands
are extensions of the same narrower vector type, with the same signedness, and
the whole product fits one 128-bit register, the backend emits the target's
widening multiply for that cell:

| operands | x86_64 (SSE2) | aarch64 (NEON) | riscv64 (no vector unit) |
|---|---|---|---|
| `i8x8` / `u8x8` → 16-bit lanes | extend, then multiply | `smull` / `umull .8b` | extend, then multiply |
| `i16x4` / `u16x4` → 32-bit lanes | `pmullw` + `pmulhw` / `pmulhuw` | `smull` / `umull .4h` | extend, then multiply |
| `i32x2` → `i64x2` | extend, then multiply (`pmuldq` is SSE4.1) | `smull .2s` | extend, then multiply |
| `u32x2` → `u64x2` | `pmuludq` | `umull .2s` | extend, then multiply |

A wider product, such as `i16x8` → `i32x8`, is a 256-bit value and keeps the
extend-then-multiply path where the vector register is 128 bits. x86-64 under
`avx2` holds it in one `ymm` register, and the same widening multiply fills it:
`pmullw` beside `pmulhw` over the operands, interleaved by `vpunpcklwd` into the
32-byte product. Either path gives the same lanes.

`f16` lanes realize per target as [types.md](types.md#simd-vectors) lists: packed
on spirv with `Float16`, as `f32` lanes with integer code on the lanes' encodings
at the vector's width on spirv without `Float16`, and otherwise each lane's scalar
`f16` operation ([Half-precision arithmetic](#half-precision-arithmetic)). `bf16`
lanes realize as `f16` lanes do on spirv without `Float16`, with or without it, and
as each lane's scalar `bf16` operation elsewhere. Every form gives each lane the
bits of the scalar operation.

A project that cannot afford a scalar expansion sets `simd = "require"` in its
profile (see [manifest.md](manifest.md)), which turns the shortfall into a
build error naming the function, the operation and its lanes.

A comparison produces the same-shape **unsigned mask** vector — one lane per input
lane, all-ones bits (`0xFF…`) for true and all-zeros for false, exactly what the
hardware compare yields. There is no vector-bool type. The mask element is the
unsigned integer of the input's lane width: `f32x4` / `i32x4` / `u32x4` → `u32x4`;
`f64x2` / `i64x2` → `u64x2`; `f16x8` / `bf16x8` / `i16x8` → `u16x8`; `i8x16` → `u8x16`. Select/blend is
not an operator; it is the library idiom `(mask & a) | (~mask & b)` over matching
integer lanes (the tier-3 simd library).

```mach fragment
val a: f32x4 = f32x4{1.0, 2.0, 3.0, 4.0};
val b: f32x4 = f32x4{4.0, 3.0, 2.0, 1.0};
val sum:  f32x4 = a + b;       # lane-wise -> {5.0, 5.0, 5.0, 5.0}
val mask: u32x4 = a < b;       # -> {0xFFFFFFFF, 0xFFFFFFFF, 0, 0}

val m: i32x4 = i32x4{1, 2, 3, 4};
val n: i32x4 = i32x4{4, 3, 2, 1};
val z: i32x4 = (m & n) ^ n;    # lane-wise bitwise on integer lanes
```

## An operand typed by a type parameter

Inside a generic, an operand whose type is a parameter has no operand class yet:
`T` is not an integer, not a float and not a pointer, and asking would be asking
about a placeholder. Every operator on such an operand is decided at the
instantiation instead, against that instance's concrete type, and the table above
is what it is checked against there. A type that does not support the operator is
refused at the instantiation that asked for it. See
[fun.md](fun.md).

## See also

- [expressions.md](expressions.md) — how operators compose into expressions
- [fun.md](fun.md) — an operator on a generic type parameter
- [types.md](types.md) — which types support which operators
- [secrecy.md](secrecy.md) — the `^` secret qualifier and the `:>T` strip cast
