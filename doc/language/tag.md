# `tag`: tagged value

A `tag` is a discriminated aggregate value that represents exactly one active
case at any moment. Each case has a name and either one explicitly typed payload
or no payload at all.

This page is the tagged-value contract: declarations with an
explicit discriminator, `Type.case{payload}` construction, `sel` case tests,
lexical payload guards, the debug-profile discriminator trap, checked layout
and the reflection intrinsics. There is no flow-sensitive analysis, no `try`
expression and no compiler-known failure type: `res`, `opt` and `err` are
ordinary std tags.

## Grammar

```mach fragment
tag NAME: u8 {
    case1;
    case2: type;
    ...
}

tag NAME[T, E]: u8 { ... }      # generic over type parameters
```

A case is declared with an identifier, an optional colon followed by a payload
type, and a terminating semicolon. Empty tags and duplicate case names are
rejected.

Tags use the standard aggregate declaration and generic parameter rules. Tag
declarations reject names that match SIMD vector spellings such as `f32x4`,
because vector spellings resolve as vector types in type positions.

## Examples

```mach
pub tag Reply: u8 {
    empty;
    value: i64;
}

pub tag ParseError: u8 {
    invalid;
    overflow;
}

pub tag Tree[T]: u8 {
    leaf: T;
    empty;
}
```

When multiple values must accompany a case, use an ordinary record payload:

```mach
use std.types.size.usize;
use std.types.string.str;

pub tag Entry: u8 {
    none;
    pair: rec { key: str; count: usize; };
}
```

An empty tag, a duplicate case name and a discriminator too narrow for the
case count are rejected:

```mach error duplicate tag case name
tag Twice: u8 {
    one;
    one;
}
```

## Construction and initialization

A tag value is constructed by naming the type, the case and the payload:

```mach
tag Reply: u8 { empty; value: i64; }

val empty_reply: Reply = Reply.empty{};
val num_reply:   Reply = Reply.value{42};
```

The payload is positional because a case carries exactly one, and a payloadless
case takes empty braces. There is no other construction form:

- Omitting a payload on a payload-bearing case (`Reply.value{}`) is a compile error
- Supplying a payload to a payloadless case (`Reply.empty{1}`) is a compile error
- Supplying more than one payload (`Reply.value{1, 2}`) is a compile error
- Naming the payload (`Reply.value{value: 1}`) is a compile error
- The record-literal form (`Reply{value: 1}` or `Reply{empty}`) is a compile error
- A case selector alone (`Reply.value`) is not a value

```mach error this tag case needs a payload
tag Reply: u8 { empty; value: i64; }

val missing: Reply = Reply.value{}; # the case declares a payload
```

Whole-value assignment replaces the selected case and payload together.

### Default initialization

Zero initialization selects the first declared case and zero-initializes its
payload if one exists.

```mach
use std.print;
use std.runtime;

tag Reply: u8 { empty; value: i64; }

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var reply: Reply;  # selects Reply.empty
    if (sel reply.empty) { print.println("empty"); }
    ret 0;
}
```

## The std failure tags

The canonical failure types are ordinary std tags, declared in
`std.types.result`, `std.types.option` and `std.types.error` with fixed generic arities and no compiler knowledge of
their names. They use the same mechanisms as every user tag: the same
construction form, `sel`, guards, layout and reflection. A module imports the
ones it spells:

```mach
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;
```

std declares them as:

```mach
pub tag res[T, E]: u8 { err: E; ok: T; }
pub tag opt[T]:    u8 { none; some: T; }
pub tag err[E]:    u8 { err: E; ok; }
```

- `res[T, E]` is either an error of type `E` or a value of type `T`. `err: E` is
  the first declared case and `ok: T` the second.
- `opt[T]` is either absence or a value of type `T`. Payloadless `none` is
  first and `some: T` second.
- `err[E]` is either an error of type `E` or payloadless success. `err: E` is
  first and payloadless `ok` second. It is distinct from `opt[E]`, not an alias.

There is no defaulted type argument, general type inference, dummy success
type, unit value, constructor function or automatic error conversion.

