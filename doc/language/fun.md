# `fun`: function

A function takes typed arguments, optionally returns a typed value, and
has a body of statements.

## Grammar

```mach fragment
fun NAME(args) RET { ... }              # function with return type
fun NAME(args) { ... }                  # no return type
fun NAME[T](args) RET { ... }           # generic over type parameters
fun NAME($p: T, args) RET { ... }       # comptime value parameter
fun NAME(fixed, va: ...) RET { ... }    # variadic pack parameter
```

## Examples

```mach
rec Pair[T, U] { left: T; right: U; }
var counter: i64 = 0;

pub fun add(a: i64, b: i64) i64 {
    ret a + b;
}

pub fun bump() {  # no return value
    counter = counter + 1;
}

pub fun identity[T](value: T) T {
    ret value;
}

pub fun make_pair[T, U](a: T, b: U) Pair[T, U] {
    var p: Pair[T, U];
    p.left  = a;
    p.right = b;
    ret p;
}
```

## A body with a result ends in `ret`

A function that states a result type must not be able to reach the end of its
body. Every path through the body ends in a `ret` with a value, or in a statement
control never passes. A body whose end can be reached is refused with
`ret.missing`, at its closing brace. Falling off the end never returns a value.

```mach
tag Shape: u8 { dot; line: i64; }

fun sign(n: i64) i64 {
    if (n < 0)      { ret -1; }
    or (n > 0)      { ret 1; }
    or              { ret 0; }
}

fun length(s: Shape) i64 {
    if (sel s.dot)  { ret 0; }
    or (sel s.line) { ret s.line; }  # every case of `Shape` is named
}
```

```mach fragment
fun positive(n: i64) i64 {
    if (n > 0) { ret n; }
}                                     # refused: ret.missing
```

Whether control can reach the end is decided from the shape of the statements,
never from the values they compute:

- A `ret`, a `brk` and a `cnt` are never passed, nor is a call to a `#[noreturn]`
  function, an `asm` block marked `#[noreturn]` or a `$error`.
- Control reaches the end of a block when it passes every statement in it.
- An `if` chain is passed when one of its arms is, or when it has neither a bare
  `or` nor tests that name every case of one tag. A chain of `sel` tests that names
  every case of a tag needs no bare `or`: each arm tests one place `P` with
  `sel P.c`, `!sel P.c` or a `||` of `sel` tests of `P`, and once every arm has
  failed no case is left. The place is the same spelling in every arm, a `sel`
  reads the case and changes nothing, and a tag always holds one of its declared
  cases, so one arm is always entered. A test joined to anything else by `&&`, or
  a chain over two places, names no case.
- A `for` with a condition is passed, since its condition can be false. A `for`
  with no condition is passed only when a `brk` of its own leaves it.
- A `$if` chain counts by the arm the build selects, and is passed when it selects
  none. Where the arm depends on a comptime parameter the template judges the body
  for every value: the chain is passed when one of its arms is, or when it has no
  bare `$or`.
- A `$each` is passed when each of its iterations is, so one over an empty
  sequence is passed.
- A `fin` is passed. Its block runs when the enclosing block exits and does not
  change how the block ends.

A generic body is held to the rule at each instantiation, like every other check of
it. A `test` is not a function with a result type: falling off the end of a test
passes, see [test.md](test.md). An `ext fun` has no body. The body of a `#[naked]`
function is assembly, which ends however its instructions do, so it is not held to
the rule.

## Generic type parameters

Generic functions take type parameters in brackets `[T]`. There are no
constraints, and any type may be substituted. The compiler monomorphizes per
unique type instantiation.

Call sites supply the types explicitly:

```mach fragment
val x: i64 = identity[i64](42);
val p: Pair[i64, u8] = make_pair[i64, u8](1, 2u8);
```

The same spelling with no call after it **names the instance as a value**. Its
type is the instantiated signature, so it can be stored, passed, returned, and
addressed:

```mach fragment
val f: fun(i64) i64 = identity[i64];   # the i64 instance, as a value
val p: ptr          = ?identity[i64];  # its address
ret apply(identity[i64], 42);          # passed as a callback
```

A generic itself is a template rather than code, so a bare `identity` has no
address and cannot be a value. Only an instance can.

### A body is checked at each instantiation

There are no constraints on `T`, so nothing about a type parameter is decided
before an instantiation supplies its argument. An operator, a cast, a `:~`
reinterpret, a literal beside a `T`-typed operand and a branch condition are all
resolved against the instance's concrete type, so an ordered or numeric algorithm
is writable without a comparator parameter:

```mach
fun maxof[T](a: T, b: T) T {
    if (a > b) { ret a; }
    ret b;
}

fun sum[T](p: *T, n: u64) T {
    var acc: T   = 0;  # the literal takes `T`
    var i:   u64 = 0;
    for (i < n) {
        acc = acc + p[i];
        i   = i + 1;
    }
    ret acc;
}
```

The literal takes `T` under the same rules as anywhere else. An integer literal
is never implicitly a float, so `sum[f64]` is refused as `type.mismatch`
(`expected T (that is f64), found i64`) at the call that asks for it, pointing at
`var acc: T = 0;` in the body, just as `var x: f64 = 0;` is refused. A
generic meant for floats too converts the literal, as `var acc: T = 0::T;`, which
every numeric instance accepts.

A type that genuinely does not support the operator is refused at the
instantiation that asked for it, naming that type:

```
error[operator.operand_type] `Point` has no ordering. `<`, `<=`, `>` and `>=` order integers and floats
   @ src/main.mach:12:5
12 |     maxof[Point](p, q);
   |     ^^^^^^^^^^^^^^^^^^
   @ src/main.mach:4:9 in this generic body, checked against this instance's type arguments
 4 |     if (a > b) { ret a; }
   |         -----
```

The template itself reports nothing past name resolution. It types the body so
each instance and the lowering have an expression table to read, and every type
judgement is the instance's, even one no type argument changes: an unresolved name
in a generic body is reported in the generic's own file, and `val q: i64 = "s";`
in one is reported only where an instance of it is asked for.

**A generic nothing instantiates is not checked.** `fun never_used[T](a: T) T {
ret a + a; }` compiles, because there is no type to decide `+` against and no
site to report at. The way to check a generic is to instantiate it, so a library
instantiates its own generics in its own tests.

### Instantiation ends or is refused

An instance asks for the instances its body calls, and those ask for theirs. A
call whose arguments derive from its caller's parameters without being them
(`f[*T]` or `f[[$size_of(T) + 1]u8]` from `T`, `f(n + 1)` from `n`, `f(?a)` from an
element `a` that `$each` binds over a pack) grows them, and a cycle of calls
through such an argument asks for a new instance at every step. A spread cannot grow a pack, since `va...`
must be the sole trailing argument and forwards the whole pack. A call that puts
another argument into the callee's pack beside it, as `h(x, va...)` inside
`fun h(va: ...)`, is refused as `call.spread`.

- **A cycle no comptime gate stops is refused** before any of it is expanded, as
  `generic.growing_cycle` at the growing call, naming the templates on the cycle.
  A gate is a comptime `$if` arm or an `$each`. A runtime `if` is not, since every
  instance of the caller compiles both of its branches.
- **A cycle with a gate on it runs** as far as the gate lets it. There is no step
  or count limit: `$if ($is_pointer(T)) { ret peel[$pointee_of(T)](x); }` peels any
  number of pointers. A gate that never closes runs until memory is refused, and
  under `-v` the readout shows each growing cycle as it expands, with the
  templates on it and its instance count so far.
- **Everything else is finite**: an instantiation outside a growing cycle can
  only reach the finitely many instances its arguments name.
- **A measure passed as a comptime value is not followed.** A cycle through
  `f($size_of(T))` may settle, since the size of `[n]u8` is `n`, so it is not
  refused. One that never settles runs until memory is refused.

