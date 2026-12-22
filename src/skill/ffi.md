# Mach foreign functions and linking

Mach calls C, and C calls Mach, through the platform's calling convention, the C convention the target's abi names. Mach also has its own, `mach`, which a function or function type that states neither is. A symbol boundary (`ext fun`, `#[symbol]`, `#[export]`, `#[weak]`, `#[naked]` and the entry) is the platform's already, and a function type C calls through is marked `#[convention("platform")]`. `ext fun`, `ext val` and `ext var` import. `#[symbol]` names, `#[export]` exports from a shared library, and `#[library]` says which `[link.X]` entry an import comes from. Diagnostics with a `link.` key come from `mach build`, never from `mach check`, which links nothing.

## Where habits from C, Rust, Zig and Go fail

**An import is `ext fun` with no body.** There is no `extern "C" { }` block, no `@extern`, no `//go:linkname`, and no forward declaration of a Mach function. An import takes no type parameters and no `$` parameters, since no foreign library exports an instance.

```mach
ext fun strlen(s: *u8) u64;
# wrong: ext fun strlen(s: *u8) u64 { ret 0; }   -> ext.fun_body
# wrong: fun strlen(s: *u8) u64;   -> fun.bodyless
# wrong: ext fun ident[T](x: T) T;   -> ext.generic
```

**Declare every C-variadic function with a bare `...`**, even when every call passes the same arguments. Declaring `open` at fixed arity links and runs on linux and x86-64 and passes `mode` in the wrong place on Apple arm64, where every variadic argument goes on the stack. Nothing can detect that. At least one fixed parameter comes first.

```mach
ext fun open(path: *u8, flags: i32, ...) i32;
# wrong: ext fun open(...) i32;   -> variadic.no_fixed_param
```

**Only `ext fun` is C-variadic.** A Mach function cannot be defined C-variadic (there is no `va_arg`). Its variadic is the comptime pack `va: ...` (see `mach skill comptime`), and a pack on an import is refused.

```mach fragment
fun log(fmt: *u8, va: ...) { }
# wrong: fun log(fmt: *u8, ...) { }   -> syntax.expected_name
# wrong: ext fun log(fmt: *u8, va: ...);   -> pack.bodyless
```

**Variadic arguments are not promoted for you.** C widens a narrow integer to `int` and a `float` to `double` in the tail, and Mach converts nothing implicitly, so the call writes the cast. A character literal is a `u8` and needs it too. A secret must be declassified with `:>T` first. Suffix a literal to the width the format reads, as `42i32` for `%d`.

```mach
ext fun printf(fmt: *u8, ...) i32;

fun show(c: u8, ratio: f32, h: f16) i32 {
    ret printf("%c %c %.2f %.2f %d\n", c::i32, 'x'::i32, ratio::f64, h::f64, 42i32);
    # wrong: ret printf("%c\n", c);   -> call.c_variadic_promotion
    # wrong: ret printf("%f\n", ratio);   -> call.c_variadic_promotion
}

fun leak(k: ^u64) i32 {
    ret printf("%lu\n", k:>u64);
    # wrong: ret printf("%lu\n", k);   -> secret.variadic
}
```

**Never write darwin's leading underscore.** Write the C name on every target. Mach adds the target's C symbol prefix to an `ext` name, to a `#[symbol]` and to a manifest `symbols` claim. It never strips one, so `#[symbol("_write")]` binds `__write` on darwin. Nothing refuses it: the link fails or binds the wrong function.

**A C array parameter is a pointer.** `void f(char buf[4])` takes a `char *`. In Mach `[N]T` is a value, and an `ext fun` parameter or result of an array type is refused with `ext.type`. Declare `*u8` and pass `?buf[0]`. An array field of a `rec` passed by value is the C struct member it reads as.

**Callback types match exactly.** `ptr` and `*T` convert implicitly as values, but `fun(*i64, *i64) i32` is not `fun(ptr, ptr) i32`. Write the callback with the parameter types the C function pointer has and convert inside.

**A callback's type is the platform's.** C calls it, so its alias is marked `#[convention("platform")]`, and a Mach function named where the alias is expected converts to it. A function type of Mach's convention in an `ext fun` signature is refused with `convention.boundary`.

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

