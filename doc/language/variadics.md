# Variadic packs

A **variadic pack** (`va: ...`) is a trailing function parameter that collects
a variable number of call-site arguments into a compile-time sequence. The
compiler monomorphizes the function once per distinct argument type-list, and
the pack has no runtime representation.

A pack is unrelated to the C-variadic signature, which shares only the
spelling. A pack is a *named* parameter (`va: ...`) on a mach function. The
C-variadic form is a *bare* trailing `...` and may be declared only on an
`ext fun`, where it describes a foreign callee's ABI. See
[ext-fun.md](ext-fun.md#c-variadic-imports).

## Declaring a pack parameter

A pack parameter is written as a named parameter whose type is `...`:

```mach fragment
fun name(va: ...) RetType { ... }
fun name(fixed: T, va: ...) RetType { ... }   # leading fixed params are allowed
```

A pack is already unrolled at compile time, so its name takes no `$`: `$va: ...`
is refused at the `$` with `pack.comptime`.

The pack parameter must be last. A parameter written after it is refused with
`pack.not_last`, and `...` anywhere else a type is expected is refused with
`syntax.expected_type`. Any number of fixed (typed) parameters may
precede it, comptime `$` parameters among them. A call fills the fixed
parameters in order and the pack takes every argument after them, so each
instance is keyed by its comptime values and its pack's element types together:

```mach
use std.print;
use std.runtime;

fun scaled($K: i64, va: ...) i64 {
    var t: i64 = 0;
    $each a in va { t = t + a::i64 * K; }
    ret t;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {}", scaled(10, 1, 2), scaled(3));  # 30 0
    ret 0;
}
```

## Iterating with `$each`

`$each a in va` unrolls the body once per element, with `a` bound to the
element and re-typed to that element's concrete type per instantiation.
This is the only way to consume a pack's elements. A pack cannot be indexed,
and its only member is `.len`, so any other member is refused with
`pack.member`.

```mach
use std.print;
use std.runtime;

fun sum(va: ...) i64 {
    var t: i64 = 0;
    $each a in va {
        t = t + a;
    }
    ret t;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {} {}",
        sum(1, 2, 3),  # 6
        sum(10, 20),   # 30
        sum());        # 0, an empty pack, so the body never runs
    ret 0;
}
```

Because each element has its own concrete type at monomorphization, the body
can handle heterogeneous packs. The `$each` body is checked once per element of
each instance, as part of checking the program, so `mach check` reports a body
that does not type for some element. The error points at the call that asked for
the instance, with the body line as the related site, labelled `in this body,
checked against this instance's pack element types`:

```mach
use std.print;
use std.runtime;

fun sumc(va: ...) i64 {
    var t: i64 = 0;
    $each a in va {
        t = t + a::i64;  # cast each element's concrete type to i64
    }
    ret t;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{}", sumc(1000, 50::i32, 7::u8, 200::i16));  # 1257
    ret 0;
}
```

A `$each` body is a normal statement block. It may nest arbitrarily, call
functions, read outer-scope runtime variables, and write them back. Runtime
variables in the enclosing scope (e.g. a cursor) thread across all unrolled
iterations, and each iteration reads where the previous one left off.

## `va.len`: element count

`va.len` is a `u64` comptime value: the instance's element count. Like a
comptime parameter, it has its value in each instance, so it may size an array
type and decide a `$if` gate in the function's body, and each instance is
judged against its own count. It never sizes a type in the function's own
signature (`array.length_not_const`).

```mach
use std.print;
use std.runtime;

fun count(va: ...) i64 {
    ret va.len::i64;
}

fun ends(va: ...) u64 {
    $if (va.len == 0) { ret 0; }
    $or {
        var xs: [va.len]u64;
        var i:  u64 = 0;
        $each a in va {
            xs[i] = a::u64;
            i     = i + 1;
        }
        ret xs[0] + xs[va.len - 1];
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {}", count(1, 2, 3), count());       # 3 0
    print.printlnf("{} {}", ends(1u8, 5u8, 2u32), ends());  # 3 0
    ret 0;
}
```

## `va...`: forwarding a whole pack

Inside a pack instance, `g(va...)` forwards the whole pack to another
pack-tailed function, which is monomorphized for the forwarded type-list.

```mach
use std.print;
use std.runtime;

fun sum(va: ...) i64 {
    var t: i64 = 0;
    $each a in va { t = t + a; }
    ret t;
}

fun outer(va: ...) i64 {
    ret sum(va...);
}

fun fwdpre(base: i64, va: ...) i64 {
    ret base + sum(va...);
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {}",
        outer(1, 2, 3),         # forwards (1, 2, 3) to sum, 6
        fwdpre(100, 1, 2, 3));  # 106
    ret 0;
}
```

Leading fixed arguments may precede the spread at the call site:

```mach fragment
fun outer2(va: ...) i64 { ret fwdpre(100, va...); }
```

`va...` is valid **only as the sole trailing argument of a pack-tailed
callee**. The compiler rejects:
- Spreading into a callee with no pack parameter (`call.spread`).
- Spreading when other arguments follow the spread (`call.spread`).
- Spreading only part of a pack, or spreading anything that is not a pack,
  such as one `$each` element (`pack.spread`). Partial forward is not
  supported.
- Passing the pack bare, as `g(va)`, instead of spreading it (`pack.spread`).

## Monomorphization and ABI

A pack-tailed function is compiled once per distinct argument type-list. Call
sites that pass the same type-list share one instance. Different arities, or
the same arity with different types, produce separate instances:

```mach fragment
sumc(1, 2, 3)          # instance: (i64, i64, i64)
sumc(10, 20)           # instance: (i64, i64)
sumc(30, 40)           # the same instance as sumc(10, 20)
sumc(5::u8, 1::u32)    # instance: (u8, u32)
```

A pack tail composes with generic parameters. The instance key is then the
**product** of the type arguments and the element type-list, so `sink[u32](x)`
and `sink[^u32](x)` over the same elements are two instances with two bodies,
each typed and lowered against its own type arguments:

```mach fragment
fun sink[T](t: T, va: ...) u32 { ... }

sink[u32](p, 1u32)         # p: u32, instance: [u32] over (u32)
sink[u64](q, 1u32)         # q: u64, instance: [u64] over (u32)
sink[u32](p, 1u32, 2u64)   # instance: [u32] over (u32, u64)
sink[^u32](k, 1u32)        # k: ^u32, instance: [^u32] over (u32)
```

The instance's typing covers the **whole body**, not just the `$each`. A `val` /
`var` declared around the unroll and named inside it carries the instance type,
so it is gated, checked, and folded exactly as if the concrete type had been
written out:

```mach
fun mk[T](seed: T, va: ...) T {
    var out: T = seed;  # `Box` at mk[Box], not the bare `T`
    $each a in va { ret out; }
    ret out;
}
```

Because a pack-tailed function has no single entry point, it is **not a
stable-ABI symbol**. A pack cannot appear on an `ext fun` (`pack.bodyless`).
A body-less plain `fun` with a pack is refused for want of its body, as any
other is (`fun.bodyless`). A pack-tailed function cannot be taken as a
function pointer value, since its type `fun(...) R` matches no function
pointer type. It is source-level only.

A `^` secret may be passed to a pack, as may a pointer to secret storage. A
pack instance is typed per call site, so its body is gated on the secret
element as any function's is. A pack that formats decides for itself: `std.format`
and `std.print` render no `^` type and refuse a `^` argument at the call. See
[secrecy.md](secrecy.md).

## Cross-module packs

Pack-tailed functions may call functions in other modules from inside the
`$each` body. The compiler types the body per element of each instance against
the full module set.

```mach fragment
fun sumdbl(va: ...) i64 {
    var t: i64 = 0;
    $each a in va {
        t = t + helper.dbl(a);   # helper.dbl resolved per element type
    }
    ret t;
}
```

## Real-world example: format

The standard library's `vformat` is a pack-tailed function. Each `$each`
iteration handles one format argument in order, with `$type_of` dispatch
selecting the right writer per element type. A reduced version of the same
shape, answering `res[usize, FormatError]` the way std's does:

```mach
use std.print;
use std.runtime;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.str;

tag FormatError: u8 { few_holes; }

fun write_byte(b: u8) {
    var one: [2]u8 = [2]u8{b, 0};
    print.print(?one[0]);
}

fun write_str(s: str) {
    print.print(s);
}

fun write_i64(n: i64) {
    print.printf("{}", n);
}

fun vformat(fmt: str, va: ...) res[usize, FormatError] {
    var i: usize = 0;
    $each arg in va {
        for (fmt[i] != 0 && fmt[i] != '{') {
            write_byte(fmt[i]);
            i = i + 1;
        }
        if (fmt[i] != '{') { ret res[usize, FormatError].err{FormatError.few_holes{}}; }
        i = i + 2;
        $if ($type_of(arg) == str) { write_str(arg); }
        $or ($type_of(arg) == i64) { write_i64(arg); }
        $or                        { $error("no writer for this argument type"); }
    }
    for (fmt[i] != 0) {
        write_byte(fmt[i]);
        i = i + 1;
    }
    ret res[usize, FormatError].ok{i};
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val hi:            str                     = "hi";
    val res_formatted: res[usize, FormatError] = vformat("n={} s={}\n", 7, hi);
    if (sel res_formatted.err) { ret 1; }
    ret 0;
}
```

The runtime format cursor `i` threads across all unrolled iterations, and the
arg sequence is consumed entirely at compile time.

## See also

- [fun.md](fun.md): function declarations, generic and comptime parameters
- [comptime-intrinsics.md](comptime-intrinsics.md): `$type_of`, `$fields`, `$each`
- [comptime-control.md](comptime-control.md): `$if` / `$or` used inside pack bodies
- [ext-fun.md](ext-fun.md#c-variadic-imports): the C-variadic signature, the unrelated `ext`-only form
