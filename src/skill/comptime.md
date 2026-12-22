# Mach comptime and generics

Generics, comptime value parameters, variadic packs and the `$` channel all work the same way. The compiler selects and expands code from facts it knows, then type checks each instance it makes. It never runs user code at compile time.

## Where habits from other languages fail

**Type arguments are always written.** There is no inference from arguments (Rust, C++, Go), no constraint, trait or concept, and no default. Every call, literal and type names its arguments.

```mach
rec Pair[T] {
    a: T;
    b: T;
}

fun larger[T](p: Pair[T]) T {
    if (p.a > p.b) { ret p.a; }
    ret p.b;
}

fun pick() i64 {
    val p: Pair[i64] = Pair[i64]{a: 3, b: 9};
    # wrong: val p: Pair[i64] = Pair{a: 3, b: 9};   -> generic.missing_type_args
    val f: fun(Pair[i64]) i64 = larger[i64];
    # wrong: val f: fun(Pair[i64]) i64 = larger;   -> type.mismatch
    ret f(p) + larger[i64](p);
    # wrong: ret f(p) + larger(p);   -> generic.missing_type_args
}
```

**Nothing runs at compile time (Zig `comptime`, C++ `constexpr`).** A call is always a run-time call. A module `val` whose initializer calls a function is refused. A lookup table is either committed as generated source and held to its generator by a `test`, or built at startup into a module-private `var`.

```mach
fun seven() i64 { ret 7; }

val SEVEN: i64 = 7;
# wrong: val SEVEN: i64 = seven();   -> global.init_not_constant
```

**Conditional compilation is `$if` / `$or`, not `#ifdef` or `$else`.** `$or (cond)` chains, a bare `$or { }` is the fallback. `$else` and `$elif` do not exist (`$else` is a syntax error, `syntax.expected_token`). There is no `$assert` or `static_assert`: write `$if (!cond) { $error("msg"); }`. `$assert(...)` is refused in a body, and at module scope as every `$name(...)` statement but `$error` is (`syntax.expected_decl`).

```mach
rec Header {
    magic: u32;
    size:  u32;
}

$if ($size_of(Header) != 8) { $error("Header must be 8 bytes"); }

fun header_bytes() u64 {
    $if ($size_of(Header) != 8) { $error("Header must be 8 bytes"); }
    # wrong: $assert($size_of(Header) == 8, "Header must be 8 bytes");   -> comptime.path_root
    ret $size_of(Header);
}
```

**A comptime parameter is named bare in the body.** `$` marks it in the parameter list only. Every `$name` in an expression must start at a root (`$mach`, `$project`, `$bin`) or be an intrinsic call.

```mach
fun apply($mode: u8, n: i64) i64 {
    $if (mode == 0) { ret n + n; }
    # wrong: $if ($mode == 0) { ret n + n; }   -> comptime.path_root
    $or             { ret n * n; }
}

fun demo() i64 {
    ret apply(0, 3) + apply(1, 3);
}
```

**Variadics are compile-time packs, not `va_list` (C, Go `...T`).** A named trailing `va: ...` is unrolled with `$each`, once per argument at that argument's own type. It cannot be indexed, its `.len` is a comptime value in each instance (it sizes an array and decides a `$if` in the body), and it is passed on only as `va...`. A bare C `...` exists only on an `ext fun` (see `mach skill ffi`).

```mach
fun sum(va: ...) i64 {
    var t: i64 = 0;
    $each a in va { t = t + a::i64; }
    # wrong: t = va[0];   -> index.not_indexable
    ret t;
}

fun forward(va: ...) i64 {
    ret sum(va...);
    # wrong: ret sum(va);   -> pack.spread
}

fun demo() i64 {
    ret forward(1, 2u8, 3i32);
}
```

**`$type_of` is not `typeof` or `decltype`.** It is only an operand of `==` / `!=` in a `$if` gate. It is never a type, never a value, and never the operand of another intrinsic. The type predicates (`$is_record` and friends) are gate-only too.