```
error[generic.growing_cycle] `g` instantiates `f` here at an argument that grows, on a cycle of instances no comptime gate can stop (f, g), so its instances never end
```

### Where an instance's code lives

An instance is compiled into every object whose code reaches it, directly or
through other instances, and the link keeps one copy. A module's object holds
its own code and each instance that code calls, and its test object holds what
its tests reach. No object is made for instances alone.

- **Nothing in an object depends on build order.** A module lowers its own
  declarations, then each instance its code reaches, in the order its code
  reaches them.
- **Linkage.** An instance is a merged definition, hidden, so no shared library
  exports it, `#[export]` or not. Every object that holds it holds a copy, and the
  link keeps the first copy in link order. Each copy carries the instance's
  **identity** in two parts. Its source is a digest of what it was made from:
  its mangled name and the source of every module its typing reads (its
  declarations and the bodies of its generic, comptime-value and pack
  functions, the files it embeds and the same of every module it imports),
  without comments and layout. Its
  settings are the profile's float relaxations (`relax`) and the target's
  instruction set and extensions (`ext`), the two settings that change what the
  code computes or where it can run. The compiler, the optimization setting, the
  run-time checks (`checks`), debug information and paths are left out. So two static
  libraries built from the same source and settings link together whatever
  profile or compiler build made each, unless a compiler release between the two
  changed what the digest is made of, which its notes say. Such a pair is refused
  as built from different sources until both are rebuilt. Two built from different source, such as
  two versions of a dependency, are refused at link as built from different
  sources, with both inputs named, and the remedy is one version. Two built
  from the same source with a different `relax` or `ext` are refused as built
  with different settings, naming both inputs and the setting, and the remedy
  is building both with the same one. ELF, COFF and wasm linkers refuse either
  kind as a plain duplicate symbol. On Mach-O only mink refuses, since the
  format has no groups and other linkers coalesce weak definitions without a
  check. Every copy of an instance in one build is compiled the same way: a
  function's `#[extension]` admits instructions in its own inline `asm` only, so
  an instance it calls is compiled for the target's selection, or with the
  generic's own `#[extension]`, which is part of its source. A private
  declaration an instance body reaches, such as a helper or a table of the
  generic's module, is reached from another module's object as a hidden symbol
  of the same image. On a target whose objects hold no merged definitions
  (SPIR-V), an instance is a weak definition instead.
- **Build facts.** Two builds of one source can read a comptime path
  differently and still link together, as two static libraries do `$bin.name`.
  When the templates or module-level declarations of a module an instance reads,
  or of one it imports, name such a path, the instance's symbol ends in `$0x` and
  a digest of the values, so each library keeps its own copy and builds that
  agree still share one. The paths are `$bin.name`, `$bin.kind`,
  `$project.id`, the `$project` and `$mach` versions, the compiler's name and
  version, `$mach.build.mode`, `$mach.build.simd`, `$mach.build.pie`,
  `$mach.build.platform` and `$mach.source.line`. Only instances are told apart:
  a plain function such an instance calls and a `val` it loads, as it does a
  string, are one definition in the image, the one the link takes. So a generic
  returning `$bin.name` answers for its own library, and one returning
  `val NAME: str = $bin.name` answers for the first library linked.
- **What the identity does not catch.** It is no authentication. An object made
  by hand with another toolchain that copies a real identity onto other code
  merges silently with the copies it imitates when it comes first in link order.
  Mach source cannot make one: a `#[symbol]` name that collides with an instance
  is refused when its module is compiled if the instance is in the same module,
  and at link as a definition beside the copies otherwise.
- **Debugging a merged instance.** The copy that runs is the one the link kept,
  built with the settings of the library that held it. When that library was
  built under another profile, a debugger steps through code optimized, or
  described, as that library was built, not as your own objects were. To choose
  the copy, put the library whose build you want first in link order.
