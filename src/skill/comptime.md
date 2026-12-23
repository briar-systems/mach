# Mach comptime and generics

The compiler selects and expands code (generics, `$` parameters, packs, `$if`, `$each`) from facts it knows, then type checks each instance. It never runs user code at compile time.

## Where habits from other languages fail

- **Type arguments are always written**, on every call, literal and type. There is no inference, constraint, trait, default or generic alias (`def V[T]: *T;` is a syntax error).
- **No compile-time execution** (Zig `comptime`, C++ `constexpr`). A call is always a run-time call. A lookup table is committed as generated source held to its generator by a `test`, or built at startup into a module-private `var`.
- **`$if` / `$or (cond)` / `$or { }`**, not `#ifdef`, `$else` or `$elif` (`$else` is `syntax.expected_token`).
- **No `$assert` or `static_assert`**: write `$if (!cond) { $error("msg"); }`. At module scope `$error` is the only `$name(...)` statement (`syntax.expected_decl`).
- **A `$` parameter is named bare in the body.** Every `$name` in an expression is a root (`$mach`, `$project`, `$bin`) or an intrinsic call.
- **Variadics are compile-time packs**, not `va_list` or Go `...T`. A bare C `...` exists only on an `ext fun` (the `ffi` topic).
- **`$type_of` is not `typeof` or `decltype`**: only an operand of `==` / `!=` in a `$if` gate, never a type, value or intrinsic operand. The `$is_*` predicates are gate-only too.
- **`sizeof` is `$size_of(T)`**, and `$length_of` counts elements of a fixed array or vector, not bytes.
- **A function has type parameters or `$` value parameters, never both** (`generic.comptime_value_param`, at each call). Pass the value at run time, or split the function.

## Generics

`fun f[T, U](...)`, `rec R[T]`, `uni U[T]`, `tag G[T]: u8`. Use as `f[i64, u8](a, b)`, `R[R[u8]]`, `R[i64]{a: 1}`, `G[u8].some{7}`. `f[i64]` alone is the instance as a function value, and `?f[i64]` its address.

```mach
rec Pair[T] {
    a: T;
    b: T;
}

tag Maybe[T]: u8 {
    none;
    some: T;
}

fun larger[T](p: Pair[T]) T {
    if (p.a > p.b) { ret p.a; }
    ret p.b;
}

fun first_or[T](m: Maybe[T], d: T) T {
    if (sel m.some) { ret m.some; }
    ret d;
}

fun sum[T](p: *T, n: u64) T {
    var acc: T = 0::T;
    # wrong: var acc: T = 0;   -> type.mismatch
    var i: u64 = 0;
    for (i < n) {
        acc = acc + p[i];
        i   = i + 1;
    }
    ret acc;
}

fun total(xs: *f64) f64 {
    val p: Pair[i64] = Pair[i64]{a: 3, b: 9};
    # wrong: val p: Pair[i64] = Pair{a: 3, b: 9};   -> generic.missing_type_args
    val f: fun(Pair[i64]) i64 = larger[i64];
    # wrong: val f: fun(Pair[i64]) i64 = larger;   -> type.mismatch
    val n: i64 = f(p) + larger[i64](p);
    # wrong: val n: i64 = f(p) + larger(p);   -> generic.missing_type_args
    val k: u8 = first_or[u8](Maybe[u8].some{n::u8}, 0);
    ret sum[f64](xs, 3) + k::f64;
}
```

- **Each instance is checked on its own.** A body may use any operator, cast, field or literal on `T`, checked against each distinct set of type arguments. A refusal (`>` on a record is `operator.operand_type`) is reported at the call that asked, with the generic line as a related site. `0` is never a float, so write `0::T`.
- **A generic nothing instantiates is only name-resolved**, so a library instantiates its own generics in its tests.
- **Instances are hidden**: compiled into each object that uses them, one copy kept at link. `#[export]` on a generic, `$`-parameter or pack function is `attribute.misplaced`. Export a plain wrapper.
- **Recursion through growing type arguments** (`f[*T]` inside `f[T]`) with no comptime gate to stop it is `generic.growing_cycle`. Behind a gate there is no depth limit.
- Also refused: `generic.arity`, `generic.not_generic`.
- std's generics (`res`, `opt`, `err`, the collections, `std.derive`) follow these rules (the `std` topic).