```mach
fun width(va: ...) u64 {
    var n: u64 = 0;
    $each a in va {
        $if ($type_of(a) == u8) { n = n + 1; }
        $or                     { n = n + 8; }
        # wrong: var copy: $type_of(a) = a;   -> comptime.type_constructor
    }
    ret n;
}

fun is_rec[T]() u1 {
    $if ($is_record(T)) { ret 1; }
    # wrong: ret $is_record(T);   -> comptime.gate_only
    ret 0;
}

fun demo() u64 {
    ret width(1u8, 2i64) + is_rec[u8]()::u64;
}
```

**`sizeof` is `$size_of(T)`, and `$length_of` counts elements, not bytes.** Both take a type or a binding (meaning its type). `$length_of` answers only for a fixed array or a vector, so a `str` (a pointer) is refused.

```mach
use std.types.string.str;

val NAME:     [_]u8 = "mach";
val GREETING: str   = "hi";
val N:        u64   = $length_of(NAME);
# wrong: val N: u64 = $length_of(GREETING);   -> comptime.length_of
```

**A function has type parameters or comptime value parameters, never both.** `fun f[T]($n: u8, x: T)` is refused at each call with `generic.comptime_value_param`. Pass the value as an ordinary argument, or split the function.

## Generics

| Form | Spelling |
|---|---|
| Generic declaration | `fun f[T, U](...)`, `rec R[T] { }`, `uni U[T] { }`, `tag G[T]: u8 { }` |
| Call | `f[i64, u8](a, b)` |
| Type | `R[i64]`, `res[i64, MyErr]`, nested `R[R[u8]]` |
| Literal | `R[i64]{a: 1}`, `G[u8].some{7}` |
| Instance as a value | `f[i64]` (type `fun(...)` of the instance), its address `?f[i64]` |

`def` takes no type parameters (`def V[T]: *T;` is a syntax error). There is no generic alias.

```mach
use std.print;
use std.runtime;

tag Maybe[T]: u8 {
    none;
    some: T;
}

uni Bits[T] {
    value: T;
    raw:   [8]u8;
}

fun first_or[T](m: Maybe[T], d: T) T {
    if (sel m.some) { ret m.some; }
    ret d;
}

fun sum[T](p: *T, n: u64) T {
    var acc: T   = 0::T;
    var i:   u64 = 0;
    for (i < n) {
        acc = acc + p[i];
        i   = i + 1;
    }
    ret acc;
}

fun apply(f: fun(Maybe[u8], u8) u8, m: Maybe[u8]) u8 {
    ret f(m, 0);
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val m:  Maybe[u8] = Maybe[u8].some{7};
    val xs: [3]f64    = [3]f64{1.5, 2.5, 3.0};
    var b:  Bits[u64];
    b.value = 1;
    print.printlnf("{} {} {} {}", first_or[u8](m, 0), apply(first_or[u8], m), sum[f64](?xs[0], 3), b.raw[0]);
    ret 0;
}
```

**Each instance is checked on its own.** With no constraints, a body may use any operator, cast, field or literal on `T`, and each distinct set of type arguments is a separate instance, type checked once against its concrete types. A refusal is reported at the call that asked for the instance, with the line in the generic body as a related site (`in this generic body, checked against this instance's type arguments`).

- `var acc: T = 0;` is refused for `sum[f64]` (`type.mismatch`, `expected T (that is f64), found i64`) since an integer literal is never a float. Write `0::T`, which every numeric instance accepts.
- `maxof[Point]` with `a > b` in the body is refused as `operator.operand_type` at the call.
- **A generic nothing instantiates is not type checked**, only name-resolved. A library instantiates its own generics in its own tests.

**Instances are compiled where used and hidden.** An instance's code goes into every object that reaches it and the link keeps one copy. No instance is exported from a shared library: `#[export]` on a generic, comptime-parameter or pack function is refused (`attribute.misplaced`). Export a non-generic `#[export]` wrapper that calls the instance.

**Recursion through growing type arguments.** A call that instantiates at an argument derived from its own (`f[*T]` inside `f[T]`) on a cycle no comptime gate stops is refused as `generic.growing_cycle`. Behind a `$if` gate it runs as far as the gate allows, with no depth limit:

