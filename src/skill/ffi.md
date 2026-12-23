# Mach foreign functions and linking

C calls go through the target's platform convention. Mach has its own convention, `mach`, which is what a function or function type gets when it states none. Symbol boundaries (`ext fun`, `#[symbol]`, `#[export]`, `#[weak]`, `#[naked]`, the entry) are the platform's already. A function type C calls through says `#[convention("platform")]`. `link.` diagnostics come only from `mach build`, since `mach check` links nothing.

## Where habits from other languages fail

- **An import is `ext fun` with no body.** There is no `extern` block and no forward declaration of a Mach function. It takes no `[T]` or `$` parameters, since no foreign library exports an instance. `ext` stands only before `fun`, `val` and `var` (`rec.ext`, `def.ext`, `use.ext`, ...).
- **Declare every C-variadic function with a bare `...`**, even if every call passes the same arguments. Declaring `open` at fixed arity works on x86-64 and linux and silently passes `mode` in the wrong place on Apple arm64, where the whole tail goes on the stack. Nothing can detect it. At least one fixed parameter comes first.
- **Only `ext fun` is C-variadic.** A Mach function has no `va_arg`. Its variadic is the comptime pack `va: ...` (the `comptime` topic).
- **Variadic arguments are not promoted.** Write the cast C would apply: narrow integers and character literals to `i32`/`u32`, `f32`, `f16` and `bf16` to `f64`. Suffix literals to the width the format reads (`42i32` for `%d`). Declassify a secret with `:>T`.
- **Write the C name, never darwin's underscore.** Mach adds the target's C symbol prefix to an `ext` name, a `#[symbol]` and a manifest `symbols` claim, and never strips one. `#[symbol("_write")]` binds `__write` on darwin and nothing refuses it.
- **A C array parameter is a pointer.** `[N]T` is a value, and an `ext fun` refuses it as a parameter or result (`ext.type`). Declare `*u8` and pass `?buf[0]`.
- **Callback types match exactly.** `ptr` and `*T` convert as values, but `fun(*i64, *i64) i32` is not `fun(ptr, ptr) i32`. Write the C pointer's parameter types and convert inside.
- **`pub` does not export.** `pub` is visibility between Mach modules. A shared library exports exactly its `#[export]` declarations, each of them `pub`. A Mach name links as its dotted path (`app.lib.sum`), so anything C names also takes `#[symbol("c_name")]`.
- **`#[library("key")]` names a `[link.key]` table**, never a file or loader name (`"kernel32.dll"`, `"libc.so.6"`) or an entry the link lacks (`link.import_library`). It goes only on `ext` (`attribute.misplaced`).
- **Linux system libraries need `env = "gnu"`.** A bare linux target is the raw-syscall host, and linking `c` from it is `link.input_invalid`. An entry build writes `--env gnu`.
- **C's buffered output is lost at exit.** std's runtime never calls C's `exit`, so call `fflush` before returning from `main`.

## Imports

```mach
ext fun strlen(s: *u8) u64;
# wrong: ext fun strlen(s: *u8) u64 { ret 0; }   -> ext.fun_body
# wrong: fun strlen(s: *u8) u64;   -> fun.bodyless
# wrong: ext fun strlen[T](s: T) u64;   -> ext.generic

# foreign data, read-only and mutable
ext val version: u32;
# wrong: ext val version: u32 = 3;   -> ext.data_initializer
ext var counter: i32;

# taken on the author's word
#[noreturn]
ext fun abort();
# wrong: ext fun abort() i32;   -> noreturn.returns

# mach name `c_write`, link name `write`
#[symbol("write")]
pub ext fun c_write(fd: i32, buf: *u8, n: u64) i64;

ext fun printf(fmt: *u8, ...) i32;
# wrong: ext fun printf(...) i32;   -> variadic.no_fixed_param
# wrong: ext fun printf(fmt: *u8, va: ...) i32;   -> pack.bodyless

fun bump() u32 {
    counter = counter + 1;
    ret version;
    # wrong: version = 4;   -> assign.immutable
}
```

## Variadic calls