```mach
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;

tag ParseError: u8 { invalid; overflow; }

val res_good: res[i64, ParseError] = res[i64, ParseError].ok{42};
val res_bad:  res[i64, ParseError] = res[i64, ParseError].err{ParseError.invalid{}};

val opt_present: opt[i64] = opt[i64].some{42};
val opt_absent:  opt[i64] = opt[i64].none{};

val err_finished: err[ParseError] = err[ParseError].ok{};
val err_failed:   err[ParseError] = err[ParseError].err{ParseError.overflow{}};
```

Default initialization of `opt[T]` selects `none`. Default initialization of
both `res[T, E]` and `err[E]` selects `err` with a zero-initialized error
payload. The case names `ok`, `err`, `some` and `none` are members of their
tags, not keywords.

Their layouts and closed case sets are part of std's SemVer contract. They first
shipped in std 2.0.0 paired with Mach 5.0.0. They are std declarations like any
other: the compiler has no knowledge of the three names, they resolve only through an
import or a declaration in scope, and a module may declare its own `res`, `opt`
or `err` as a tag or as anything else. Declaring one twice in a module is the
ordinary duplicate definition. A module that spells `res` without importing it
is rejected the way any unresolved type name is:

```mach error unresolved type name `res`
tag ParseError: u8 { invalid; }

fun parse(x: i64) res[i64, ParseError] {
    ret res[i64, ParseError].ok{x};
}
```

## Case tests

`sel place.case` is a boolean expression that is true when `place` currently
holds `case`. It reads only the discriminator, never a payload, and has no side
effects.

```mach
tag Reply: u8 { empty; value: i64; }

fun describe(reply: Reply) i64 {
    if (sel reply.value) {
        ret reply.value;  # reply holds value here
    }
    or {
        ret 0;  # reply holds empty here
    }
}
```

The operand is a place: a binding, a field, an index or a dereference, followed
by exactly one case name of that place's tag type. A pointer to a tag is a place
too: `sel p.case` with `p: *Reply` auto-dereferences the pointer once and tests
its pointee, exactly as the payload place `p.value` already reads through it. A
call or other temporary is not a place. The result is a `u1`, the type of std's
`bool`, so it composes with `!`, `&&` and `||`, can initialize a `bool` binding,
and can be returned.

```mach
use std.types.bool.bool;
use std.types.bool.false;
use std.types.option.opt;

tag Reply: u8 { empty; value: i64; }

fun tests(reply: Reply, next: opt[i64], a: opt[i64], b: opt[i64]) bool {
    val done: bool = sel reply.value;
    for {
        if (!sel next.some) { brk; }
        brk;
    }
    if (sel a.some && sel b.some) { ret done; }
    ret false;
}
```

`sel` takes a place, so a call result is refused:

```mach error `sel` needs a place
tag Reply: u8 { empty; value: i64; }

fun make() Reply {
    ret Reply.empty{};
}

fun test() i64 {
    if (sel make().empty) { ret 1; }
    ret 0;
}
```

`sel` is a keyword. Comparing a tag with `==`, whole-tag equality, payload
equality, ordering, a `.kind` field and a `match` construct do not exist. An
outer-secret `^Tag` protects the selected case as well as the payload, so `sel`
refuses one.

`sel` also evaluates at comptime over a constant tag. A `$if (sel C.case)`
gate on a module `val` constructed with `C.case{...}` tests the constant's
selected case, guards `C.case` in its arm the same way a runtime chain arm
does, and its payload reads fold to the constant payload. A comptime `sel` on
anything that is not a constant tag element (a parameter, a local, or a module
`var`) is rejected with a located diagnostic
at the condition, and a payload read of a case the constant does not hold is a
compile-time error rather than the runtime undefined behavior, because comptime
state is never stale.

## Payload places and guards

`value.case` is a payload place. Reading it, writing it and taking its address
are legal only inside a guard for that place and case. A guard is a lexical
region, not a flow fact: a chain arm whose condition is exactly `sel P.c` guards
`P.c` inside its block, and a chain whose every arm exits guards the remainder
of the enclosing block for the case the chain left untested.

```mach
tag Reply: u8 { empty; value: i64; }

fun read_value(reply: Reply) i64 {
    if (sel reply.value) {
        ret reply.value;  # guarded by the arm condition
    }
    ret 0;
}
```