```mach
fun peel[T](x: T) i64 {
    $if ($is_pointer(T)) { ret 1 + peel[$pointee_of(T)](@x); }
    $or                  { ret 0; }
}

fun depth() i64 {
    val a:  i64   = 5;
    val pa: *i64  = ?a;
    val pp: **i64 = ?pa;
    ret peel[**i64](pp);
}
```

| Refusal | Meaning |
|---|---|
| `generic.missing_type_args` | a generic function, type or literal used without `[...]` |
| `generic.arity` | wrong number of type arguments |
| `generic.not_generic` | `[...]` on a declaration with no type parameters |
| `generic.comptime_value_param` | a generic function with a `$` parameter |
| `generic.growing_cycle` | an ungated cycle of ever-growing instances |

std's generics (`res[T, E]`, `opt[T]`, `err[E]`, the collections, `std.derive`) follow the same rules: see `mach skill std`.

## Comptime value parameters

`$name: T` in a parameter list takes an argument the compiler knows: a literal, a `val` constant (also from another module, bare or `alias.CONST`), a named function for a parameter of function type, or an enclosing comptime parameter. Each distinct value makes its own instance, the parameter is stripped from the ABI, and it may sit anywhere among runtime parameters. In the body it is named bare, gates `$if`, and sizes types.

```mach
val MODE_DOUBLE: u8 = 0;
val MODE_SQUARE: u8 = 1;

fun apply($mode: u8, n: i64) i64 {
    $if (mode == MODE_DOUBLE) { ret n + n; }
    $or (mode == MODE_SQUARE) { ret n * n; }
    $or                       { $error("unknown mode"); }
}

fun zeros($N: i64) i64 {
    var xs: [N]i64;
    ret $length_of(xs)::i64;
}

fun demo() i64 {
    ret apply(MODE_DOUBLE, 7) + apply(MODE_SQUARE, 7) + zeros(3);
}
```

- **Every arm of a `$if` gated on a comptime parameter is resolved and type checked**, since each call selects its own arm. Only the selected arm is emitted. A `$error` in an arm fires once per instance that selects it, reported at the call.
- A comptime parameter sizes types only in the body. In a parameter or return type it is refused (`array.length_not_const`).
- An argument out of the parameter's range is refused, never truncated (`comptime.overflow`, `comptime argument 300 is out of range for u8 (0..255)`).
- **A `$` parameter of function type takes a function the compiler knows**: one named bare or as `alias.f`, an instance of a generic one with its type arguments written (`twice[u32]`), a module `val` holding one, or an enclosing `$` parameter. Each distinct function makes its own instance, and a call through the parameter is a direct call, which the optimizer may inline. A function value known only at run time is refused (`comptime.argument_not_constant`).

```mach
fun brighten(x: u32) u32 { ret x + 10; }

fun transform($f: fun(u32) u32, dst: *u32, src: *u32, n: u64) {
    var i: u64 = 0;
    for (i < n) {
        dst[i] = f(src[i]);
        i = i + 1;
    }
}

fun run(dst: *u32, src: *u32, n: u64) {
    transform(brighten, dst, src, n);
    # wrong: var g: fun(u32) u32 = brighten; transform(g, dst, src, n);   -> comptime.argument_not_constant
}
```

| Refusal | Meaning |
|---|---|
| `comptime.argument_not_constant` | a run-time value passed to a `$` parameter |
| `comptime.parameter_type` | a `$` parameter of record, union, tag, array or vector type. Pass each part as a parameter of its own |
| `address.comptime_param` | `?mode`: a comptime parameter has no storage |
| `comptime.param_fn_value` | the function used as a value. It is a template and can only be called |
| `comptime.overflow` | the argument does not fit the parameter's type |

## Variadic packs

`va: ...` is the last parameter. The function is monomorphized once per distinct argument type list (and, with type parameters too, per type arguments times type list). Calls with the same type list share an instance.