```mach
ext fun printf(fmt: *u8, ...) i32;

# `...` is part of a function type's identity
def Printf: fun(*u8, ...) i32;
# wrong: def Printf: fun(...) i32;   -> variadic.no_fixed_param

fun show(c: u8, ratio: f32, h: f16, key: ^u64) i32 {
    printf("%c %c %.2f %.2f\n", c::i32, 'x'::i32, ratio::f64, h::f64);
    # wrong: printf("%c\n", c);   -> call.c_variadic_promotion
    # wrong: printf("%f\n", ratio);   -> call.c_variadic_promotion
    printf("%lu\n", key:>u64);
    # wrong: printf("%lu\n", key);   -> secret.variadic
    # wrong: printf();   -> call.arity
    val p: Printf = printf;
    # wrong: val p: fun(*u8) i32 = printf;   -> type.mismatch
    ret p("%d\n", 42i32);
}

# a mach variadic is a named pack, never a bare `...`
fun log(fmt: *u8, va: ...) { }
# wrong: fun log(fmt: *u8, ...) { }   -> syntax.expected_name
```

The tail takes 32-bit and wider integers, `f64`, pointers, and records and vectors by value. A pack spread into it (`printf(fmt, va...)`) is one argument per element, checked per instance.

## Callbacks

A non-generic function or an instance `f[i64]` named where a platform function type is expected converts to it. The two conventions never convert into each other, and a cast through `ptr`, an integer or `:~` is not checked.

```mach
#[convention("platform")]
def Compare: fun(ptr, ptr) i32;

ext fun qsort(base: ptr, n: u64, size: u64, cmp: Compare);
# wrong: ext fun qsort(base: ptr, n: u64, size: u64, cmp: fun(ptr, ptr) i32);   -> convention.boundary

fun by_value(a: ptr, b: ptr) i32 {
    val x: *i64 = a;
    val y: *i64 = b;
    if (@x < @y) { ret -1; }
    or (@x > @y) { ret 1; }
    ret 0;
}

fun typed(a: *i64, b: *i64) i32 {
    ret 0;
}

fun sort4(xs: *[4]i64) {
    qsort(?xs[0][0], 4, $size_of(i64), by_value);
    # wrong: qsort(?xs[0][0], 4, 8, typed);   -> type.mismatch
}
```

## C types

A parameter or result needs a C meaning, else `ext.type`: not a `tag` or an aggregate holding one (pass its parts or a pointer), not an array by value, not `u256` or wider, not `u128`/`i128` where the C convention has no `__int128` (Win64, arm64ec, wasm), not `f16`/`bf16` on wasm. A pointer to any of these is fine. Past that the declaration is trusted: match size and kind.