A chain's final bare `or` stands where that remainder does: when every arm before
it tests one place with `sel`, `!sel` or a `||` of `sel` tests, and they leave one
case untested, the `or` body is guarded for that case, whether or not the arms
exit. An arm `sel P.a || sel P.b` tests both cases. It opens no guard in its own
block, but the arms after it know neither case holds.

```mach
tag Shape: u8 { dot; line: i64; square: i64; }

fun size(s: Shape) i64 {
    if (sel s.dot) {
        ret 0;
    }
    or (sel s.line) {
        ret s.line;
    }
    or {
        ret s.square * s.square;  # the one case the arms left untested
    }
}
```

A payload read outside a guard is a compile error:

```mach error a tag payload requires a `sel` guard
tag Reply: u8 { empty; value: i64; }

fun read_value(reply: Reply) i64 {
    ret reply.value; # no guard opens here
}
```

Inside a condition, the right operand of `&&` is guarded by a `sel P.c` that is
its left operand, because `&&` short-circuits. `||`, `!` and every other
operator open no guard.

A chain whose arms test one place this way and leave no case untested always
enters one of its arms, so it needs no bare `or` to close it, and a function
that returns from every arm does not reach the end of its body (see
[fun.md](fun.md#a-body-with-a-result-ends-in-ret)).

A guard is matched by spelling, so a guarded place must be a path of
identifiers, fields, dereferences and indexes by a name or a literal, and `sel`
rejects anything else.

Inside a guard the payload place is ordinary storage: reading it copies under
the existing value rules, writing it keeps the selected case, and `?value.case`
yields a typed pointer to naturally aligned storage. Whole-value assignment to
the guarded place is a compile error. Rebind to a new name instead.

```mach error cannot assign to this place inside a guard
tag Reply: u8 { empty; value: i64; }

fun reset(reply: Reply) i64 {
    var r: Reply = reply;
    if (sel r.value) {
        r = Reply.empty{}; # whole-value assignment inside the guard
        ret 1;
    }
    ret 0;
}
```

The check covers the guarded place and every object it is reached through by
value (`b.r = ...` under `sel b.r.value` is refused too). A pointer ends that
chain: under `sel p.value` with `p: *Reply`, writing `@p = ...` is not tracked,
because a write through a pointer is the ordinary raw-memory obligation below,
and reassigning `p` ends the guard as the next paragraph says.

Assigning anything else the place's spelling names is allowed and ends the
guard: a name standing as an index or a range count (`i` under
`sel items[i].value`), a pointer the place is reached through (`p` under
`sel p.value`), or a range over an object the place indexes. From there on the
spelling may name a tag no `sel` tested, so a payload read after the assignment
is refused with `tag.payload_unguarded`. After the assignment means the rest of
the region past it, also when it sits in a nested `if` that may not have run;
the whole of a loop that holds it, condition included, when the guard opened
outside that loop, because a later iteration runs after an earlier one's
assignment; and a `fin` body when the rest of the fin's block holds it, because
the fin replays when the block ends. A guard opened inside a loop body is tested
again on every iteration, so an `i = i + 1` that closes such a body ends nothing
a later read relies on. Read the payload before the assignment, bind it to a name
across it, or test the case again after it. A name changed through a pointer to
it, such as `?i` handed to a call, is not tracked, because the language does not
track what a pointer can reach.

```mach error the guard for this payload ended
tag Reply: u8 { empty; value: i64; }

fun second(replies: *Reply) i64 {
    var i: u64 = 0;
    if (sel replies[i].value) {
        i = i + 1;
        ret replies[i].value; # replies[i] is now an element no `sel` tested
    }
    ret 0;
}
```

A payload read whose case is no longer selected is undefined behavior of the
same class as a stale pointer read. A raw pointer to a payload does not pin a
case or extend a lifetime. There is no borrow checker, proof analysis or runtime
validator. Where the run-time checks are on, a guarded payload access compares
the discriminator and traps on mismatch, the run-time check a run-time array index
gets ([types.md](types.md)). The profile's `checks` key decides both, and a
profile that states none checks exactly when it does not optimise and its target
can trap ([manifest.md](manifest.md#profilename)). SPIR-V cannot: the SPIR-V
specification leaves executing `OpUnreachable` undefined, so a check ending in it
would add a compare and no safety. A SPIR-V build therefore leaves a wrong-case payload read
unchecked, the undefined behaviour this paragraph starts with, and a profile stating
`checks = true` for it is refused. The comparison is left out where the value
is a local or parameter that nothing takes the address of, in whole or in part,
since no pointer to it exists and a write by name under the guard is refused or
ends the guard.

## Layout and representation

A tag is laid out with its discriminator at byte offset zero in target byte
order. The discriminator type is the one the declaration names after the tag
name (`tag Name: u8 { ... }`), one of `u8`, `u16`, `u32` or `u64`, and a type too
narrow to number every declared case is rejected. Declaration order determines
case codes, starting at zero. Single-case tags still include a discriminator.

Let `D` be the discriminator size. Let `M` be the maximum payload size, and
`PAlign` the maximum payload alignment (or 1 when no cases have payloads). The
common payload offset is `align_up(D, PAlign)`. Total object alignment is the
maximum of discriminator alignment, payload alignment, and any explicit
`#[align(N)]` attribute. Total size is the aligned extent of the common payload
area. Tags with no payloads contain only the discriminator and trailing padding.

A byte of a tag is never public under one case and secret under another. Two
cases share bytes only where they agree on the class of every byte both cover,
the comparison a `uni`'s variants must pass: secret against secret, public
against public, a pointer that reaches a secret only against a pointer to the
same storage, and padding counting as public, since a public payload's padding
can be read through a pointer to it. The payloads are placed in areas after the
discriminator: taking the cases in declaration order, each joins the first area
whose every case it agrees with, or opens a new one, and the areas follow the
discriminator in ascending order of alignment, ties in the order they were
opened. Each area holds its payloads at its own offset, sized and aligned as the
largest of them. A payloadless case is in no area, a generic case typed by a
parameter is placed at each instance, and a nested tag's bytes are classed by
its own layout. A tag whose payloads all agree, which is every tag with no
secret anywhere below it, has the single payload area described above.

The rule costs size only where payloads disagree: `res[^u64, E]` with a
one-byte `E` stays 16 bytes (the error at offset 1, the secret at 8), while
`tag T: u8 { p: u64; s: ^u64; }` grows from 16 to 24 bytes and
`res[[4]^u64, u64]` from 40 to 48. At worst every payload has an area of its
own, which is no larger than laying the payloads out one after another in any
order, and merging agreeing payloads into one area never makes it larger, as
long as no payload with no bytes is aligned past one byte. A by-value tag is passed and returned like any aggregate of its size.

Packing with `#[packed]` places the payload immediately after the discriminator
at offset `D` with base alignment 1, and each further area immediately after the
one before it, in the order they were opened. Explicit alignment raises object alignment
and rounds total size without repacking nested payloads. Packed value access
uses legal unaligned operations. A typed payload pointer must not promise
stronger alignment than its storage provides.

### Tags in shaders

On a SPIR-V target a tag has the layout above wherever the host sees it: in a storage,
uniform or push-constant block and behind a physical pointer. `$size_of`, `$align_of` and
`$offset_of` answer with that layout. SPIR-V has no memory that two payloads share, so the
module declares the shared bytes as an array of integers and builds a payload from them as
it is read. In a shader's own memory (locals, module variables, `#[gpu.shared]` variables,
parameters and results) each payload is a member of its own, one after another, so a tag
takes the room of all of them there. Assigning a tag between the two converts it.

- A discriminator of 8 or 16 bits, as `opt`, `res` and `err` have, needs the storage feature
  of its width in a block, `StorageBuffer8BitAccess` for a `u8` in a storage buffer. In a
  shader's own memory it is held in 32 bits and needs nothing.
- Every payload must be of a type a shader holds a value of. A function type, a vector of
  more than four lanes and an array of no elements are not, and a tag that carries one is
  refused with `spirv.unsupported`. A type that needs a feature the target does not select
  is refused with `spirv.capability`: a pointer without `PhysicalStorageBufferAddresses`,
  an integer of 64 bits or more without `Int64`, an `f64` without `Float64` and an `f16`
  without `Float16`. Either message names the case and the type.
- A payload in a block is refused where the rules of the block do not place it, as any
  member is (see [attributes.md](attributes.md)).

Debug information describes a tag as a structure laid out the same way. Its
first member, `tag`, holds the discriminator as an enumeration that names every
case by its code, and each case with a payload follows as a member named for the
case at the offset of the payload area that holds it. `tag` is a keyword, so no
case can take that name.

Construction captures the active payload before overwriting the destination and
writes the discriminator and the active payload. Nothing else is written: the
tag-owned gaps, the payload bytes past the active case and the tail padding are
unspecified, and replacing a larger case leaves the bytes that become inactive
as they were. A tag that holds a secret is the exception, as every secret
aggregate is: those bytes are zeroed wherever a value of it is built (see
[secrecy.md](secrecy.md#padding-of-secret-aggregates)). Zeroing any other tag
is an explicit action, `std.memory.zero`. Active payload representation rules
remain unchanged, including raw union bytes.

Representation-changing `::` and `:~` casts are rejected when either by-value
representation contains a tag, including through records, arrays, or unions.
Same-type identity casts remain valid, and transparent aliases preserve type
identity. Ordinary pointer retyping remains an explicit raw-memory operation.
Reading through a typed tag pointer requires live, aligned storage with a valid
case code and a valid selected payload. A pointer cast does not validate raw data.

Stripping secrecy with `:>` removes only outer secrecy from the tag value and preserves the active case and inner
payload qualifiers.

## Secrecy and ownership

A public tag has a public discriminator, while each payload retains its declared
secrecy. A tag may mix public and secret payloads, unlike a `uni`, because no
two of its cases share a byte at two classes (see
[Layout and representation](#layout-and-representation)): a stale pointer to a
payload, kept past a write that switched the tag to another case, reads only
bytes of the class its type states. Building a value of a tag that holds a
secret zeroes it whole, so a new case leaves none of the old case's bytes behind.
Outer `^Tag` also protects the active case. Secret-dependent case tests
must obey the constant-time rules. Copies preserve potentially
secret storage across all cases and use the fixed public type extent, rather
than choosing a copy size from a secret active case.

An immutable pointer binding does not make its pointee immutable. Raw payload
pointers carry the lifetime and active-case obligations above. Tags introduce
no borrow checker, moves, destructors, allocation, unwinding, or automatic
resource rollback. Address-bound owners initialize caller-owned final storage
and are not returned by value inside results.

## Reflection

Tags support comptime reflection through three intrinsics:

- `$is_tag(T)` is true for public tag shapes, including canonical tags, and is
  false for `^T`. Like every type predicate it is written only as a `$if` gate
  condition
- `$cases(T)` yields a comptime sequence of case descriptors
- `$discriminant_of(T)` returns the unsigned integer type used for the discriminator

Case descriptors expose `name`, `has_payload`, `type`, `offset`, and `code`.
Accessing `type` or `offset` on a descriptor where `has_payload` is false is an
error.

```mach fragment
$each case in $cases(T) {
    if (sel value.[case]) {
        $if (case.has_payload) {
            consume[case.type](value.[case]);
        }
    }
}
```

`sel value.[case]` is the case test, `value.[case]` is the guarded payload
place, and `T.[case]{payload}` constructs through the same single-case rule
after specialization.

## Deprecation

`#[deprecated]` and `#[deprecated("msg")]` apply to a `tag` declaration and,
inside the body, to a single case, where it is the only attribute a case
accepts. A deprecated case warns at every external construction, `sel` test
and payload place that names it (see [attributes.md](attributes.md)).

`#[volatile]` on a tag makes every access to its storage, discriminator and
payload alike, a volatile access (see
[attributes.md](attributes.md#volatile--every-access-to-the-type-is-a-volatile-access)).

## See also

- [attributes.md](attributes.md) - `#[deprecated]`, `#[packed]`, `#[align(N)]`, `#[volatile]`
- [rec.md](rec.md) - records and struct layout
- [uni.md](uni.md) - raw unions
- [types.md](types.md) - primitive and compound type reference
- [comptime-intrinsics.md](comptime-intrinsics.md) - reflection intrinsics