## Comptime value parameters

`$name: T`, anywhere in the parameter list, takes a value the compiler knows. Each distinct value makes an instance and the parameter leaves the ABI. In the body it gates `$if` and sizes types.

```mach
val MODE_DOUBLE: u8 = 0;
val MODE_SQUARE: u8 = 1;

fun apply($mode: u8, n: i64) i64 {
    $if (mode == MODE_DOUBLE) { ret n + n; }
    # wrong: $if ($mode == MODE_DOUBLE) { ret n + n; }   -> comptime.path_root
    $or (mode == MODE_SQUARE) { ret n * n; }
    $or                       { $error("unknown mode"); }
}

fun zeros($N: i64) i64 {
    var xs: [N]i64;
    ret $length_of(xs)::i64;
}

fun brighten(x: u32) u32 { ret x + 10; }

fun transform($f: fun(u32) u32, p: *u32) {
    @p = f(@p);
}

fun demo(p: *u32, k: u8) i64 {
    transform(brighten, p);
    # wrong: var g: fun(u32) u32 = brighten; transform(g, p);   -> comptime.argument_not_constant
    ret apply(MODE_DOUBLE, 7) + apply(MODE_SQUARE, 7) + zeros(3);
    # wrong: ret apply(k, 7);   -> comptime.argument_not_constant
}
```

- **Accepted arguments**: a literal, a `val` constant (bare or `alias.CONST`), an enclosing `$` parameter, and for a function type a named function (`f`, `alias.f`, `twice[u32]`, a `val` holding one). Calling through a function parameter is a direct call.
- **Every arm of a `$if` on a `$` parameter is type checked**, and only the selected one emitted.
- It sizes types in the body only: in a parameter or return type it is `array.length_not_const`.

| Refusal | Cause |
|---|---|
| `comptime.overflow` | the argument does not fit the parameter's type (never truncated) |
| `comptime.parameter_type` | record, union, tag, array or vector `$` parameter. Pass the parts separately |
| `address.comptime_param` | `?mode`: no storage |
| `comptime.param_fn_value` | the function used as a value. It is a template, only callable |

## Variadic packs and `$type_of` dispatch

`va: ...` is the last parameter, after any fixed and `$` parameters. Each distinct list of argument types (times type arguments) is one instance. Elements are read only with `$each a in va`, once per element at its own type.

```mach
use std.types.string.str;

fun weigh(va: ...) i64 {
    var n: i64 = 0;
    $each a in va {
        $if ($type_of(a) == str) { n = n + 100; }
        $or ($type_of(a) == i64) { n = n + a; }
        $or ($is_integer(a))     { n = n + a::i64; }
        $or                      { $error("weigh: unsupported argument type"); }
    }
    ret n;
    # wrong: ret va[0];   -> index.not_indexable
}

fun forward(va: ...) i64 {
    $if (va.len == 0) { ret 0; }
    $or {
        var copy: [va.len]u8;
        # wrong: var copy: $type_of(va) = va;   -> comptime.type_constructor
        ret weigh(va...);
        # wrong: ret weigh(va);   -> pack.spread
    }
}

fun is_rec[T](x: T) u1 {
    $if ($type_of(x) == T && $is_record(T)) { ret 1; }
    ret 0;
    # wrong: ret $is_record(T);   -> comptime.gate_only
}

fun demo() i64 {
    val s: str = "hi";
    ret forward(s, 5, 2u8) + forward() + is_rec[u8](1)::i64;
}
```