| C | Mach |
|---|---|
| `int8_t` ... `uint64_t` | `i8` ... `u64` |
| `int`, `short`, `char` | `i32`, `i16`, `u8` |
| `long` | `i64` on linux and darwin, `i32` on windows |
| `size_t`, `ssize_t`, `intptr_t` | `usize`, `isize` from `std.types.size` |
| `float`, `double`, `_Float16`, `__bf16` | `f32`, `f64`, `f16`, `bf16` |
| `__int128` | `i128`/`u128`, 16-aligned |
| `char *`, `void *`, `T **` | `*u8` (std's `str`), `ptr`, `**T` |
| `struct` by value, `union` | `rec` with the same fields in order, `uni` |
| array member of a struct | `[N]T` field |
| `enum` | its integer, usually `i32` |
| `R (*)(A, B)` | `def` of `fun(A, B) R` marked `#[convention("platform")]` |
| `va_list` | an `#[abi_type("va_list")]` def |
| `__m128`, `float32x4_t` | `f32x4` and friends |

Vectors follow C: `f32x4` rides a vector register (by reference on Win64), and a wider `i32x8` follows `vector_size(32)` (MEMORY on System V without `avx`). `f32x3` has no C type and passes as a pointer to its storage (on Win64 the C carrier is `struct { unsigned char bytes[12]; }`). GCC for Windows places a scalar `_Float16` as an integer, so declare the C side `float` there.

## Pointers, strings and memory

- A string literal is a NUL-terminated `*u8` and passes as `const char *`. A `[N]u8` holds only what is written, so write `"abc\0"` into `[4]u8`.
- A `char *` from C has no length and `==` compares addresses. Use `std.types.string` (`str_len`, `str_equals`, `str_copy_slice`).
- `?buf[0]` or `?xs[0][i]` addresses an element. Never `p + i`.
- `ptr` converts to any `*T` implicitly (`val w: *i64 = ctx;`). `nil` is the null pointer and function value.
- Memory is freed by whoever allocated it: C's by `free`, a std allocator's by that allocator.

## Layout

A `rec` is laid out as a C struct. `#[packed]` removes padding (a packed field's address is refused) and `#[align(N)]` raises alignment. Vector members differ from C, which aligns a vector to its whole size while Mach stops at one lane (narrower than a register) or one register (wider): wrap a shared vector in its own `#[align(N)]` record. Check layouts against the header at compile time:

```mach
rec Header {
    tag:  u8;
    len:  i32;
    flag: u8;
}

$if ($offset_of(Header, len) != 4 || $size_of(Header) != 12) {
    $error("Header does not match struct header");
}
```

A large aggregate by value is fine. The caller owns the copy and the callee may overwrite it.

## `va_list`

A C function or callback taking `va_list` has a fixed parameter, and Mach only forwards it. **Never declare it `ptr`**: on AAPCS64 linux it is a 32-byte composite the caller copies, and a `ptr` lets the callee advance the caller's list.

```mach
use std.types.size.usize;

#[abi_type("va_list")]
def VaList;

ext fun vsnprintf(buf: *u8, n: usize, fmt: *u8, ap: VaList) i32;

#[convention("platform")]
pub def LogCallback: fun(i32, *u8, VaList) i64;

pub fun trace(level: i32, text: *u8, args: VaList) i64 {
    var buf: [512]u8;
    ret vsnprintf(?buf[0], 512, text, args)::i64;
    # wrong: val saved: VaList = args;   -> abi_type.opaque
}
```

A local, field, global, result, `*VaList`, array, cast or generic instance that stores one is `abi_type.opaque`. Forward it once, since the reader spends it. The def has no body (`abi_type.has_body`), `"va_list"` is the only name (`abi_type.unknown`), and a target without one (`vulkan-spirv`) gives `abi_type.unavailable`.

## Symbols

`ext fun strlen` links as `strlen` (`_strlen` on darwin). A Mach `fun helper` in `app.util` links as `app.util.helper`, and `#[symbol("cb")]` makes it `cb`. A generic instance (`app.m.f$i64`) is no stable C interface. `#[symbol]` takes a constant, such as a `str` `val`. Inline `asm` names the object symbol, prefix included (the `asm` topic).

```mach
#[symbol("sink")]
fun sink(a: i64, p: ptr) i64 {
    ret a;
}

# an `ext fun` may name a definition of its own module, with the same mach signature
#[symbol("sink")]
ext fun c_sink(a: i64, p: ptr) i64;
# wrong: ext fun c_sink(a: i64, p: *u8) i64;   -> ext.signature
```

A module that defines a symbol may not refer to another module's declaration by it (`name.clash`, at build). `#[weak("name")]` on a function with a body is a link-time default that any strong `name` (Mach, C or asm) replaces, signatures unchecked. It is refused on `ext` and generics (`attribute.misplaced`), is exempt from `name.clash`, and does not pair with `symbol` or `inline("always")` (`attribute.conflict`).

## Calling Mach from C

| C links | Mach writes | artifact `kind` |
|---|---|---|
| `.so`, `.dylib`, `.dll` | `#[export]` and `#[symbol]` on a `pub fun` | `"shared"` |
| `.a`, `.lib` | `#[symbol]` on a `pub fun` | `"static"` |
| `.o` | `#[symbol]` | `"object"` |
| wasm exports | `#[export]` and `#[symbol]` | `"module"` |

```mach
# a + b, callable from c as mlib_add
#[export]
#[symbol("mlib_add")]
pub fun add(a: i64, b: i64) i64 {
    ret a + b;
}
# wrong: #[export] fun add(a: i64, b: i64) i64 { ret a + b; }   -> attribute.requires
# wrong: #[export] pub ext fun add(a: i64, b: i64) i64;   -> attribute.misplaced
# wrong: #[export] pub fun add[T](a: T, b: T) T { ret a; }   -> attribute.misplaced
```

`#[export]` also goes on `pub val` and `pub var`. Export a generic instance through a non-generic wrapper.

## Linking libc

An artifact lists `[link.X]` entries in `link`, and `sys`, `arch` and `abi` are required on each. A complete linux program:

```toml
[target.linux-x86_64]
arch = "x86_64"
sys  = "linux"
abi  = "sysv64"
env  = "gnu"

[link.c]
source = "system"
name   = "c"
sys    = ["linux"]
arch   = ["*"]
abi    = ["*"]

[artifact.app]
kind    = "bin"
entry   = "bin/main.mach"
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["*"]
link    = ["c"]
```

```mach
use std.runtime;

#[library("c")]
ext fun printf(fmt: *u8, ...) i32;

#[library("c")]
ext fun fflush(stream: ptr) i32;

#[library("c")]
ext var stdout: ptr;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val msg: *u8 = "hello from c";
    printf("%s, starting with %c\n", msg, msg[0]::i32);
    # without this the line is lost when stdout is not a terminal
    fflush(stdout);
    ret 0;
}
```