fun sort4(xs: *[4]i64) {
    qsort(?xs[0][0], 4, $size_of(i64), by_value);
    # wrong: qsort(?xs[0][0], 4, 8, by_typed);   -> type.mismatch
}

fun by_typed(a: *i64, b: *i64) i32 {
    ret 0;
}
```

**`pub` does not export, and `#[export]` needs `pub`.** `pub` is the interface to other Mach modules. A shared library exports exactly the `#[export]` declarations. A Mach name is mangled to its dotted path (`app.lib.mlib.sum`), which C cannot spell, so anything C names by symbol also takes `#[symbol("c_name")]`.

```mach
# a + b, callable from c as mlib_add
#[export]
#[symbol("mlib_add")]
pub fun add(a: i64, b: i64) i64 {
    ret a + b;
}
# wrong: #[export] fun add(a: i64, b: i64) i64 { ret a + b; }   -> attribute.requires
# wrong: #[export] pub ext fun add(a: i64, b: i64) i64;   -> attribute.misplaced
# wrong: #[export] pub fun id[T](x: T) T { ret x; }   -> attribute.misplaced
```

**`#[library]` names a `[link.X]` table key, never a file or loader name.** `#[library("kernel32")]`, not `"kernel32.dll"` or `"libc.so.6"`. A name absent from the link is a hard error, never a fallback. On linux it changes no bytes but is still checked.

```mach fragment
#[library("kernel32")]
ext fun GetTickCount() u32;
# wrong: #[library("kernel32.dll")]   -> link.import_library
# wrong: #[library("nope")]   -> link.import_library
# wrong: #[library("c")] fun f() i32 { ret 0; }   -> attribute.misplaced
```

**A linux target finds system libraries only with `env = "gnu"`.** A bare `sys = "linux"` target is the raw-syscall host. Linking `c` from it is refused with `link.input_invalid` (`the target states no environment that provides system libraries`). An entry build writes `--env gnu`.

**C's buffered output is lost at exit.** std's runtime ends the process without calling C's `exit`, so nothing flushes `stdout`. Call `fflush` before returning from `main` (see the worked example).

**A `va_list` is never `ptr`.** On AAPCS64 linux it is a 32-byte composite the caller copies, and a `ptr` makes the next callee advance the caller's list. Declare `#[abi_type("va_list")] def VaList;` (see below).

## Declaring imports

| Form | Meaning |
|---|---|
| `ext fun f(a: i32) i32;` | function import, file-private |
| `pub ext fun f(a: i32) i32;` | importable by other modules as `mod.f` |
| `ext fun f(fmt: *u8, ...) i32;` | C-variadic import |
| `ext var errno_like: i32;` | mutable foreign datum, no initializer |
| `ext val version: u32;` | read-only foreign datum, assignment refused |
| `#[symbol("write")] ext fun c_write(...)` | Mach name `c_write`, link name `write` |
| `#[library("key")] ext ...` | the `[link.key]` entry that provides it |
| `#[noreturn] ext fun abort();` | callee never returns, taken on the author's word |

`ext` stands only before `fun`, `val` and `var`. `ext rec`, `ext def`, `ext use` and the rest are refused with `rec.ext`, `def.ext`, `use.ext` and so on. A data import is reached GOT-indirect on a dynamic target, so a datum a shared library defines works.

```mach
ext val version: u32;
# wrong: ext val version: u32 = 3;   -> ext.data_initializer
ext var counter: i32;

#[noreturn]
ext fun abort();
# wrong: ext fun abort() i32;   -> noreturn.returns

fun bump() u32 {
    counter = counter + 1;
    ret version;
    # wrong: version = 4;   -> assign.immutable
}
```

Each parameter and the result must be a type with a C meaning, or the declaration is refused with `ext.type`: a tag, a record or union holding one, an integer wider than the target's C convention states (`u256` and up everywhere, `u128` where the convention states no `__int128`: Win64, arm64ec and wasm), `f16` or `bf16` on wasm, whose C has neither, and an array by value. A pointer to any of them is fine. Past that the declaration is the author's word: write each C type as the Mach type of the same size and kind.