- **Constant time.** A `constant_time` function's code is verified only against the
  callees its own object holds. So an instance it calls is a local copy in the
  caller's object, under the same name, and the caller calls that copy. Other code
  of the same object calls that copy too.
- **Typed once, reported by every caller.** An instance is type checked once per
  build, against its generic's module and the modules declaring its type arguments,
  never against a caller, and its refusals are made and kept once. Each module whose
  own code reaches an instance with a refusal, directly or through other instances,
  reports it as its own, at its first call site by offset that leads there, with the
  body's own span as the related site. A module that reaches it through several
  call sites reports it once, so `mach check` shows a refusal once for each module
  that must change, and every file that asks for a broken instance shows it.
- **Reused across builds.** An instance is keyed by its mangled name, the text
  of its generic's module without the bodies of its plain functions and tests,
  and the same of every module its typing reads, and of every module each of
  those imports. A module's object is keyed by its own source and the
  declarations of the modules it imports, never their function bodies, and its
  record lists each instance it holds under the instance's key. The object is
  rebuilt when one of those keys changes, so changing a generic's body rebuilds
  the objects that hold an instance of it and no other. A module whose object is
  reused types none of its instances, and when nothing rebuilt imports it, it
  runs no front end. A warning an instance reports is replayed with the
  object, and the object is rebuilt when a source outside its module that a
  replayed warning points into has changed. The same holds in every profile,
  `optimize` included.

## Comptime value parameters

A parameter marked with `$name: T` must be supplied with a value the
compiler can resolve at compile time. The function body can branch on the
comptime parameter via `$if`, producing different code per call-site
instantiation.

```mach fragment
pub fun pick_op($mode: Mode, a: i64, b: i64) i64 {
    $if (mode == MODE_FAST) {
        ret a + b;
    }
    $or (mode == MODE_SAFE) {
        # extra logic here
        ret a + b;
    }
}
```

The argument is held to the parameter's type the way a runtime argument is, and a
literal takes that type: `0xFFFFFFFFFFFFFFFF` and `~0` are a `$v: u64`'s greatest
value. A value the type cannot represent is refused as `comptime.overflow` at the
argument, never truncated: `narrow(300)` against `fun narrow($n: u8)` reports
`comptime argument 300 is out of range for u8 (0..255)`. An argument that names
an enclosing comptime parameter, as `narrow(m + 200)` inside `fun wide($m: u8)`,
is held to the type at each instance of the enclosing function, where `m` has a
value. A value of another class, as a string for a `u8`, is refused as
`type.mismatch`.

A comptime parameter holds an integer, a float, a string or a function. A call
whose parameter is a record, a union, a tag, an array or a vector is refused with
`comptime.parameter_type`, whether the argument is a literal or names a constant.
Pass each part the function reads as a parameter of its own, or the whole at run
time.

### A function as a comptime argument

A comptime parameter of function type takes a function the compiler knows: one
named bare or through its module (`alias.f`), an instance of a generic function
with its type arguments written (`twice[u32]`), a module `val` holding a
function, or an enclosing comptime parameter that holds one. Each distinct
function makes its own instance, and inside it a call through the parameter is
a direct call to that function, which the optimizer may inline as any direct
call. The parameter is still a value of its type: it may be stored, passed on to
another comptime parameter, or passed at run time.

```mach
use std.runtime;

fun brighten(x: u32) u32 {
    ret x + 10;
}

fun twice[T](x: T) T {
    ret x + x;
}

fun transform($f: fun(u32) u32, dst: *u32, src: *u32, n: u64) {
    var i: u64 = 0;
    for (i < n) {
        dst[i] = f(src[i]);
        i = i + 1;
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var src: [2]u32 = [2]u32{1, 2};
    var dst: [2]u32;
    transform(brighten, ?dst[0], ?src[0], 2);
    if (dst[1] != 12) { ret 1; }
    transform(twice[u32], ?dst[0], ?src[0], 2);
    if (dst[1] != 4) { ret 2; }
    ret 0;
}
```