| Form | Meaning |
|---|---|
| `fun f(fixed: T, va: ...) R` | any number of fixed parameters, comptime `$` ones included, then the pack, which takes every argument after them |
| `$each a in va { }` | one copy of the block per element, `a` at that element's type |
| `va.len` | the element count, a `u64` comptime value in each instance: `[va.len]T` and `$if (va.len == 0)` work in the body |
| `g(va...)` | forward the whole pack, as the sole trailing argument, to a pack-tailed callee. Leading arguments fill the callee's fixed parameters: `h(1, va...)` into `fun h(x: i64, va: ...)` |

`$each` copies share the enclosing run-time variables, so a cursor threads through every copy, each one reading where the previous left off. An empty pack makes `$each` expand to nothing. `std.print.printlnf`, `std.format.format` and `std.types.string.str_join` are pack functions. The print and format ones render integers, floats, `str` and `ptr`, and refuse a `^` argument.

| Refusal | Meaning |
|---|---|
| `pack.not_last` | a parameter after the pack |
| `pack.comptime` | `$va: ...`. A pack is already comptime and takes no `$` |
| `pack.member` | a member other than `.len` |
| `pack.spread` | `g(va)` instead of `g(va...)`, or spreading a single element |
| `call.spread` | spreading into a callee with no pack, with arguments after the spread, or with an argument that would land in the callee's pack beside it |
| `pack.bodyless` | a pack on an `ext fun`. A pack function has no single symbol |
| `index.not_indexable` | `va[i]`. Read elements with `$each` |
| `gate.runtime_value` | `$if (va == ...)`. A gate reads `va.len`, never the pack itself |
| `array.length_not_const` | `[va.len]u8` in a parameter or return type. `va.len` sizes types only in the body |
| `type.mismatch` | taking a pack function as a function pointer (its type is `fun(...) R`) |

## `$type_of` dispatch

A `$if` chain on `$type_of(x) == T` selects per instance. **Only the selected arm is type checked**, so each arm uses the value at its own concrete type with no cast. Names are still resolved in every arm, so a misspelled name is reported even in an arm nothing selects. An arm that serves several types, such as the bare `$or` fallback, is checked against each of them and needs its casts. End an exhaustive chain with `$or { $error("..."); }` to refuse an unhandled type at compile time.

```mach
use std.print;
use std.runtime;
use std.types.string.str;

fun describe(va: ...) i64 {
    var n: i64 = 0;
    $each a in va {
        $if ($type_of(a) == str) { print.println(a); }
        $or ($type_of(a) == i64) { n = n + a; }
        $or ($type_of(a) == u8)  { n = n + a::i64; }
        $or                      { $error("describe: unsupported argument type"); }
    }
    ret n;
}

fun same[T](x: T) i64 {
    $if ($type_of(x) == T) { ret 1; }
    $or                    { ret 0; }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val s: str = "hi";
    print.printlnf("{} {}", describe(s, 5, 2u8), same[u16](1));
    ret 0;
}
```

- The right operand is a bare type name or `module.Name` (`comptime.type_operand` otherwise). `$type_of(x) == T` against a generic parameter compares the instance's types.
- Dispatch by class (any integer, any float) is not available on a pack element: `$is_integer(a)` is refused (`name.not_type`), and so is `$is_integer($type_of(a))`. List the concrete types, as std's formatter does, or cast in a shared fallback arm.
- Inside a generic, gate on the type parameter itself: `$if ($is_integer(T))`.

## The comptime channel

Every comptime read is rooted. All are constants, folded wherever they appear, and usable as run-time values (`val IS_LINUX: u1 = $mach.build.sys == $mach.sys.linux;`). An unknown path or tag is an error, never a silent 0.