- `va.len` is a comptime `u64`: it gates `$if` and sizes types in the body only.
- `va...` forwards the whole pack, as the last argument, to a pack-tailed callee. Leading arguments fill its fixed parameters.
- `$each` copies share the enclosing variables, so a cursor threads through them. An empty pack expands to nothing.
- `std.print.printlnf`, `std.format.format` and `str_join` are packs. The print and format ones render integers, floats, `str` and `ptr`, and refuse a `^` argument.
- **Only the arm a `$type_of` gate selects is type checked**, so it needs no cast, though names resolve in every arm. A shared fallback arm is checked for each type it serves. End an exhaustive chain with `$or { $error(...); }`.
- The right operand is a type name or `module.Name` (`comptime.type_operand`).
- To dispatch by class, a predicate takes the element itself (`$is_integer(a)`) or a type parameter (`$is_integer(T)`), never `$type_of(a)`.

| Refusal | Cause |
|---|---|
| `pack.not_last` | a parameter after the pack |
| `pack.comptime` | `$va: ...` |
| `pack.member` | a member other than `.len` |
| `pack.spread` | the pack passed bare, or one element spread |
| `call.spread` | spread into a callee with no pack, or with arguments after it or beside it in the pack |
| `pack.bodyless` | a pack on an `ext fun` |
| `gate.runtime_value` | `$if (va == ...)`: gate on `va.len` |
| `type.mismatch` | a pack function taken as a function pointer |

## `$if` / `$or`

```mach
use std.types.string.str;

$if ($mach.build.sys == $mach.sys.linux) {
    val PLATFORM: str = "linux";
}
$or ($mach.build.sys == $mach.sys.windows) {
    val PLATFORM: str = "windows";
}
$or {
    $error("unsupported system");
}

# ext is asked only after its architecture
$if ($mach.build.arch == $mach.arch.aarch64 && $mach.build.ext.sha2 == 1) {
    val FAST_SHA: u1 = 1;
}
$or {
    val FAST_SHA: u1 = 0;
}

rec Header {
    magic: u32;
    size:  u32;
}

$if ($size_of(Header) != 8) { $error("Header must be 8 bytes"); }

val NAME:     [_]u8 = "mach";
val GREETING: str   = "hi";
val N:        u64   = $length_of(NAME);
# wrong: val N: u64 = $length_of(GREETING);   -> comptime.length_of

fun seven() i64 { ret 7; }

val SEVEN: i64 = 7;
# wrong: val SEVEN: i64 = seven();   -> global.init_not_constant

fun header_bytes() u64 {
    $if ($size_of(Header) != 8) { $error("Header must be 8 bytes"); }
    # wrong: $assert($size_of(Header) == 8, "Header must be 8 bytes");   -> comptime.path_root
    ret $size_of(Header);
}
```

**The gate** is a `u1` made of comptime reads, `val` constants (any module or order), `$` parameters and intrinsics.