| C | Mach |
|---|---|
| `int8_t` ... `int64_t`, `uint8_t` ... `uint64_t` | `i8` ... `i64`, `u8` ... `u64` |
| `int` / `unsigned`, `short`, `char` | `i32` / `u32`, `i16`, `u8` |
| `long` | `i64` on linux and darwin, `i32` on windows |
| `size_t`, `uintptr_t`, `ssize_t`, `intptr_t` | `usize`, `isize` from `std.types.size` |
| `float`, `double`, `_Float16`, `__bf16` | `f32`, `f64`, `f16`, `bf16` |
| `__int128`, `unsigned __int128` | `i128`, `u128` (16 bytes, 16-aligned, each convention's C placement), refused where the convention states none |
| `char *`, `const char *` | `*u8` (std's `str`) |
| `void *` | `ptr` |
| `T *`, `T **` | `*T`, `**T` |
| `struct S` by value | a `rec` with the same fields in order |
| `union U` | a `uni` |
| `enum E` | its integer, usually `i32` |
| function pointer `R (*)(A, B)` | a `def` alias of `fun(A, B) R` marked `#[convention("platform")]` |
| `R (*)(A, ...)` | `fun(A, ...) R` |
| `va_list` parameter | an `#[abi_type("va_list")]` def |
| `__m128`, `float32x4_t` | `f32x4` and friends, see ABI facts |

A Mach `tag` has no C counterpart and is refused with `ext.type`: pass its parts, or the tag by pointer.

## Symbol names

| Declaration | Link name |
|---|---|
| `ext fun strlen` | `strlen` (`_strlen` on darwin) |
| `#[symbol("write")] ext fun c_write` | `write` (`_write` on darwin) |
| `fun helper` in `app.util` | `app.util.helper`, private to its image |
| `#[symbol("cb")] fun helper` | `cb` (`_cb` on darwin) |
| generic instance `app.m.f[i64]` | `app.m.f$i64`, not a stable C interface |

`#[symbol]` takes a constant, so a `val` of type `str` may supply it. `library` and `symbol` compose on one import: the import is emitted under the renamed symbol from the named entry. Inline `asm` names the object symbol and so spells the prefix itself (`call _main` on darwin, see `mach skill asm`).

Two rules hold one symbol to one thing:

- An `ext fun` may name a function the same module defines, under one symbol. Its signature must match the definition's Mach types exactly (`*u8` and `ptr` differ), or the later one is refused with `ext.signature` at build.
- A module that defines a symbol refers to no other module's declaration by that symbol (`name.clash`, at build). A `#[weak]` default is exempt.

```mach
#[symbol("sink")]
fun sink(a: i64, p: ptr) i64 {
    ret a;
}

#[symbol("sink")]
ext fun c_sink(a: i64, p: ptr) i64;
# wrong: ext fun c_sink(a: i64, p: *u8) i64;   -> ext.signature
```

## C-variadic calls and function types

The declared parameters are the fixed arity. A call supplies all of them and any number more (`call.arity` reads `expected at least 1 argument, found 0` when short). The tail takes `i32`/`u32` and wider integers, `f64`, any pointer, and a record or vector by value. A pack spread into the tail (`printf(fmt, va...)`) is one tail argument per element, each checked per instance.

`...` is part of a function type's identity, so a C-variadic function can be stored and called through a value. `fun(*u8, ...) i32` and `fun(*u8) i32` never unify.

```mach
ext fun printf(fmt: *u8, ...) i32;

def Printf: fun(*u8, ...) i32;

fun via_value() i32 {
    val p: Printf = printf;
    ret p("%d\n", 42i32);
    # wrong: val q: fun(*u8) i32 = printf;   -> type.mismatch
}
# wrong: def Bad: fun(...) i32;   -> variadic.no_fixed_param
```

How the tail travels per target (all automatic): Apple arm64 puts every tail argument on the stack, System V x86-64 sets `AL` on every variadic call, Microsoft x64 puts a tail float in both its XMM register and the integer slot.

## `va_list` parameters

A C function or callback that takes a `va_list` is a fixed-arity function with an ABI-typed parameter. Mach forwards one and never reads or makes one.

```mach
use std.types.size.usize;

#[abi_type("va_list")]
def VaList;

ext fun vsnprintf(buf: *u8, n: usize, fmt: *u8, ap: VaList) i32;

#[convention("platform")]
pub def LogCallback: fun(i32, *u8, VaList) i64;

# a c logging callback forwards its arguments once
pub fun trace(level: i32, text: *u8, args: VaList) i64 {
    var buf: [512]u8;
    ret vsnprintf(?buf[0], 512, text, args)::i64;
    # wrong: val saved: VaList = args;   -> abi_type.opaque
}
```

| Allowed | Refused with `abi_type.opaque` |
|---|---|
| a parameter, passed on to a C function | a local (`val saved: VaList = args;`), a field, a global, a result, `*VaList`, an array of it, a cast either way |

`#[abi_type]` takes only `"va_list"` (`abi_type.unknown` otherwise) and a bodyless `def` (`def V: ptr;` is `abi_type.has_body`). A target with no `va_list`, as `vulkan-spirv`, refuses the declaration with `abi_type.unavailable`. `$size_of(VaList)` reads the target's size. A forwarded `va_list` is spent, as in C: forward it once.

## Pointers, strings and memory

- A string literal is a NUL-terminated `*u8` in static data and passes to `const char *` as is.
- A `[N]u8` initialized from a literal holds only the bytes written: write `"abc\0"` into `[4]u8` before handing its address to C.
- A `char *` C returns is a `*u8`. Read it with `std.types.string` (`str_len`, `str_equals`, `str_copy`). There is no length and `==` compares addresses.
- Address of an element: `?buf[0]`. Through a pointer to an array: `?xs[0][i]`. Never `p + i`.
- `ptr` converts to and from any `*T` implicitly, so a `void *ctx` lands in a typed local with `val w: *i64 = ctx;`.
- `nil` is the null pointer and the null function value.
- `char **argv` is `**u8`. `void **out` is `*ptr`.
- Memory C allocates is freed by C (`free`), and memory a std allocator gives is returned to it. Nothing crosses over on its own.

## Records, layout and aggregates

A `rec` lays its fields out in order with natural alignment padding, as a C struct does: `rec R { a: u8; b: i32; c: u8; }` has `b` at 4, `c` at 8, size 12. `#[packed]` removes all padding (a packed field's address is refused), `#[align(N)]` raises alignment. A vector member is the exception: Mach aligns a vector narrower than the register to one lane and a wider one to the register, and C aligns it to its whole size, so a record shared with C holds it in an `#[align(N)]` record of its own. Check a layout against the C header at compile time:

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

Passing and returning by value at a platform boundary follows the C convention. The caller owns any copy of a large aggregate, and the callee may overwrite it. A wide `rec` by value is fine: `ext fun consume(w: Wide) i64;`.

| Type | Boundary rule |
|---|---|
| `i128`/`u128` | `__int128`: register pair on System V, AAPCS64 and RISC-V. Refused in an `ext fun` on Win64, arm64ec and wasm, whose conventions state none |
| `f16`, `bf16` | `_Float16`, `__bf16` as clang places them. GCC for Windows places a scalar one as an integer, so declare the C side `float` there |
| 16-byte vector (`f32x4`) | `__m128`/`float32x4_t`: a vector register, by reference on Win64 |
| wider vector (`i32x8`) | the C `vector_size` rule: MEMORY on System V without `avx`, one `ymm` with `avx`, a caller copy on AAPCS64, RISC-V and Win64 |
| odd-sized vector (`f32x3`) | no C type exists, Mach passes a pointer to its storage. On Win64 its carrier is `struct { unsigned char bytes[12]; }` |

## Calling Mach from C

A Mach function named where a `#[convention("platform")]` function type is expected converts to it, so any non-generic function can be handed to C as a callback, including an instance `f[i64]`. A value of one convention never converts to the other, and a cast through `ptr`, an integer or `:~` is not checked. For C to call a Mach function by name:

| C side has | Mach side writes | Artifact |
|---|---|---|
| a `.so`/`.dll`/`.dylib` | `#[export]` + `#[symbol("name")]` on a `pub fun` | `kind = "shared"` |
| a `.a`/`.lib` | `#[symbol("name")]` on a `pub fun` (`#[export]` harmless) | `kind = "static"` |
| `.o` files | `#[symbol("name")]` | `kind = "object"` |
| a wasm module's exports | `#[export]` + `#[symbol("name")]` | `kind = "module"` |

`#[export]` also stands on a `pub val`/`pub var`. In a shared library every definition that is not exported is hidden: `STV_HIDDEN` and absent from `.dynsym` on ELF, absent from the export trie on Mach-O and from the export table on PE. Export one instance of a generic through a non-generic wrapper. A `#[thread]` var in a shared library uses initial-exec TLS. A static archive carries its `[link]` claims, so a Mach consumer that takes it by path restates none of them.

```mach
# file: src/lib/mlib.mach
use std.types.string.str_len;

# a c struct of two int32_t
pub rec Pair {
    a: i32;
    b: i32;
}

# sum of a pair, callable from c as mlib_sum
#[export]
#[symbol("mlib_sum")]
pub fun sum(p: Pair) i64 {
    ret p.a::i64 + p.b::i64;
}

# length of a c string, callable from c as mlib_len
#[export]
#[symbol("mlib_len")]
pub fun len(s: *u8) u64 {
    ret str_len(s)::u64;
}
```

```toml
[artifact.shared]
kind    = "shared"
entry   = "lib/mlib.mach"
out     = "{project.work}/lib/libmlib{artifact.suffix}"
targets = ["*"]

[artifact.static]
kind    = "static"
entry   = "lib/mlib.mach"
out     = "{project.work}/lib/libmlib_static{artifact.suffix}"
targets = ["*"]
```

```c
typedef struct { int32_t a, b; } Pair;
int64_t mlib_sum(Pair p);
uint64_t mlib_len(const char *s);
```

`cc use.c -Lout/linux-x86_64/debug/lib -lmlib` or `cc use.c out/linux-x86_64/debug/lib/libmlib_static.a` both link it. A shared library suffix is `.so`, `.dylib` or `.dll` by target, a static one `.a` or `.lib`, and no `lib` prefix is added: write it in `out`.

`#[weak("name")]` on a function with a body emits a link-time default that any strong definition of `name` (a `#[symbol("name")]` function, or one in a C or asm object) replaces. It refuses `ext` (`attribute.misplaced`), generics, and pairing with `symbol` or `inline("always")` (`attribute.conflict`). No signature is compared.

## Linking: `[link.X]` entries

An artifact lists entries in `link = [...]`. Each entry is one input. Its table key is its identity, the name `#[library("X")]` answers to.

```toml
[link.c]
source = "system"
name   = "c"
sys    = ["linux"]
arch   = ["*"]
abi    = ["*"]
```

| Key | Use |
|---|---|
| `source` | `"system"` (a library found by name), `"framework"` (a darwin framework), `"local"` (a file in the project) |
| `name` | library or framework name for `system`/`framework`, forbidden on `local`. A bare name (`"c"`, `"GL"`) is searched. A file name (`"kernel32.dll"`, `"/usr/lib/libSystem.B.dylib"`, `"@rpath/libMoltenVK.dylib"`) is taken as the loader name |
| `path` | file for `local`: `.o`, `.a`, `.so`, `.dylib`, `.dll`, `.lib` or a GNU linker script. Relative to the declaring project, templates allowed. Must exist or be a step's `out` |
| `dir` | a `framework` outside the system's, the directory holding `<name>.framework` |
| `sys`, `arch`, `abi` | required filter arrays: canonical values, `"*"`, or `[]` for none. All three must match the target |
| `kind` | for a bare-named `system` entry: `"shared"` (default) or `"static"`, with no fallback either way. `"module"` is a wasm import module |
| `symbols` | symbols this entry provides that no `ext` declares, as source names without a prefix |
| `export` | `true` carries the entry to every project that depends on this one |
| `include` | `"always"` (default) or `"referenced"`: name the library in the image only when something imports from it. A windows link refuses an `"always"` entry nothing imports from |
| `current_version`, `compatibility_version` | Mach-O load command versions, both or neither |

| Refusal | Key |
|---|---|
| a filter axis missing | `manifest.missing_required` |
| a filter axis as a bare string | `manifest.value_type` |
| `link = ["nosuch"]` | `link.unknown_table` |
| v6's `library = "..."` key | `manifest.removed_key` |
| a symbol listed twice in `symbols` | `manifest.duplicate_entry` |

How each kind links:

| Input | Links |
|---|---|
| `.o`, `.a`, `.lib` without import members | statically. An archive contributes only the members that resolve something |
| `.so`, `.dylib`, `.dll`, framework | dynamically, recorded by its loader name |
| a `system` shared entry on PE or Mach-O | from its claim: no file, SDK or import library is read, so windows and macOS cross-link from any host |
| a `system` entry on ELF or wasm | a file found by mink's search: each `-L`, the working directory, then the system's directories |

A static definition always wins over a same-named dynamic import. An executable that binds a shared library links `pie` or `dynamic`. No run path is recorded for a `local` shared library on linux, only its name, so the loader finds it by its own search (`LD_LIBRARY_PATH`) at run time.

### Per-platform providers

On ELF the loader searches every library, so `#[library]` only validates. PE and Mach-O bind each import to one library, so every import there needs an attribution, by `#[library]` or by a `symbols` claim. An unattributed one fails with `link.input_invalid` (`nothing defines _arc4random, and no claim names a library that provides it`). Pick the key per target with a constant under `$if`. Arms of one `$if` chain never conflict.

```mach
use std.types.size.usize;
use std.types.string.str;

$if ($mach.build.sys == $mach.sys.windows) {
    val LIBC: str = "ucrt";
}
$or ($mach.build.sys == $mach.sys.darwin) {
    val LIBC: str = "libsystem";
}
$or {
    val LIBC: str = "c";
}

#[library(LIBC)]
ext fun snprintf(buf: *u8, n: usize, fmt: *u8, ...) i32;
```

```toml
[link.c]
source = "system"
name   = "c"
sys    = ["linux"]
arch   = ["*"]
abi    = ["*"]

[link.ucrt]
source  = "system"
name    = "ucrtbase.dll"
include = "referenced"
sys     = ["windows"]
arch    = ["*"]
abi     = ["*"]
```

std exports entries a consumer may name without declaring them: `libsystem` (darwin's `/usr/lib/libSystem.B.dylib`) and, on windows, `kernel32`, `ws2_32`, `bcrypt`, `advapi32` and `synch`, each `include = "referenced"`. std has no linux libc entry: declare `[link.c]` yourself. A `#[library]` resolves against the artifact's own entries plus every `export = true` entry of its dependencies.

A vendored static archive leaves undefined references no Mach source declares (the Win32 calls inside `glfw3.a`). The entry that provides them claims them. A symbol is claimed once per link: two entries, or a claim and a `#[library]` that disagree, are refused naming both.

```toml
[link.kernel32]
source  = "system"
name    = "kernel32.dll"
symbols = ["Sleep", "CreateFileW", "CloseHandle"]
sys     = ["windows"]
arch    = ["*"]
abi     = ["*"]
export  = true
```

A darwin framework of the system's needs no SDK: `source = "framework"`, `name = "Cocoa"`. A shared `system` entry on darwin names an install name (`@rpath/libMoltenVK.dylib` or an absolute path), and a bare name there is refused. On windows a C object compiled with `dllimport` refers to `__imp_X`: attribute and import plain `X`, and never declare `__imp_X`.

### Vendored C through a step

A `local` path that matches a `[step.X]`'s `out` demands that step, so C sources compile only for targets the entry's filters select. A step runs `argv` with no shell and is cached by its declared `in`, arguments and `env`.

```toml
[link.geom]
source = "local"
path   = "{project.work}/obj/geom.o"
sys    = ["*"]
arch   = ["*"]
abi    = ["*"]

[step.geom]
argv = ["cc", "-c", "-O2", "-fPIC", "-o", "{project.work}/obj/geom.o", "vendor/geom.c"]
in   = ["vendor/geom.c"]
out  = ["{project.work}/obj/geom.o"]

[artifact.app]
kind    = "bin"
entry   = "bin/main.mach"
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["*"]
link    = ["c", "geom"]
```

A library that wraps vendored C marks the entry `export = true`, and its step then runs in each consumer's output tree. To link a shared library the same project builds, give the executable `need = ["artifact.<lib>"]` and a `local` entry whose `path` is `"{artifact.<lib>.out}"`, the library's output path. Another artifact that lists the entry in its `link` without that `need` is refused (`template.artifact_not_required`).

### Command line

```sh
mach build . path/to/libfoo.a            # an explicit object, archive or shared library
mach build . -L build/libs -l foo        # a shared library by name (-l never takes a static one)
mach build . -F vendor/frameworks        # a framework directory
mach build tool.mach --source std=dep/std --env gnu -l c    # an entry build linking libc
```

A bare argument is an input when it holds a `/` or ends in `.o`, `.a`, `.so`, `.dylib` or `.dll`, read against the working directory. `-l name` is a link entry named `name` for `#[library]`. Manifest and command-line inputs are both used.

### Undefined symbols

The link drops whatever nothing reachable from the entry refers to before it judges undefined symbols. A binding module may declare functions a provider lacks, and a program that never calls them links. One that does call an undefined import is refused at build:

```mach
ext fun nothing_defines_this() i32;

# links: nothing reachable calls this, so the import is never judged
pub fun never_called() i32 {
    ret nothing_defines_this();
}
```

Calling `nothing_defines_this` from `main` is refused with `link.input_invalid`: `the link refers to symbols nothing defines`, with a note naming the symbol.

## WebAssembly imports

On `wasm32` an import names the host module it comes from. An entry of `kind = "module"` is that module, by its key unless `name` says otherwise, and reads no file. `wasi` supplies `wasi_snapshot_preview1` for every unattributed import. Freestanding wasm supplies nothing, so every import there needs an entry. A `kind = "module"` artifact exports its `#[export]` functions and runs nothing on its own.

```mach
#[library("host")]
ext fun report(n: i32);

# the sum of two operands, the first reported to the host
#[export]
#[symbol("add")]
pub fun add(a: i32, b: i32) i32 {
    report(a);
    ret a + b;
}
```

```toml
[link.host]
source = "system"
kind   = "module"
sys    = ["freestanding", "wasi"]
arch   = ["wasm32"]
abi    = ["*"]

[artifact.adder]
kind    = "module"
entry   = "adder.mach"
out     = "{project.work}/bin/adder{artifact.suffix}"
targets = ["*"]
link    = ["host"]
```

## Worked example: libc on linux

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
ext fun strlen(s: *u8) u64;

#[library("c")]
ext fun printf(fmt: *u8, ...) i32;

#[library("c")]
#[symbol("fflush")]
ext fun flush(stream: ptr) i32;

#[library("c")]
ext var stdout: ptr;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val msg: *u8 = "hello from c";
    printf("\"%s\" is %lu bytes and starts with %c\n", msg, strlen(msg), msg[0]::i32);
    # prints: "hello from c" is 12 bytes and starts with h
    flush(stdout);
    ret 0;
}
```

Without the `flush`, the line is lost whenever `stdout` is not a terminal.

## Refusals

| Key | Meaning |
|---|---|
| `ext.fun_body` | an `ext fun` with a body |
| `ext.generic` | an `ext fun` with `[T]` or `$` parameters |
| `ext.data_initializer` | an `ext val`/`ext var` with an initializer |
| `ext.signature` | two declarations of one symbol state different Mach signatures (build) |
| `fun.bodyless` | a body-less `fun` that is not `ext` |
| `rec.ext`, `def.ext`, `use.ext`, ... | `ext` before anything but `fun`, `val`, `var` |
| `variadic.no_fixed_param` | `...` with no fixed parameter, in a declaration or a function type |
| `syntax.expected_name` | a bare `...` on a Mach function |
| `pack.bodyless` | a pack `va: ...` on an `ext fun` |
| `call.c_variadic_promotion` | a narrow integer, `f16`, `bf16` or `f32` in a variadic tail: cast it |
| `call.arity` | fewer arguments than the fixed parameters |
| `secret.variadic` | a `^T` in a variadic tail |
| `type.mismatch` | a callback or function value whose type differs, `...` included |
| `abi_type.opaque`, `abi_type.unknown`, `abi_type.has_body`, `abi_type.unavailable` | a `va_list` used as more than a forwarded parameter, a name but `"va_list"`, a def with a type, a target with no `va_list` |
| `attribute.requires` | `#[export]` on a declaration that is not `pub` |
| `attribute.misplaced` | `#[export]` on `ext` or a generic, `#[library]` on a non-`ext`, `#[weak]` on `ext` |
| `name.clash` | a module refers to another module's declaration by a symbol it defines (build) |
| `link.import_library` | `#[library]` names a loader name, or an entry not in the link (build) |
| `link.input_invalid` | an undefined symbol the kept code needs, an unattributed import on PE or Mach-O, a linux target with no `env` linking a system library, an input for another architecture (build) |
| `link.unknown_table` | an artifact's `link` names no `[link.*]` table |