| Read | Value |
|---|---|
| `$mach.build.sys` | compare with `$mach.sys.` `linux` `darwin` `windows` `freestanding` `uefi` `wasi` `vulkan` `opencl` |
| `$mach.build.arch` | compare with `$mach.arch.` `x86_64` `x86` `aarch64` `arm64e` `arm64ec` `riscv64` `riscv32` `riscv64e` `riscv32e` `wasm32` `wasm64` `spirv` |
| `$mach.build.abi` | compare with `$mach.abi.` `sysv64` `win64` `sysv32` `aapcs64` `darwinpcs` `aapcs64win` `arm64ec` `ilp32` `ilp32f` `ilp32d` `ilp32e` `lp64` `lp64f` `lp64d` `basic` `shader` `kernel` |
| `$mach.build.mode` | `$mach.mode.release` when the build optimizes, `$mach.mode.debug` when not. Says nothing about run-time checks |
| `$mach.build.simd` | `$mach.simd.require` when the profile's `simd` refuses scalar expansion, `$mach.simd.scalarize` when not |
| `$mach.build.pointer_width` | bytes in a pointer (8 on 64-bit, 4 on `wasm32` and `riscv32`) |
| `$mach.build.pie` | 1 when position independent |
| `$mach.build.platform` | the target's platform tag as a string, `""` when unset |
| `$mach.build.ext.<name>` | 1 when the target selects that extension. The name must belong to the build's architecture |
| `$mach.build.ct_mul(op, width)` | 1 when that multiply runs in constant time on the target (see `mach skill secrecy`) |
| `$mach.version`, `.major`, `.minor`, `.patch` | the compiler version string and its integers. `$mach.compiler.name`, `.version` too |
| `$mach.project.id`, `.version` (`.major` ...) | the project that **owns this module** |
| `$mach.source.file`, `.line`, `.module` | project-relative file, line of the read, module name |
| `$project.id`, `.version` (`.major` ...) | the **root** project being built, the same in every module |
| `$project.target.sys`, `.arch`, `.abi` | the selected target as the manifest spells it, **strings** (`"linux"`) |
| `$bin.name`, `$bin.kind` | the artifact being built and its kind as a string (`"bin"`, `"shared"`, `"static"`, `"object"`, `"module"`) |

- In a dependency, `$project.version` is the consumer's version and `$mach.project.version` the dependency's own. A library reports its version with the second.
- `$project` carries only `id`, `version` and `target`. `$project.name` is `comptime.path_unknown`.
- There is no timestamp, host name or VCS state. A build that wants one generates source in a build step.
- A project's own configuration is ordinary `val`s selected with `$if`. No manifest key adds a `$mach.build` member.

```mach
use std.types.string.str;

val IS_RELEASE: u1  = $mach.build.mode == $mach.mode.release;
val WORD:       u64 = $mach.build.pointer_width;
val COMPILER:   str = $mach.version;
val OWN:        str = $mach.project.version;
val ROOT:       str = $project.id;
val ARTIFACT:   str = $bin.name;
val LINE:       u64 = $mach.source.line;
```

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

$if ($mach.build.arch == $mach.arch.aarch64 && $mach.build.ext.sha2 == 1) {
    val FAST_SHA: u1 = 1;
}
$or {
    val FAST_SHA: u1 = 0;
}

fun page_size() u64 {
    $if ($mach.build.sys == $mach.sys.darwin && $mach.build.arch == $mach.arch.aarch64) {
        ret 16384;
    }
    $or {
        ret 4096;
    }
}
```

**The gate.** A `u1` built from comptime reads, `val` constants (any module, any declaration order), comptime parameters and intrinsics. A constant typed through a `def` (std's `bool` is `def bool: u1`) reads as the integer the `def` chain ends at. Comptime `&&` and `||` short-circuit, so an extension question that exists on one architecture only goes after the architecture test, or in a nested `$if`. Comptime arithmetic wraps at its operands' type as run-time arithmetic does (with `val Z: u8 = 255`, `Z + 1` is 0, so widen first: `Z::u32 + 1 > 255` is true), and comparisons are of true values across signedness. Arithmetic over untyped literals alone is exact, and a result of it outside 128 bits is `comptime.overflow`. A name in a comptime position means the binding it resolves to, so a local `val N: i64 = k;` shadowing a module constant `N` has no comptime value (`var xs: [N]i64;` is `array.length_not_const`).

**Untaken arms are not resolved or type checked** when the gate is a build fact or constant, so an arm may `use` a module or call a function that exists on its target alone. Per-target imports live in these arms. A name declared only in an untaken arm, used elsewhere, is reported with the condition that left it out.

```mach fragment
$if ($mach.build.sys == $mach.sys.linux) {
    use native: std.system.os.linux;
}
$or ($mach.build.sys == $mach.sys.windows) {
    use native: std.system.os.windows;
}

