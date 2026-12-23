# Intrinsics

Intrinsics are compiler-shipped comptime functions. They have the same
syntactic shape as user-defined function calls (`$<name>(args)`), but their
names are reserved and their implementations are built into the compiler.

The set is closed. Adding a new intrinsic requires a compiler change.

## Value intrinsics

Return comptime constant unsigned integers. The storage type is whatever
the binding declares. `usize` is a stdlib alias, not a compiler type.

A layout measurement is an **untyped comptime integer**, exactly like an integer
literal: it names a constant the compiler already knows, so putting it in a
narrower binding is a choice of representation rather than a conversion. It
adopts the binding's width and signedness, and is **refused**, never truncated,
when the measured value does not fit:

```mach error value 300 is out of range for u8 (0..255)
use std.types.size.usize;

rec Point { x: i64; y: i64; }

val A: u8    = $size_of(Point); # 16, stored in one byte
val B: i64   = $size_of(Point); # the same 16, stored in eight
val C: usize = $size_of(usize); # correct at any pointer width

rec Huge { a: [300]u8; }
val D: u8 = $size_of(Huge); # error: value 300 is out of range for u8 (0..255)
```

Without a binding to read a width from (an array length, an `#[align(...)]`
argument, a comparison against a typed value) the measurement behaves the way a
literal does in the same position.

```mach fragment
$size_of(T)             # byte size of type T
$length_of(T)           # ELEMENT count of type T
$align_of(T)            # byte alignment of type T
$offset_of(T, field)    # byte offset of T's field
```

```mach fragment
pub val POINT_SIZE: i64 = $size_of(Point);
pub val POINT_X:    i64 = $offset_of(Point, x);
```

`T` is a **type**, written with the ordinary type grammar, not just a bare
name. A generic instance, a pointer, an array, a `^` secret, and a qualified
`module.Type` are all valid, including inside the generic that owns the
parameter:

```mach fragment
fun probe[T]() u64 {
    ret $size_of(Box[T]) + $align_of(Pair[T, u64]) + $size_of(*T) + $size_of([4]T);
}
```

`$offset_of`'s **second** argument is the exception: a bare field name, or a
tag's payload case name, resolved against the aggregate layout, never a type or
a value.