- A constant typed through a `def` (std's `bool`) reads as the integer the chain ends at.
- `&&` and `||` short-circuit.
- Arithmetic wraps at its operands' type (`val Z: u8 = 255` makes `Z + 1` 0, so widen first), and comparisons are of true values across signedness. Untyped literals alone are exact, up to 128 bits (`comptime.overflow`).
- A name means the binding it resolves to: a local `val N: i64 = k;` shadows a constant `N` and has no comptime value (`array.length_not_const`).

| Gate on | Decided | Arms type checked |
|---|---|---|
| a build fact or constant | once | the taken arm. Others are not even resolved |
| a `$` value parameter | per call site | **every** arm, the selected one emitted |
| `$type_of`, a predicate or type comparison | per instance | the selected arm, names resolve in all |

So per-target `use`s and calls go in build-fact arms. A name declared only in an untaken arm and used elsewhere is reported with the condition that left it out.

**At module scope** a chain in which any arm declares something (`val`, `fun`, `use`, ...) is decided while modules load, before types exist: it may read build facts and constants, and a type question (`$size_of`, `$type_id`, `$is_*`, ...) is `gate.type_question`, even through a constant. A chain that only `$error`s may ask anything, so a size assertion stands alone. In a function body any gate may.

| Refusal | Cause |
|---|---|
| `gate.runtime_value` | reads a parameter, local or `var` |
| `gate.not_constant` | no compile-time value otherwise, such as a call |
| `gate.not_u1` | a wider integer or float. Write `K != 0` |
| `gate.const_not_integer` | a constant whose `def` chain ends outside the integers |
| `gate.cycle` | declaring gates and their constants depend on each other |

## `$error`

`$error("msg")` (a literal or `val` string) fails the build with `comptime.user_error` when reached. In an untaken arm it never fires.

- **At module scope** it refuses the module: only that module's firing `$error`s are reported, and its importers report nothing. For a dependency the report is at your import.
- **In a function body**, unconditionally or in a taken build-fact arm, it fires once, called or not.
- **In an arm decided per instance** it fires for each instance selecting it, at the call that asked.
- In a generic nothing instantiates it never fires. Ungated in a `$`-parameter or pack function it fires even with no call.

## `$each`

Copies its block once per element of a comptime sequence, each copy checked at its element's type. Function bodies only. Nothing loops at run time.

| Form | One copy per |
|---|---|
| `$each a in va { }` | pack argument |
| `$each f in $fields(T) { }` | field of a record (see the `intrinsics` reference) |
| `$each c in $cases(T) { }` | case of a tag, in declaration order |
| `$each x in ARR { }` | element of an array `val` |

```mach
rec Rule {
    code:  i64;
    scale: i64;
}

val RULES: [2]Rule = [2]Rule{Rule{code: 1, scale: 10}, Rule{code: 2}};

fun total() i64 {
    var t: i64 = 0;
    $each r in RULES {
        $if (r.code == 2) { t = t + 1000; }
        $or               { t = t + r.scale; }
    }
    ret t;
}
```

`ARR` is a `val` of type `[N]E` with an array literal, local or imported, `E` a scalar or record. `x` is a constant: `x.field` reads a record element, `$if` can test it, and `?x` is `address.temporary`. A loop variable shadows outer names.

| Refusal | Cause |
|---|---|
| `each.mutable` | the array is a `var` |
| `each.element_type` | array elements |
| `each.initializer` | not initialized by a full array literal |
| `each.sequence` | not one of the four forms |
| `fin.each` | a `fin` directly in the body. Wrap it: `{ fin { ... } }` |

## Comptime reads

`$mach` (compiler, build target, owning project, source position), `$project` (root project, target strings) and `$bin` (artifact) are constants, usable in gates and as run-time values. An unknown path or tag is an error, never 0. See the `facts` reference for all of them.

In a dependency `$project.version` is the consumer's, so a library reports its own with `$mach.project.version`. No manifest key adds a read: project configuration is ordinary `val`s.

## Intrinsics

`$size_of`, `$align_of`, `$length_of`, `$offset_of`, `$type_of`, `$type_name`, `$type_id`, `$pointee_of`, `$discriminant_of`, `$is_record`, `$is_union`, `$is_tag`, `$is_pointer`, `$is_integer`, `$is_float`, `$is_secret`, `$holds_secret`, `$fields`, `$cases`, `$zeroize`, `$error`. The set is closed. See the `intrinsics` reference for operands, `^` handling and record and tag reflection.

## `#[embed]`

`#[embed("path")]` on a `val` of `[_]u8` or `[N]u8` makes a file its read-only initializer. The path is relative to the declaring file (absolute as written) and stays inside the project. `[_]u8` takes the file's length (`$length_of`), `[N]u8` requires it. `{artifact.<id>.out}` in the path embeds a required artifact's output, aligned to its format word.

```mach fragment
#[embed("assets/logo.qoi")]
val LOGO: [_]u8;
```

| Refusal | Cause |
|---|---|
| `embed.initializer` | an initializer beside `embed` |
| `embed.type` | element type not `u8` |
| `embed.size` | `[N]u8` differs from the file |
| `embed.target` | not on a `val` |
| `embed.escapes_root` | the path or link target leaves the project, or a directory on the way is a symlink |
| `embed.unreadable` | missing or unreadable file |