fun cpus() i64 {
    $if ($mach.build.sys == $mach.sys.windows) { ret windows_only_call(); }  # never resolved on linux
    $or                                       { ret 1; }
}
```

**When a declaration-scope chain is decided.** Inside a function body a gate is always decided during type checking and may ask any type question. At module scope it depends on the arms:

| The chain at module scope | Decided | Its gate may use |
|---|---|---|
| some arm declares something (`val`, `fun`, `use`, ...) | while modules load, before types exist | build facts, `val` constants. A type question (`$size_of`, `$type_id`, `$is_*` ...) is `gate.type_question` |
| no arm declares anything (only `$error`) | during type checking | anything, including layout intrinsics |

So a size assertion stands alone, as `$if ($size_of(H) != 8) { $error("..."); }`, never in a chain whose other arm declares.

**Which arms are checked.** This is the boundary to hold inside a generic or pack body:

| Gate on | Decided | Arms type checked |
|---|---|---|
| a build fact or constant | once | the taken arm only, untaken arms not even resolved |
| a comptime value parameter | per call site | **every** arm, then only the selected one is emitted |
| `$type_of`, a type predicate or a type comparison | per instantiation | the selected arm only, though names resolve in all |

| Refusal | Meaning |
|---|---|
| `gate.runtime_value` | the gate reads a parameter, local or `var` |
| `gate.not_constant` | the gate has no compile-time value for another reason, such as a call |
| `gate.not_u1` | the gate is not a `u1` (a wider integer, a float). Compare it: `$if (K != 0)` |
| `gate.type_question` | a type question in a module-scope chain that declares |
| `gate.cycle` | declaring gates and the constants they read depend on each other |
| `comptime.extension_unknown` | `$mach.build.ext.<name>` not in the build architecture's vocabulary |
| `comptime.path_unknown` | an unknown `$mach`, `$project` or `$bin` path or tag |
| `comptime.path_root` | a bare `$ident`, such as a comptime parameter written with `$` |

## `$error`

`$error("msg")` fails the build with `comptime.user_error` and the message, when it is reached: outside any `$if`, or in an arm that is taken. The message is a constant string. In a discarded arm it never fires, so it is the fallback of a dispatch chain.

- **At module scope it refuses the module.** The build reports that module's firing `$error`s and nothing else from it, and modules importing it report nothing. A refused module in a dependency is reported at your import that reaches it.
- **In a plain function body**, outside any arm or in a taken build-fact arm, it fires once at the `$error`, whether or not the function is called.
- **In an arm decided per instance** (a comptime-parameter, `$type_of` or type-predicate gate), it fires once per instance that selects it, reported at the call that asked for the instance, and never when no instance selects it.
- **Ungated in a comptime-parameter or pack function** it fires once at the `$error`, even with no call. Anywhere in a generic nothing instantiates it never fires, since that body is not checked.

## `$each`

`$each` copies its block once per element of a fixed comptime sequence. It stands only in a function body. Nothing iterates at run time, and each copy is checked at its own element's type.

| Form | One copy per |
|---|---|
| `$each a in va { }` | argument of a pack |
| `$each f in $fields(T) { }` | field of a record `T` |
| `$each c in $cases(T) { }` | case of a tag `T`, in declaration order |
| `$each x in ARR { }` | element of a constant array `val` |

`$each x in ARR` needs an immutable `val` of type `[N]E` (this module, a body, or an imported module) fully initialized by an array literal, with `E` a scalar or record. `x` is a constant: a per-element `$if` can read it, `x.field` projects a record element, and `?x` is refused (`address.temporary`). A loop variable shadows any outer name of its spelling.

```mach
val PRIMES: [4]i64 = [4]i64{2, 3, 5, 7};

rec Rule {
    code:  i64;
    scale: i64;
}