`$offset_of` adopts its binding's width like the other three, and answers from
the same checked layout under the same complete-type rules as size and
alignment (see [Where a layout intrinsic is constant](#where-a-layout-intrinsic-is-constant)).
An unresolved or recursive layout is diagnosed, never guessed.

### `$length_of`: elements, not bytes

`$size_of` counts bytes and `$length_of` counts elements. For `[N]u8` the two
answers are equal. For everything else they are not, and the difference is
deliberately in the surface rather than in the caller's head: making a caller
divide by an element size is exactly the silent-arithmetic error the `u8` case
hides during development.

```mach fragment
val PIXELS: [400]f32x4 = ...;
$length_of(PIXELS)      # 400, elements
$size_of(PIXELS)        # 6400, bytes
$length_of(f32x4)       # 4, a vector's lane count
```

**Only a fixed array and a vector have an answer**, and everything else is
refused rather than guessed: a pointer (`str` included) has a length the compiler
does not know, and a record has a field count rather than an element count. The
refusal names the type it was handed.

`^` **is** stripped, which puts `$length_of` with `$size_of` rather than with the
shape predicates: how many elements are stored is a storage question, and `^[4]u8`
stores four of them.

### The operand may be a binding

Every intrinsic taking a type operand also accepts a **value binding** there,
denoting that binding's type. A binding's type has no spelling (`val LOGO: [_]u8`
really is a concrete `[7194]u8` that cannot be written), so without this a program
can index an embed and pass it around and never learn its length:

```mach fragment
#[embed("assets/logo.qoi")]
val LOGO: [_]u8;

$length_of(LOGO)        # 7194, elements
$size_of(LOGO)          # 7194, bytes

var i: u64 = 0;
for (i < $length_of(LOGO)) { ... }
```

The binding is any `val` or `var` at file scope, a local, a parameter, or a
`$each` variable that stands for an element of a pack or of a constant array, and
the answer is its type's whatever gave it that type: a written length, an array
literal, a string literal, an `#[embed]` behind `[_]` or the element of the
iteration. It folds wherever the intrinsic does, so a binding's length is an
array length, a `$if` condition and a loop bound:

```mach fragment
val NAME: [_]u8 = "mach";                 # [4]u8
def Twice: [2 * $length_of(NAME) + 1]u8;  # [9]u8

$if ($length_of(NAME) != 4) {
    $error("NAME changed");
}
```

What the operand may be:

- A name that resolves to a binding of array type answers for that type, as
  `$size_of` does for a binding of any type.
- A name that resolves to a binding of another type is that type, so
  `$length_of` refuses it with `comptime.length_of`, naming the type, as it
  refuses the type written out.
- A dotted path is read as a module-qualified type, so a field path such as
  `r.t` is refused (`module.alias_expected`). Name the field's type, or bind
  the field first.
- A `$fields` or `$cases` variable is a descriptor, not a value, so it is refused
  (`name.not_type`). The field's type is its `f.type`.
- An expression (`A[0, 2]`, a call) is refused as no type
  (`syntax.expected_type`).
- `$type_of(A)` is not a type constructor and is refused where a type is
  written (`comptime.type_constructor`). The binding itself is the operand.

This is the operand slot's rule, not a per-intrinsic one, and it is **only** that
slot. A name written where a type is expected and resolving to a value is still a
mistake in every other position, and accepting it there would turn that mistake into
a silently-typed binding.

### Where a layout intrinsic is constant

`$size_of`, `$length_of`, `$align_of`, `$offset_of` and `$type_id` fold in every **type** position, including ones resolved
before layout would otherwise be known. The measured type's layout is established
on demand when the measurement asks for it, so where the type is *declared* relative
to where it is measured makes no difference:

| position | `$size_of` / `$length_of` / `$align_of` / `$offset_of` / `$type_id` |
|---|---|
| `val` / `var` initializer | yes |
| global `align` | yes |
| record / union type `align` | yes |
| array length `[N]T` | yes |
| `$if` / `$or` condition, in a function body | yes |
| `$if` / `$or` condition, in declaration scope | only when no arm of the chain declares anything |

```mach
rec Pair { a: u64; b: u64; }

#[align($align_of(Pair))]  # a type's alignment
rec Over { x: u8; }

rec Holder { buf: [$size_of(Pair)]u8; }  # an array length, inside a field type
```

A module `val` initialized from a measurement is a compile-time constant like any
other: it serves as an array length and in a gate, in its own module and in every
module that imports it, wherever it is declared relative to the place that reads it.

```mach
rec Pair { a: u64; b: u64; }

val PAIR_BYTES: u64 = $size_of(Pair);

fun pair_bytes() u64 {
    var raw: [PAIR_BYTES]u8;
    var n:   u64 = 0;
    $if (PAIR_BYTES == 16) { n = $size_of([PAIR_BYTES]u8); }
    ret n;
}
```

`$offset_of` and a descriptor's `.offset` answer from the same checked layout that
sizes the type, under the same complete-type rules as `$size_of`. A layout the
walk cannot determine is reported, never guessed.

A `$if` / `$or` condition is not a type position, so what it can measure depends on
when the gate is decided. A gate in a function body, and a gate in declaration scope
no arm of whose chain declares anything, are both decided during type checking and
measure normally. A gate in declaration scope some arm of whose chain declares
something is decided earlier, while names are being resolved and before any type is
laid out, so a layout intrinsic there is rejected and reports why. See
[comptime-control.md](comptime-control.md).

**Inside a generic, a predicate is answered per instantiation.** `$is_record(T)`
in a `fun f[T]()` body is not decided against the template's placeholder. The gate
is deferred and re-folded once for each instantiation with `T` substituted, so
`f[SomeRecord]` and `f[u64]` take different arms from one template. A template that
is never instantiated has no instance to answer for and reports nothing.

A layout intrinsic is answered per instantiation too. One that measures `T`, or a
value whose type mentions it, sizes an array in the body of each instance, and a
member of a `$each` descriptor sizes one in each iteration:

```mach
use std.runtime;

rec Mixed { a: u32; b: u64; }

fun bytes[T]() u64 {
    var raw: [$size_of(T)]u8;
    ret $length_of(raw);
}

fun each_field() u64 {
    var n: u64 = 0;
    $each f in $fields(Mixed) {
        var raw: [$size_of(f.type) + f.offset]u8;
        n = n * 100 + $length_of(raw);
    }
    ret n;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    if (bytes[u32]() != 4 || bytes[Mixed]() != 16) { ret 1; }
    if (each_field() != 416)                       { ret 2; }
    ret 0;
}
```

A length that measures a type parameter is written wherever a type is, so in the
fields of a generic record, union or tag, in a parameter and in a return type too.
Each instance has its own:

```mach
use std.runtime;

rec Raw[T] {
    bytes: [$size_of(T)]u8;
    align: [$align_of(T) * 2]u8;
}

fun first[T](raw: *[$size_of(T)]u8) u8 { ret raw[0][0]; }

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var raw: Raw[u32] = Raw[u32]{bytes: [4]u8{0, 7, 0, 0}};
    if ($size_of(Raw[u64]) != 24 || first[u32](?raw.bytes) != 0) { ret 1; }
    ret 0;
}
```

There it reads what an instance's types answer and constants: the layout
intrinsics, the type predicates, numbers, operators and casts. `$type_name`, a comptime
parameter and a pack's `.len` size an array only in a body. An instance whose
length is no integer from 0 to 4294967295, or has no value, is refused as
`array.length_value` where the instance is spelled, with the length spelled at its
types:

```mach error the array length `8 / ($size_of(u8) - 1)` has no value
rec Split[T] { parts: [8 / ($size_of(T) - 1)]T; }

val BYTES: Split[u8] = Split[u8]{};
```

**Cycles are refused, not resolved.** A measurement whose answer is one of its own
inputs, such as `#[align($size_of(Self))]` or two types each aligned to the other's size,
is reported as a layout cycle naming the type that closes it. A pointer field does
not create one: it stores an address of fixed width, so `rec Node { next: *Node; }`
measures normally. An array length is one of its record's inputs, so one that
measures a type holding the array is refused the same way, whether the generic names
itself, as in `rec R[T] { raw: [$size_of(R[T])]u8; }`, or an instance closes the
circle, as `rec Loop { held: Raw[Loop]; }` does.

## Type predicates

Ask about a type's **shape** rather than its storage. Each takes one type operand
and folds in a `$if` / `$or` gate:

```mach fragment
$is_record(T)           # T is a record (or an instance of one)
$is_union(T)            # T is a union  (or an instance of one)
$is_tag(T)              # T is a tagged value (or an instance of one)
$is_pointer(T)          # T is a reference: the raw `ptr` or a typed `*U`
$is_integer(T)          # T is an integer primitive, signed or unsigned, of any width
$is_float(T)            # T is a float primitive, f16, bf16, f32 or f64
$is_secret(T)           # T is `^`-qualified at the outermost level
$holds_secret(T)        # any byte of T is secret
```

`$is_integer` and `$is_float` are the scalar half of the family, and they exist so
that a walk can ask what it actually wants to know instead of spelling the scalar
types out:

```mach fragment
$each f in $fields(T) {
    $if ($is_integer(f.type) || $is_float(f.type)) { ... }   # a scalar field
    $or ($is_record(f.type))                       { ... }   # descend
}
```

A ten-way `f.type == i8 || f.type == i16 || ...` chain is the shape the language
forced before these two, and every scalar type added later had to edit every one
of those chains. Nothing has to edit a predicate.

They are **comptime-only**: a gate condition selects an arm, and there is no
runtime boolean for one to become, so using a predicate as a value is an error.

**`^` is a constructor, and a predicate answers about the outermost one.** `^Pair`
is a secret, not a record, so the three shape predicates answer false and a
reflection walk refuses it instead of descending into secret storage. That is what
keeps a predicate and `$fields` in agreement: `$fields(^Pair)` refuses, so a gate
that called `^Pair` a record would send a walk into an operand the intrinsic then
rejects.

Outermost means outermost. `^*u8` is a secret pointer and `$is_pointer` answers
false. `*^u8` is a **public** pointer to secret storage and is still a pointer,
since the address is public. A generic instance answers as the declaration it
instantiates, so `Box[i64]` is a record (which is the type a reflection loop
actually meets), and `Box[^u64]` is a record too, because the instance is not itself
secret. Its field is, and the field is where a walk meets the question.

`$is_secret` is the family's fourth member and its one **exception**, and the
exception is coherent rather than special-cased: the other three ask about the shape
*under* the wrapper, this one asks about the wrapper itself. It is what makes the
other three's false readable. `$is_record(^Pair)` and `$is_record(u64)` are
otherwise the same answer, so before this a library could only ever meet a secret as
a fallthrough it had to refuse.

```mach fragment
$each f in $fields(T) {
    $if ($is_secret(f.type)) { ... }        # redact, refuse, or compare in constant time
    $or { ... }                             # an ordinary public field
}
```

`$is_secret` draws the outermost line in exactly the same place the shape predicates
do, so the four cannot disagree about what a type is:

| operand | `$is_secret` | why |
|---|---|---|
| `^u64`, `^Pair`, `^[4]u8` | true | `^` is outermost |
| `^*u8` | true | a secret **pointer**: the address is the secret |
| `^^T` | true | `^^T` collapses to `^T` |
| `*^u8` | false | a **public** pointer to secret storage |
| `[4]^u8` | false | a public array of secret elements |
| `rec S { k: ^u64; }` | false | the record is public, its **field** is secret |
| `Box[^u64]` | false | the instance is a record, its field is secret |
| `u64`, `Pair`, `ptr` | false | no `^` anywhere |

`$is_integer(^u64)` and `$is_float(^f64)` answer **false** for the same reason
`$is_pointer(^*u8)` does: the outermost constructor is `^`, and a secret is not the
thing under it. `$is_secret` is where that question is asked.

**It is not transitive, deliberately.** "Does this contain a secret anywhere" is a
different question, and folding the two together would make the common case answer
wrong: a `fmt` derive gating on a transitive answer would redact a whole record over
one field, and could not tell which field to redact. The per-field question is the
one a walk actually has, and `$is_secret(f.type)` is exactly it.

Through a reference, the per-field question **composes**:
`$is_secret($pointee_of(f.type))` says whether a pointer field points at secret
storage. Note that `$pointee_of(^*U)` is refused, so there is no route through a
secret pointer, which is correct, since `$is_secret` has already answered true for
it and a walk should stop there.

### `$holds_secret`

`$holds_secret(T)` is the transitive question, asked by code that treats a type as
bytes rather than walking it. It folds true when any part of `T` is secret, and it
is the answer the compiler already computes when it refuses to erase a typed pointer
to the raw `ptr`: one implementation, so a gate on it and that cast check cannot
disagree.

| operand | `$is_secret` | `$holds_secret` |
|---|---|---|
| `^u8`, `^Pair` | true | true |
| `[32]^u8` | false | true |
| `rec S { id: u64; key: ^[32]u8; }` | false | true |
| `Box[^u64]` | false | true |
| `*^u8` | false | true: the walk follows typed pointers, as the cast check does |
| `u64`, `[32]u8`, `Pair`, `Box[u64]` | false | false |

A memory primitive dispatches on byte class with the two together. A word kernel
over `ptr` is legal only when no byte is secret, a wholly secret type takes the
constant-time kernel, and a mixed one is handled element by element:

```mach fragment
pub fun copy[T](dst: *T, src: *T, count: usize) {
    $if (!$holds_secret(T)) { raw_copy(dst::ptr, src::ptr, $size_of(T) * count); }
    $or ($is_secret(T))     { ct.copy_bytes(dst::*^u8, src::*^u8, $size_of(T) * count); }
    $or                     { copy_typed[T](dst, src, count); }
}
```

A walk must not use it in place of `$is_secret`, for the reason above. The two
questions and when each is asked are set out in
[secrecy.md](secrecy.md#asking-about-secrecy-at-comptime).

Because the shape predicates answer false for `^T`, "nothing classifies it" remains
a usable signal on its own: a walk that gates on the shapes and refuses the
fallthrough refuses secrets. `$is_secret` turns that refusal into a decision.

```mach fragment
rec Inner { x: u64; y: u64; }
rec Outer { i: Inner; n: u64; }

$each f in $fields(Outer) {
    $if ($is_record(f.type)) {
        $each g in $fields(f.type) { ... }   # descend
    } $or { ... }                            # a scalar field
}
```

## `$pointee_of(T)`: descend through a reference

`$is_pointer` tells a walk that a field is a reference. `$pointee_of` says what it
refers to, which is what makes the reference traversable rather than merely
detectable:

```mach fragment
$pointee_of(*U)         # U
$pointee_of(**U)        # *U, one level, not all of them
```

It is a type **constructor**, in the same family as `*`, `[N]` and `^`, not a call
that returns a value. So it is written wherever a type is written, including nested
inside another intrinsic's operand and inside a generic argument list:

```mach fragment
rec Node { value: i64; next: *Inner; }

$each f in $fields(Node) {
    $if ($is_pointer(f.type)) {
        $each g in $fields($pointee_of(f.type)) {    # gate, then descend
            total = total + (@(n.[f])).[g];
        }
    }
    $or { total = total + n.[f]; }
}
```

Because `str` is `def str: *char`, a `str` field is a reference field, and
`$pointee_of(str)` is `u8`, which is what a formatter that renders a `str` field
needs.

**Everything that is not a typed reference is refused, and the refusal names what
it was handed.** A plausible wrong type here flows into a `$fields` walk that then
reports about the wrong record, so refusing is the only safe answer:

| operand | result |
|---|---|
| `*U` | `U` |
| `ptr` | refused: the raw pointer is untyped and carries no pointee |
| `^*U` | refused: a `^` secret is not a reference |
| anything else | refused, naming the type |

`^` is **not** stripped, which puts `$pointee_of` with the predicates rather than
with `$size_of`: `$is_pointer(^*U)` answers false, so descending through `^*U` would
put the intrinsic and the gate that guards it back into disagreement, and would hand
a walk secret storage the gate refused it.

**Following references does not terminate structurally.** The by-value walk `$fields`
supports does: a record cannot contain itself by value, so descending on `$is_record`
reaches a finite set of types. A reference graph has no such property:
`rec Grow[T] { p: *Grow[*T]; n: i64; }` is legal and has unboundedly many distinct
instances, and a walk that follows `p` generates `Grow[i64]`, `Grow[*i64]`,
`Grow[**i64]` without end. Such a walk is a growing cycle of instances behind a comptime
gate, and instantiation has no step limit (see [fun.md](fun.md#instantiation-ends-or-is-refused)),
so it runs until memory is refused, shown under `-v` as it grows. A library that walks
references owes its callers a termination story of its own, which is why `std.derive`
refuses reference fields rather than following them.

## `$type_name(T)`: a type's spelling

```mach fragment
$type_name(T)           # the type's spelling, as a NUL-terminated string
```

Unlike the predicates this **is** a value (`*u8`), usable anywhere one is. The
spelling is the same one diagnostics print, so a name a program reads and a name an
error reports cannot drift. Composites spell compositely (`$type_name(*Pair)` is
`"*Pair"`), and `^` spells too: `$type_name(^Pair)` is `"^Pair"`. Stripping it would
be a drift on the one qualifier where a drift matters most, since a diagnostic about
that type prints `^Pair`. An anonymous record or union spells its fields, as in
`rec { x: i64; y: u8; }`, and one more than four deep in others is cut to `rec { ... }`.

## `$type_id(T)`: a type's identity

```mach fragment
$type_id(T)             # a u64 that identifies T
```

A value, like `$type_name`, and a compile-time constant: it folds wherever the layout
intrinsics do (see [Where a layout intrinsic is constant](#where-a-layout-intrinsic-is-constant)),
so it can gate a `$if`, initialize a `val`, or be compared at run time against a
stored one. Its type is `u64`. It never adopts a narrower binding by value, because
an identity cut to 32 bits is not one: `val id: u32 = $type_id(T)` is a type mismatch.

The id is the first 64 bits of a hash over the type's canonical recipe, which spells
a nominal type by its module path and name and every other type by its parts. So:

- **Equal for the same type** wherever it is named: in any module, at any
  instantiation site of a generic, and in every compilation unit and library of one
  program. A `def` is a transparent alias, so `def Id: Point;` has `Point`'s identity.
- **Changed by a rename or a move.** Renaming the type, renaming its module or moving
  it to another module gives it a different id.
- **Different types almost always differ, but are not guaranteed to.** `^T` and `T`,
  two records named `Point` in two modules, and `Box[u64]` and `Box[u32]` have
  different recipes, but two distinct types can in principle hash to the same id,
  and the compiler does not detect it.
- **Unaffected by optimization and linking.** It is a constant the compiler folds,
  not an address, so no folding of identical code or data can merge two identities.

Inside a generic, `$type_id(T)` is answered per instantiation, as the predicates are.

```mach
use std.runtime;

rec Point  { x: u64; }
rec Box[T] { v: T; }

fun same[T, U]() u1 {
    ret $type_id(T) == $type_id(U);
}

#[symbol("main")]
fun main() i32 {
    if ($type_id(^Point) == $type_id(Point))      { ret 1; }
    if ($type_id(Box[u64]) == $type_id(Box[u32])) { ret 2; }
    if (same[Box[Point], Box[Point]]() == 0)      { ret 3; }
    ret 0;
}
```

The value is the same for every build of one program by one compiler. It is not
promised across compiler versions, so a stored identity is a check inside a
program, not a file format.

## Where `^` is stripped

One rule covers the whole surface: **`^` is stripped only where the question is
about storage.**

| asks about | strips `^` |
|---|---|
| `$size_of` / `$length_of` / `$align_of` / `$offset_of` / `$discriminant_of` | yes: a secret occupies its base type storage and exposes storage width |
| `$is_record` / `$is_union` / `$is_tag` / `$is_pointer` / `$is_integer` / `$is_float` | no: `^T` is a secret, not a `T` |
| `$is_secret` / `$holds_secret` | no: they are the queries *about* the `^` |
| `$pointee_of` | no: `^*U` is a secret, and is refused rather than followed |
| `$type_name` | no: the spelling is `^T` |
| `$type_id` | no: `^T` is a different type from `T` |
| `$fields` | no: a secret record is refused, not walked |
| `$cases` | yes: naming a tag's cases reads no value |
| type comparison (`f.type == u64`) | no: `^u64` is not `u64` |

## The type operand

`$size_of` / `$length_of` / `$align_of` / `$offset_of` / `$fields` and the queries above all take a
**type** in argument 0, written with the ordinary type grammar, plus one extra
form: a field descriptor's `f.type` inside a `$each` body. `$pointee_of` is part of
that grammar rather than one of its consumers, so it composes with every one of
them (`$size_of($pointee_of(f.type))`, `$fields($pointee_of(f.type))`).

```mach fragment
$each f in $fields(T) {
    val n: u64 = $size_of(f.type);      # the field's own size
    $each g in $fields(f.type) { ... }  # its own fields
}
```

The same form is valid in a **generic argument list**, which is what makes a walk
recursive rather than merely descending:

```mach fragment
fun eq[T](a: *T, b: *T) bool {
    $each f in $fields(T) {
        $if ($is_record(f.type)) {
            if (!eq[f.type](?a.[f], ?b.[f])) { ret false; }   # re-enter at the field's type
        }
        $or { if (a.[f] != b.[f]) { ret false; } }
    }
    ret true;
}
```

Without it, `$fields(f.type)` gives one level of descent per `$each` someone wrote,
so a walk reaches only as deep as its author hand-unrolled. With it the walk is
written once and reaches any depth.

**Termination is structural and needs no depth limit.** Each descent instantiates at
a field's own type, a record's fields are finite, and a record cannot contain itself
by value. A self-reference must go through a pointer, which is a different type and
which `$is_record` does not select. Note that a walk which followed references would
not have this property: `rec Grow[T] { p: *Grow[*T]; }` is legal and has unboundedly
many distinct instances reachable through its pointer.

Inside the loop a field's type has no spelling, only the descriptor. A path that is
genuinely a qualified type name (`mod.Type`) still reads as one, and a wrong one
still reports against the type grammar, in the generic argument list exactly as in
an intrinsic operand. A name that is not a `$each` loop variable is reported where
it is written.

## Type intrinsic

`$type_of(expr)` produces a comptime type value: the resolved type of its
argument `expr`. Type values have no runtime representation. They are only
meaningful as operands in comptime type comparisons.

```mach fragment
$type_of(expr)          # comptime type value of expr
```

Type values can be compared with `==` / `!=` inside `$if` conditions:

```mach fragment
$if ($type_of(arg) == i64) { write_i64(w, arg); }
$or ($type_of(arg) == str) { write_str(w, arg); }
$or { $error("unsupported type"); }
```

A bare type name (e.g. `i64`, `str`, `Point`) is the other valid operand.
The comparison selects one branch at compile time per monomorphization
instance, which is useful for per-element type dispatch inside `$each` bodies.

The operand is read at the **instance's** concrete type, in a plain generic as
much as in a pack-tailed one, and whether it is a parameter, a local, a field, or
a type derived from a generic parameter (`*T`). `$type_of(x) == T` against a
generic parameter compares the instance's argument on both sides, so it holds.

The provably-dead arms are **pruned** before type-checking, so each arm uses
`arg` at its own concrete type with no per-arm cast: the `str` arm above is
never checked against a `u64` element. Only the selected arm is type-checked
and emitted.

## Field intrinsic and projection

`$fields(T)` produces a comptime sequence of field descriptors for record type
`T`, written with the full type grammar exactly as the layout intrinsics take it
(`$fields(Box[T])`, `$fields(Pair[A, B])`, `$fields(mod.Rec)`). A union is
refused: its variants overlap in storage, so a member walk over them would report
distinct fields at distinct offsets that do not exist. Each descriptor carries
three readable properties:

| Property   | Type     | Value                                        |
|------------|----------|----------------------------------------------|
| `f.name`   | `*u8`    | field name as a NUL-terminated string        |
| `f.type`   | type val | comptime type value of the field's type      |
| `f.offset` | integer  | byte offset of the field in `T`'s layout     |

`$fields(T)` is consumed by `$each f in $fields(T)`. Inside the loop body,
`v.[f]` projects the concrete field off an instance `v`. It is an lvalue
(readable and writable, including through a pointer receiver).

```mach fragment
$fields(T)              # comptime field sequence for record T
v.[f]                   # comptime field projection: access the field f on v
```

```mach
use std.print;
use std.runtime;

rec Pair { x: i64; y: i64; }

fun sum(p: Pair) i64 {
    var total: i64 = 0;
    $each f in $fields(Pair) {
        total = total + p.[f];  # p.x on iteration 1, p.y on iteration 2
    }
    ret total;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{}", sum(Pair{x: 3, y: 4}));
    ret 0;
}
```

`$each f in $fields(Empty)` expands to nothing when `T` has no fields.

### Heterogeneous fields

Because each `$each` iteration re-types `v.[f]` to the concrete field type,
heterogeneous records work naturally:

```mach
use std.print;
use std.runtime;

rec Mixed { a: i64; b: u8; }

fun total(m: Mixed) i64 {
    var t: i64 = 0;
    $each f in $fields(Mixed) {
        t = t + m.[f]::i64;  # m.a (i64) on iter 1, m.b (u8) cast to i64 on iter 2
    }
    ret t;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{}", total(Mixed{a: 10, b: 2u8}));
    ret 0;
}
```

### Descriptor reads

Field descriptor properties can be read inside the loop body:

```mach
use std.print;
use std.runtime;

rec Mixed { a: i64; b: u8; }

fun offsum(m: Mixed) i64 {
    var s: i64 = 0;
    $each f in $fields(Mixed) {
        s = s + f.offset::i64;  # 0 + 8 = 8 for Mixed { a: i64; b: u8; }
    }
    ret s;
}

fun count_i64(m: Mixed) i64 {
    var n: i64 = 0;
    $each f in $fields(Mixed) {
        $if (f.type == i64) { n = n + 1; }
        $or                 {}
    }
    ret n;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val m: Mixed = Mixed{a: 10, b: 2u8};
    print.printlnf("{} {}", offsum(m), count_i64(m));
    ret 0;
}
```

Note: if a record has a field literally named `type`, that ordinary field
access (`v.type`) is unaffected. `v.[f]` projection uses the `$each` loop
variable, which is always a field descriptor, never a regular member.

### Nested `$each`

`$each` can be nested:

```mach fragment
fun cross(p: Pair, q: Pair) i64 {
    var t: i64 = 0;
    $each f in $fields(Pair) {
        $each g in $fields(Pair) {
            t = t + p.[f] * q.[g];
        }
    }
    ret t;
}
```

## Tag reflection: `$cases` and `$discriminant_of`

The intrinsics described here are the reflection half of the tagged-value
contract in [tag.md](tag.md).

`$cases(T)` produces a comptime sequence of owner-qualified case descriptors for
a tag type `T`, in declaration order:

```mach fragment
$cases(T)               # comptime case descriptor sequence for tag T
```

`$cases(T)` is consumed by `$each case in $cases(T)`. Each case descriptor provides
five readable properties:

| Property           | Type      | Value                                                        |
|--------------------|-----------|--------------------------------------------------------------|
| `case.name`        | `*u8`     | case name as a NUL-terminated string                         |
| `case.has_payload` | predicate | comptime predicate, valid only as a `$if` gate condition     |
| `case.type`        | type val  | comptime type value of the payload                           |
| `case.offset`      | `u64`     | byte offset of the payload in `T`'s layout                   |
| `case.code`        | `u64`     | declaration ordinal case code, the stored discriminator value |

Accessing `case.type` or `case.offset` on a descriptor whose `has_payload` is false
is a compile error. Gate on `case.has_payload` first. `case.type` preserves all
declared payload qualifiers, and over a generic instantiation it names the
specialized payload type. `$is_tag(^T)` is false, and `$cases(^T)` is rejected.
`$fields` refuses a tag and `$cases` refuses a record.

Inside the loop body, `sel value.[case]` is the case test and `value.[case]` is
the guarded payload place:

```mach
use std.print;
use std.runtime;

tag Reply: u8 { empty; value: i64; }

fun consume[T](v: T) {
    print.printlnf("value {}", v);
}

fun walk[T](value: T) {
    $each case in $cases(T) {
        if (sel value.[case]) {
            $if (case.has_payload) {
                consume[case.type](value.[case]);
            }
        }
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    walk[Reply](Reply.value{42});
    ret 0;
}
```

`sel value.[case]` opens the same guards as `sel value.case`, so `value.[case]`
is readable, writable and addressable exactly where the named place would be.
Tags construct through the same single-case literal rule after specialization:
`T.[case]{payload}` for a payload case and `T.[case]{}` for a payloadless one.
A descriptor from another nominal type or another generic instantiation is
rejected wherever it is used: in `sel`, in a projection and in a literal head.

`$discriminant_of(T)` produces the actual unsigned integer type used to store
the discriminator (`u8`, `u16`, `u32`, or `u64`). It may inspect outer-secret
types (`$discriminant_of(^T)`) because it reports storage metadata rather than
the active case. `$cases(^T)` enumerates `T`'s cases for the same reason: naming a
type's cases reads no value. Testing which case a `^T` value holds, `sel v.[c]`,
stays refused as a branch on a secret (`secret.tag_case`).

`$offset_of(T, payload_case)` reuses the layout intrinsic to report the offset
of the payload area that holds the case. Naming a payloadless case is an error. Like `$size_of` and
`$align_of`, layout answers for tags come from the checked target layout and are
available during type checking.

## `$each`: compile-time unroll

`$each` is a statement form that splices its body once per element of a
comptime sequence. There are four sequence forms:

```mach fragment
$each f in $fields(T) { ... }    # one iteration per field of record T
$each case in $cases(T) { ... }  # one iteration per case of tag T
$each a in va { ... }            # one iteration per element of pack va
$each x in ARR { ... }           # one iteration per element of a constant array val
```

`$each` is valid only in statement scope (inside a function body). It is not
a loop. The body is duplicated at compile time, not iterated at runtime.
Enclosing runtime variables (e.g. an index or accumulator) are shared across
all unrolled copies. A copy is no block, so a `fin` directly in the body is refused
with `fin.each`, and stands in a block of its own inside it instead (see
[statements.md](statements.md#fin-deferred-block)).

See [variadics.md](variadics.md) for the pack form (`$each a in va`).

### `$each` over a comptime-constant array

`$each x in ARR` unrolls the body once per element of `ARR`, binding `x` to that
element's compile-time constant per iteration. Unlike the pack and `$fields`
forms, every element shares one type (the array's element type), so the loop
variable is an ordinary constant value: it reads as a value, casts, dispatches a
per-element `$if`, and, for a record element, projects fields with `x.field`.

```mach
use std.print;
use std.runtime;

val PRIMES: [4]i64 = [4]i64{2, 3, 5, 7};

fun sum() i64 {
    var total: i64 = 0;
    $each x in PRIMES {
        total = total + x;  # x is 2, then 3, then 5, then 7
    }
    ret total;  # 17
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{}", sum());
    ret 0;
}
```

A per-element `$if` selects its arm from the element's constant, so heterogeneous
handling falls out of the unroll:

```mach fragment
rec Rule { tag: i64; fn: fun(i64) i64; }

val RULES: [3]Rule = [3]Rule{
    Rule{tag: 1, fn: inc},
    Rule{tag: 2, fn: dbl},
    Rule{tag: 3, fn: neg},
};

fun run(n: i64) {
    $each r in RULES {
        $if (r.tag == 2) { use_double(r.fn(n)); }   # r.fn folds to the element's function
        $or              { use_other(r.tag, r.fn(n)); }
    }
}
```

**Eligibility.** `ARR` must name an immutable `val` (never a `var`), declared in
the current module, in a body, or in a module it imports, whose type is a
fixed-size array `[N]E` fully initialized by an array literal of exactly `N`
elements. `E` must be a scalar or record type, and
nested-array element types are not supported. An empty array (`[0]E`) unrolls to
nothing. Each violation is reported with a teaching diagnostic.

`x.field` on a record element projects the element's constant: a scalar field
folds to a constant, a field the literal leaves out reads as its zero, and a
record field materializes the nested literal, at any depth (`x.a.b`). A part of
the element with no compile-time value, such as a function-pointer field, is
read from the array itself. `x` itself is a constant and has no address (`?x` is
rejected).

## Diagnostic intrinsics

`$error("msg")` fails compilation with `msg` when it is **reached**, on a live
path: an unconditional position, or a `$if` / `$or` arm the compiler selects. A
`$error` in a discarded (dead) arm never fires, so it is the natural total-
coverage fallback for a `$type_of` dispatch: the unhandled-type `$or {}` arm
fails the build at compile time instead of falling through to a runtime error.

`$error` is valid in both declaration and statement scope and takes one
message, a string literal or a `val` string constant. A `$error` in a generic
body fires per instance, so in a generic nothing instantiates it never fires.
One that fires in declaration scope refuses its module,
and the modules that import it report nothing: see
[comptime-control.md](comptime-control.md#a-module-refused-by-its-own-error).

```mach fragment
$error("msg")           # fails compilation when reached

$if (!supported) {
    $error("this target is not supported");
}

$if ($type_of(arg) == i64) { write_i64(w, arg); }
$or ($type_of(arg) == str) { write_str(w, arg); }
$or { $error("no writer for this argument type"); }    # compile error on an unhandled type
```

## `$zeroize(p, count)`: a wipe no pass removes

`$zeroize` writes zero to every byte of `count` values of the pointee of `p`. It is
the one intrinsic that does its work at run time, because no function can state
what it states: see [the zeroizing-write guarantee](secrecy.md#the-zeroizing-write-guarantee).

```mach fragment
var key: [32]^u8;
# ...
$zeroize(?key, 1);
```

`p` is a `*T` for any `T`: public, wholly secret or mixed, with no cast, since the
wipe reads nothing and changes no qualifier. `count` is a public integer. It is an
expression statement and gives no value.

## Not provided as intrinsics

Other code intrinsics, runtime-instruction emitters like `trap`, `fence` and
`pause`, are not in the compiler-shipped set. They belong in stdlib as
functions with per-arch `asm` bodies. See [policy.md](policy.md).

**`$assert` is not an intrinsic either**, and is not planned as one: `$if` and
`$error` already compose to it exactly, so a dedicated directive would add spelling
without adding capability. Write the composition directly.

```mach fragment
# instead of $assert(cond, "msg")
$if (!cond) { $error("msg"); }

$if (!($mach.build.arch == $mach.arch.x86_64)) { $error("expected x86_64"); }
```

The composition inherits `$if`'s condition rules, which is the point: the same
conditions fold there as in any other gate, and the ones that do not (a type query
over an unbound generic parameter, anything asked of a chain that also declares
something) refuse with their own cause rather than through a second surface that
could describe them differently. A chain written this way declares nothing, so it is
decided during type checking and can measure a type. See
[comptime-control.md](comptime-control.md).

## See also

- [comptime.md](comptime.md): channel overview
- [comptime-control.md](comptime-control.md): `$if` / `$or`
- [variadics.md](variadics.md): `$each a in va`, `va: ...`, `va.len`, `va...`