The function is held to the parameter's type as a runtime argument is, so a
function of another signature is refused as `type.mismatch`. A function value
known only at run time, as a `var` or a runtime parameter of function type, is
refused as `comptime.argument_not_constant`. Each instance is named after the
module path and name of its function, so a build always names it alike.

A comptime value parameter sizes types in the body of its function. Each
instance resolves the types its parameters size at its own values, so
`var xs: [N]i64;` in `fun h($N: i64)` is three elements long in `h(3)` and one in
`h(1)`. `$length_of([N]i64)` and `$size_of([N]i64)` read the same instance's
length:

```mach
use std.runtime;

fun count($N: i64) i64 {
    var xs: [N]i64;
    ret $length_of([N]i64) + $size_of([N]i64)::i64;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    if (count(3) != 27) { ret 1; }
    ret 0;
}
```

A body with such a type is judged at each instance, as a generic body is: what
it reports, it reports at the call that asked for the instance, against that
instance's values, and a function no call instantiates is not judged. A body
whose types no comptime parameter sizes is judged once, where it is written.

A comptime parameter never sizes a type in the function's own signature. One
in a parameter type or the return type is refused as `array.length_not_const`:

```mach error a comptime parameter or a pack's `.len` sizes a type only in the body of its function, never in a parameter or return type
fun first($N: i64, xs: [N]i64) i64 {
    ret xs[0];
}
```

Comptime value parameters apply to function parameters only, never to record
fields or any other context.

## Variadic packs

A function with a trailing named pack parameter (`va: ...`) accepts a
variable number of trailing arguments. The compiler monomorphizes the
function once per distinct call-site type-list. The pack is consumed by
`$each a in va` at compile time, and no runtime `va_list` is involved.

```mach
use std.print;
use std.runtime;

pub fun sum(va: ...) i64 {
    var t: i64 = 0;
    $each a in va {
        t = t + a;
    }
    ret t;
}

# leading fixed params are allowed before the pack
pub fun bias(base: i64, va: ...) i64 {
    var t: i64 = base;
    $each a in va { t = t + a; }
    ret t;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {}", sum(10i64, 20i64, 30i64), bias(1, 10i64, 20i64, 30i64));
    ret 0;
}
```

`va.len` is the element count, a comptime value in each instance. `g(va...)` forwards the whole pack to
another pack-tailed callee. See [variadics.md](variadics.md) for the full
reference.

## Tail calls

A call is always a call. A call whose result the function returns unchanged, as
in `ret f(a, b);`, is compiled as an ordinary call followed by a return, in
every profile, `optimize = true` included. A call to the function itself is not
turned into a loop and a call to another function is not turned into a jump, so
each level of recursion, mutual recursion included, takes a frame of its own and
the depth a recursion can reach is bounded by the stack. An algorithm that must
run at any depth is written as a `for` loop.

Since every frame stays on the stack, a debugger or unwinder sees each call in a
backtrace, under `debug = true` and with any `optimize` setting.

## Calling convention

A function type carries the calling convention it is called by, `mach` or
`platform`, as part of the type. A function or function type that states none
is mach's, a symbol boundary is the platform's, and `#[convention]` on a
function or on a `def` of a function type states it (see
[attributes.md](attributes.md#conventionname--calling-convention)). A function
named where a function type of the other convention is expected converts to
it, through an entry of that convention the compiler makes once per function
and convention, or through the function itself where the target places both
conventions alike for its signature.

## See also

- [ext-fun.md](ext-fun.md): body-less external functions
- [variadics.md](variadics.md): variadic pack parameter reference
- [comptime-control.md](comptime-control.md): `$if` inside function bodies, and
  the two regimes a generic body is checked under
- [operators.md](operators.md): the operator table an instance is checked against
- [expressions.md](expressions.md): function calls and generic
  instantiation