val RULES: [2]Rule = [2]Rule{Rule{code: 1, scale: 10}, Rule{code: 2}};

fun total() i64 {
    var t: i64 = 0;
    $each p in PRIMES { t = t + p; }
    $each r in RULES {
        $if (r.code == 2) { t = t + 1000; }
        $or               { t = t + r.scale; }
    }
    ret t;
}
```

| Refusal | Meaning |
|---|---|
| `each.mutable` | the array is a `var` |
| `fin.each` | a `fin` directly in the body, which is no block. Put it in one: `$each x in ARR { { fin { ... } ... } }` |
| `each.element_type` | an element that is an array |
| `comptime.fields_not_record` | `$fields` on a union, a tag, a `^` secret or a scalar |
| `comptime.cases_not_tag` | `$cases` on anything but a tag |

## Intrinsics

| Intrinsic | Operand | Gives |
|---|---|---|
| `$size_of(T)` | type or binding | size in bytes, untyped integer |
| `$align_of(T)` | type or binding | alignment in bytes, untyped integer |
| `$length_of(T)` | fixed array or vector, type or binding | element count (lanes for a vector), untyped integer |
| `$offset_of(T, name)` | record, union or tag, and a field or payload case | byte offset, untyped integer |
| `$type_of(x)` | an expression | a type, only for `==` / `!=` in a gate |
| `$type_name(T)` | type | its spelling as a `*u8`, as diagnostics print it (`"*Point"`, `"^Key"`) |
| `$type_id(T)` | type | a `u64` hash identifying it, stable within one compiler version |
| `$pointee_of(T)` | `*U` | the type `U`, written where a type is |
| `$discriminant_of(T)` | tag | the integer type storing its case, written where a type is |
| `$is_record`, `$is_union`, `$is_tag` | type | gate only: declared with `rec`, `uni`, `tag` (instances count) |
| `$is_pointer` | type | gate only: `ptr` or `*U` |
| `$is_integer`, `$is_float` | type | gate only: integer or float of any width, through a `def` |
| `$is_secret`, `$holds_secret` | type | gate only: outermost `^`, or any secret part (see `mach skill secrecy`) |
| `$fields(T)`, `$cases(T)` | record, tag | sequences for `$each` |
| `$zeroize(p, n)` | `*T` and a count | a statement: zeroes `n` values at `p` at run time, never optimized away |

- **Untyped results.** `$size_of`, `$align_of`, `$length_of` and `$offset_of` take the binding's type like a literal, and a value that does not fit is refused, never truncated (`const.out_of_range`). `$type_id` is always `u64` (`val id: u32 = $type_id(T);` is `type.mismatch`).
- **Where they fold.** Layout intrinsics and `$type_id` fold in every type position: `val` initializers, array lengths (also inside field types), `#[align(...)]`, gates in bodies, and module gates whose chain declares nothing. One that measures a type parameter sizes an array in a body, in a parameter or return type and in a field of a generic (`rec Raw[T] { bytes: [$size_of(T)]u8; }`), each instance at its own length. An instance with no such length is `array.length_value`, and a length measuring the type that holds the array is `layout.cycle`.
- **Operands.** Any type spelling works: `*Point`, `[4]u8`, `Box[i64]`, `mod.Rec`, a generic's `T`, a descriptor's `f.type`. A binding means its type, so `$length_of(BLOB)` gives an embed's length and `$size_of(a)` a `$each` pack element's size. A field path (`r.t`) or expression is refused, and `$type_of(x)` is never an operand.
- **`^`.** Predicates, `$type_name`, `$type_id`, `$fields` and type comparisons see `^T` as a secret, not a `T`, so `$is_record(^P)` is false and `$fields(^P)` refused. Layout intrinsics, `$discriminant_of` and `$cases` strip it.
- **In a generic** every intrinsic is answered once per instance.
- `$pointee_of(ptr)` and `$pointee_of(^*U)` are refused (`comptime.pointee_of`). `$offset_of` on a payloadless case is `comptime.offset_of`.

### Record and tag reflection

| Descriptor | Meaning |
|---|---|
| `f.name`, `f.type`, `f.offset` | field name (`*u8`), type (operand, type argument, `==`), byte offset |
| `v.[f]` | the field on `v` or through a pointer `v`, readable, assignable, addressable |
| `c.name`, `c.code` | case name, stored discriminator value |
| `c.has_payload` | gate only. Gate on it before `c.type` or `c.offset` (`comptime.case_no_payload`) |
| `c.type`, `c.offset` | payload type and offset |
| `sel v.[c]`, `v.[c]` | the case test and the payload it guards, with the same guard rules as `sel v.case` |
| `T.[c]{payload}`, `T.[c]{}` | a value of that case |

Passing `f.type` as a type argument makes a walk recursive. It terminates structurally, since a record cannot hold itself by value. A walk that follows pointers has no such bound, which is why `std.derive` (`eq`, `hash`, `clone`, `fmt`, `check`) refuses reference fields.

```mach
use std.print;
use std.runtime;
use std.types.bool.bool;
use std.types.bool.true;
use std.types.bool.false;

rec Inner {
    x: i64;
    y: u8;
}

rec Outer {
    i: Inner;
    n: u32;
}

tag Reply: u8 {
    empty;
    code: i32;
    text: *u8;
}

fun total[T](v: *T) f64 {
    var sum: f64 = 0.0;
    $each f in $fields(T) {
        $if ($is_record(f.type)) {
            sum = sum + total[f.type](?v.[f]);
        }
        $or ($is_integer(f.type) || $is_float(f.type)) {
            sum = sum + v.[f]::f64;
        }
    }
    ret sum;
}

fun eq[T](a: *T, b: *T) bool {
    $each f in $fields(T) {
        $if ($is_record(f.type)) {
            if (!eq[f.type](?a.[f], ?b.[f])) { ret false; }
        }
        $or {
            if (a.[f] != b.[f]) { ret false; }
        }
    }
    ret true;
}

fun case_name[T](v: *T) *u8 {
    $each c in $cases(T) {
        if (sel v.[c]) { ret c.name; }
    }
    ret "?";
}

fun with_payload[T](n: i32) T {
    var out: T;
    $each c in $cases(T) {
        $if (c.has_payload && c.type == i32) { out = T.[c]{n}; }
    }
    ret out;
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var o: Outer = Outer{i: Inner{x: 3, y: 4}, n: 5};
    val p: Outer = o;
    var r: Reply = with_payload[Reply](5);
    var d: $discriminant_of(Reply);
    var q: $pointee_of(*Inner);
    print.printlnf("{} {} {}", total[Outer](?o), eq[Outer](?o, ?p)::u8, case_name[Reply](?r));
    print.printlnf("{} {} {}", $type_name(*Outer), $offset_of(Outer, n), $offset_of(Reply, text));
    if ($type_id(^Outer) == $type_id(Outer)) { ret 1; }
    ret $size_of(d)::i64 + $size_of(q)::i64 - 17;
}
```

## `#[embed]`

`#[embed("path")]` on a `val` of type `[_]u8` or `[N]u8` makes the file's bytes its initializer, in read-only data. The path is relative to the declaring file (an absolute path is taken as written) and must stay inside the project. `[_]u8` takes the file's length, read back with `$length_of`. `[N]u8` pins the size, and a file of another size fails the build. A path holding `{artifact.<id>.out}` embeds a required artifact's output, built first and aligned to its format word.

```mach fragment
#[embed("assets/logo.qoi")]
val LOGO: [_]u8;

#[embed("boot/sector.bin")]
val SECTOR: [512]u8;

def Copy: [$length_of(LOGO)]u8;
```

| Refusal | Meaning |
|---|---|
| `embed.initializer` | an initializer written beside `embed` |
| `embed.type` | an element type other than `u8` |
| `embed.size` | `[N]u8` disagrees with the file, naming both counts |
| `embed.target` | on a `var` or anything but a `val` |
| `embed.escapes_root` | the path or the file it links to leaves the project root, or a directory on the way is a symlink |
| `embed.unreadable` | the file does not exist or cannot be read, naming the resolved path |
