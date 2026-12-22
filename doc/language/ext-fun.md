# `ext fun` — external function

`ext fun` declares a function with C ABI as a forward reference — body-less.
The linker resolves the symbol at link time. Apart from an `#[intrinsic]`
function, an instruction of a target (see [gpu.md](gpu.md)) or one of mirl's
operations, atomics and fences included (see
[attributes.md](attributes.md#intrinsicowner-set-name--a-function-that-is-an-instruction-or-an-operation)),
this is the only body-less function form Mach allows.

## Grammar

```mach fragment
ext fun NAME(args) RET;
```

- No body block. The declaration ends with a semicolon. A body is refused with
  `ext.fun_body`.
- Each parameter and the result must be a type with a C meaning (see
  [Types with a C meaning](#types-with-a-c-meaning)), or the declaration is
  refused with `ext.type`.
- No type parameters and no `$` comptime parameters. Each instance would be a
  function of its own that no foreign library exports, so either is refused with
  `ext.generic`.
- `pub ext fun` exposes the import to other modules; without `pub`, the
  import is file-private.

## Examples

```mach
pub ext fun libc_write(fd: i64, buf: *u8, n: i64) i64;

ext fun strlen(s: *u8) i64;  # private, file-local
```

## C-variadic imports

A C function declared `int open(const char *, int, ...)` is **C-variadic**: its
parameter list ends in `...` and a call may pass further arguments the declaration
does not type. Spell it the same way:

```mach
ext fun open(path: *u8, flags: i32, ...) i32;
ext fun fcntl(fd: i32, cmd: i32, ...) i32;
```

- The `...` is a **bare** trailing marker written after the last fixed parameter.
  It is not a named parameter and has no type.
- **`ext` only.** A mach-bodied `fun` has no C-variadic form — its variadic is the
  comptime pack `va: ...`, an ordinary *named* parameter with an entirely different
  meaning (see [variadics.md](variadics.md)). In a non-`ext` parameter list a bare
  `...` is not a parameter, and the parser reports the missing parameter name
  (`syntax.expected_name`). The other way round, a pack on an `ext fun`
  (`ext fun f(va: ...)`) is refused with `pack.bodyless`, whose note names the
  C-variadic spelling.
- **At least one fixed parameter** must precede the `...`, as in C. Every psABI
  defines its variadic rule relative to the named arguments. `ext fun f(...)` is
  refused with `variadic.no_fixed_param`.
- Only the **call** side exists. Mach cannot *define* a C-variadic function: there
  is no `va_list` and no `va_arg`, so such a declaration cannot carry a body
  (`ext.fun_body`).

The declared parameters are the *fixed* arity. A call must supply all of them and
may supply any number of further arguments, including none. A call short of the
fixed arity is refused with `call.arity` (`expected at least 1 argument, found 0`).

### Naming the signature as a type

The same shape is spellable as a function **type**, so a C-variadic function can be
stored in a variable, passed as a callback, or held in a table:

```mach
ext fun printf(fmt: *u8, ...) i32;

def Printf: fun(*u8, ...) i32;

fun main() i32 {
    val p: Printf = printf;
    ret p("%d\n"::*u8, 42);
}
```

The `...` is part of the type's **identity**, not a modifier on it. `fun(*u8, ...) i32`
and `fun(*u8) i32` are different types and do not unify: a call through the first
places its tail by the target's variadic rule and a call through the second does not,
so mixing them would reach a C callee's `va_arg` with arguments laid out the ordinary
way — a wrong *value* at run time, not a link error. The same two rules as the
declaration apply: the `...` is bare and trailing, and at least one fixed parameter
must precede it.

An indirect call through such a type is checked and placed exactly as a direct one is;
the tail rule is read off the type, since no declaration is in view at the call.

### Arguments in the variadic tail

A tail argument has no declared parameter type to check against, so it is checked
against the C variadic contract directly. C applies **default argument promotions**
there: an integer narrower than `int` arrives as an `int`, and a `float` arrives as
a `double`. Mach inserts no implicit conversions anywhere and makes no exception
here. A narrow argument is **rejected** with `call.c_variadic_promotion`, naming
the cast:

```mach fragment
var c: u8  = 65;
var f: f32 = 1.5;

log(fmt, c);                 # error: write the cast `x::i32` or `x::u32`
log(fmt, f);                 # error: write the cast `x::f64`
log(fmt, c::i32, f::f64);    # correct
```

The first error reads ``error[call.c_variadic_promotion] `u8` is promoted to a
32-bit integer in a C-variadic argument. write the cast `x::i32` or `x::u32` ``.
A character literal is a `u8` and is refused the same way.

An argument of 32 bits or wider passes as written: `i32`/`u32`, `i64`/`u64`, `f64`,
any pointer, and a record or vector passed by value. A **secret** (`^T`) may not
enter a variadic tail: its arguments have no declared type for the value to stay
`^` in, and a secret reaches a public place only by an explicit declassification.
Write `:>T` to pass it. The refusal is `secret.variadic`.

A pack spread into the tail (`log(fmt, va...)` inside `fun f(fmt: *u8, va: ...)`)
is one tail argument per element. The template has no element types to check, so
each instance checks its own at the spread with both rules above, and reports at
the call that formed the instance, pointing into the body at the spread.

### Per-target argument passing

The fixed parameters always follow the target's ordinary calling convention. The
*tail* is where targets differ:

| Target | Variadic tail |
|--------|---------------|
| **Apple arm64** (`darwin` + `aarch64`) | **Every** tail argument is passed on the **stack**, naturally aligned with an 8-byte minimum. There is no register phase at all — not for integers, not for floats. |
| **Other AAPCS64** (`linux` + `aarch64`) | Ordinary rule: register-then-stack, exactly as for a named argument. |
| **System V x86-64** (`linux` / `darwin` + `x86_64`) | Ordinary rule, plus `AL` set to the number of vector registers the call uses. It is set for **every** call to a C-variadic callee, including one whose tail is empty. |
| **Microsoft x64** (`windows`) | Ordinary rule. A tail float rides **both** its XMM register and the integer register of the same positional slot, since a `va_arg` reader walks only the integer slots. Vectors follow the extent-based carrier mapping below. |

A tail argument keeps its *form* on every target: a record too large to pass by
value is still passed by reference, and only the hidden pointer's location moves.

The *fixed* parameters diverge on Apple arm64 too, on a separate axis: a fixed
argument that lands on the stack there takes its **natural size and alignment**,
where AAPCS64 rounds every stack argument up to an 8-byte slot. Past the eight GP
registers, `(…, int i, short j, long long k)` occupies `[sp+0]`, `[sp+4]`, `[sp+8]`
on `darwin-aarch64` and `[sp+0]`, `[sp+8]`, `[sp+16]` on `linux-aarch64`. A record
that is not a homogeneous float or vector aggregate is the exception: Apple arm64
gives it a slot aligned to at least 8 bytes and rounded up to a multiple of 8, as
AAPCS64 does. Mach applies each target's own rule, so nothing in a declaration has
to say which one is in force.
Note only that Apple's two rules genuinely differ from each other: the variadic tail
in the table above keeps its 8-byte minimum on the very target where a fixed argument
does not.

Apple arm64 is the reason this form exists. The obvious workaround — declaring the
call at its fixed arity, `ext fun open(path: *u8, flags: i32, mode: u32) i32` —
works on Linux and on x86-64 and is **silently wrong** there: the fixed-arity
lowering puts `mode` in `x2` while libSystem reads it off the stack, so the callee
sees an uninitialized value. That is a wrong value, not a link error and not a
crash. Mach cannot detect the mistake, because nothing in a fixed-arity declaration
says the callee is variadic — so **declare every C-variadic callee with `...`**, on
every target.

## `va_list` parameters

A C function may take a `va_list` as an ordinary **fixed** parameter. The common
shape is a logging callback:

```c
typedef void (*TraceLogCallback)(int logLevel, const char *text, va_list args);
void SetTraceLogCallback(TraceLogCallback callback);
```

That is a fixed 3-arity function. It has no `...` in it, and binding it needs
nothing from the C-variadic form above — only a parameter type that is ABI-correct
in the third slot. Declare that type with `#[abi_type("va_list")]` on a bodyless
`def`:

```mach
use std.types.size.usize;

#[abi_type("va_list")]
def VaList;

#[convention("platform")]
pub def TraceLogCallback: fun(i32, *u8, VaList) i64;

#[library("raylib")]
ext fun SetTraceLogCallback(cb: TraceLogCallback);

ext fun vsnprintf(buf: *u8, n: usize, fmt: *u8, ap: VaList) i32;

#[convention("platform")]
fun trace(level: i32, text: *u8, args: VaList) i64 {
    var buf: [512]u8;
    ret vsnprintf(?buf[0], 512, text, args)::i64;
}
```

The declaration carries no size of its own. The selected target declares what a
`va_list` is on that platform, and the same source text binds correctly on every
one of them. A target that declares none refuses the declaration by name rather
than guessing, with `abi_type.unavailable` (on `vulkan-spirv`: ``the `va_list` of
calling convention `shader` has no layout (mirl carries no convention of the
target)``).

### Mach can forward one and never read one

The whole scope is **forward-only**: receive an opaque token from C and pass it to
C. There is no `va_start`, no `va_arg`, no `va_end`, and no way to construct one.
Each of these is refused where it is written:

```mach fragment
val saved: VaList = args;   # refused: a local binding
rec Held { ap: VaList; }    # refused: a record or union field
var kept: VaList;           # refused: a global
fun make() VaList { … }     # refused: a return position
fun peek(ap: *VaList) { … } # refused: behind a pointer
val raw: ptr = args :~ ptr; # refused: a cast in either direction
```

Each is `abi_type.opaque`: ``a `va_list` cannot be read, constructed or stored.
receive it as a parameter and pass it to the C function that consumes it``. A
union field, a tag payload, an array parameter and a secret parameter are refused
the same way. So is a value of a type that stores one without spelling it in a
declaration: an instance of a generic whose argument puts it in a field, as
`Box[VaList]`, and an anonymous record. A generic function is held to the rules at
its type arguments, so `forward[VaList](args)` may take one as a `T`, and an
instance that returns a `T` may not.

Reading one needs `va_arg`, and mach cannot have `va_arg`: it has no runtime
variadics, so it has no callee that walks its own argument tail. That is not a gap
waiting to be filled. Constructing a `va_list` is only meaningful for such a
callee, and mach never needs to originate one — it would call `printf` rather than
`vprintf`.

One further rule comes from C rather than from mach: **a forwarded `va_list` is
spent.** Handing one to a function that reads it leaves its value indeterminate,
exactly as in C, and what actually happens differs per platform — under AAPCS64 the
type is a composite the caller copies, so each callee walks its own; under System V
x86-64 it is a pointer into shared state that the callee advances. Forward it once.

### Why the type is declared per target

`va_list` is the one C type mach binds whose shape cannot be written down portably:

| Target | `va_list` in a parameter slot |
|--------|-------------------------------|
| **System V x86-64** | `__va_list_tag[1]`, an array type, so a parameter decays to one pointer |
| **Apple arm64** | `char *` |
| **Microsoft x64** and **Windows arm64** | `char *` |
| **RISC-V**, every ABI | `void *` |
| **WebAssembly** (`wasi-wasm32`, `freestanding-wasm32`) | `void *` |
| **AAPCS64 linux** | a 32-byte, 8-aligned composite |

On every row but the last, spelling the parameter `ptr` is already ABI-correct. On
AAPCS64-linux it is not, and the way it fails is the reason this type exists rather
than a documented caveat: AAPCS64 passes a composite over 16 bytes indirectly, with
the **caller** owning the copy, so a `ptr` forwards the received pointer instead of
a fresh copy and the next callee advances the caller's list. That usually appears to
work, which is worse than failing.

## Types with a C meaning

A foreign function is called by the target's C convention, so each parameter
and the result of an `ext fun` is a type C has:

- an integer of up to 64 bits, and `u128` or `i128` where the target's C
  convention states `__int128` (see
  [128-bit integers](#128-bit-integers-and-__int128)),
- a float, `f16` and `bf16` included where the target's C has a 16-bit float
  (see [`f16` and `_Float16`](#f16-and-_float16)),
- a pointer or a function,
- a vector, or an `#[abi_type]` such as `va_list`,
- a record or union of those, whose fields may also be arrays of them, as a C
  struct holds an array member.

Everything else is refused at the declaration with `ext.type`:

- a tag, or a record or union holding one, an instance of a generic tag such
  as `opt[T]` included. A tag's layout is mach's own, so pass its parts, or the
  tag by pointer.
- an integer wider than the convention states: `u256`, `i256`, `u512` and
  `i512` on every target, and `u128` and `i128` where the convention states no
  128-bit integer, or a record or union holding one.
- `f16` and `bf16` on wasm, or a vector, record or union holding one.
- an array by value, `^[N]T` as much as `[N]T`. C passes an array parameter as a
  pointer to its first element, so take `*T` or `*[N]T`, or wrap the array in a
  record.

```mach fragment
ext fun c_area(s: Shape) f64;      # ext.type when Shape is a tag
ext fun c_sum(v: [4]i32) i32;      # ext.type: take *i32
ext fun c_sum(v: *i32, n: i64) i32;
```

A pointer to any type is a pointer, so the check does not look through it.

## Aggregate arguments and the caller's copy

**The caller owns the copy**, on every convention and on every call edge. An
aggregate too large for registers is passed as the address of a copy the caller
allocates on AAPCS64, under the RISC-V psABI and under the Microsoft convention, and
in the outgoing stack area under System V. The callee treats that memory as its own
parameter and may overwrite it; nothing copies again at entry:

```mach
rec Wide { a: i64; b: i64; c: i64; d: i64; }
ext fun consume(w: Wide) i64;
```

This holds under both of mach's conventions, its own and the platform's (see
[attributes.md](attributes.md#conventionname--calling-convention)). At a platform
boundary, such as a callback C invokes or an exported symbol reached by `dlsym`,
a C caller and a mach caller hand a mach callee the same thing, and a C callee and
a mach callee do the same thing with it. A mach callee copies nothing at entry: a
second copy of every such argument would be wasted, since the caller already owns
one.

What the language guarantees on top of the convention is the capture point, not a
second copy: reading an aggregate captures its value where it is read, so a later
argument cannot change what an earlier one passed
(see [expressions.md](expressions.md)).

## 128-bit integers and `__int128`

`u128` and `i128` are C's `unsigned __int128` and `__int128` wherever the
target's C convention states that type: 16 bytes, 16-byte aligned, low half
first in memory. Each convention passes them the way its C compilers do, and
mach follows the convention rather than a rule of its own:

| Convention | Argument | Return |
|---|---|---|
| System V x86-64 | two consecutive integer registers (`rdi:rsi`, ... `r8:r9`); when fewer than two are left the whole value goes to the stack, never split | `rax:rdx` |
| AAPCS64 | the register number is rounded up to even and the value takes that pair (`x0:x1`, `x2:x3`, ...); a skipped register is not reused (C.10). When fewer than two are left the remaining registers are given up and the value goes to the stack, 16-byte aligned (C.11) | `x0:x1` |
| RISC-V LP64 | two consecutive argument registers; with one left, that register carries the low half and the stack the high half; with none, the stack | `a0:a1` |
| Win64 | a pointer to a caller-owned, 16-byte-aligned copy, in the argument's positional slot, like every other 16-byte object | `XMM0`, low half in the low 64 bits |

Microsoft's x64 convention has no 128-bit integer (MSVC has no such type), and
neither has the basic C ABI of wasm, so an `ext fun` taking or returning one is
refused with `ext.type` on Win64 (`windows-x86_64`, `uefi-x86_64`),
`windows-arm64ec` and wasm. A mach function of the platform convention still
passes one there, by the Win64 row, which is the convention GCC (mingw-w64) and
Clang share: LLVM 18 made
`i128` match `__int128` ("Changes to the X86 Backend", LLVM 18.1 release
notes), and the Clang change that gave `fp128` the same treatment describes it
as "identical to `i128`" and "the same as GCC": passed on the stack by
reference and returned in `xmm0` ([llvm/llvm-project#115052][115052]). Each row
was taken from a clang `-O0` probe.

The mach side of a 128-bit return on Win64 goes through a 16-byte frame slot:
the two lanes are stored and `XMM0` is loaded from it (`movups`), because no
x86-64 move carries 128 bits between the integer and the vector bank. The
caller reverses it. That is the same price a 16-byte vector pays on Win64.

[115052]: https://github.com/llvm/llvm-project/pull/115052

## `f16` and `_Float16`

`f16` is C's `_Float16` at every boundary, and a record or array holding `f16`
is the C record or array holding `_Float16`. Every convention mach has passes it
as the float it is, two bytes wide, the way GCC and clang do:

```mach
# _Float16 scale(_Float16 x, _Float16 k);
ext fun scale(x: f16, k: f16) f16;

pub rec Vertex {
    pos: [3]f16;
    u:   f16;  # a C struct of four _Float16
}
```

| Convention | Argument | Return | As a record member |
|---|---|---|---|
| System V x86-64 | SSE class: the low 16 bits of the next xmm register, the stack past xmm7 | `xmm0` | a float in its eightbyte, so an eightbyte holding only floats is SSE |
| Win64 | the xmm register of its positional slot, the stack past the fourth slot | `xmm0` | no change: a record of 1, 2, 4 or 8 bytes rides its integer slot |
| AAPCS64 | the next `h` register, the stack past `v7` | `h0` | a two-byte member of a homogeneous float aggregate, so up to four `f16` ride `h` registers |
| RISC-V `lp64d`, `lp64f`, `ilp32d`, `ilp32f` | the next `f` register, NaN-boxed to its width, and by the integer rule once they run out | `fa0` | a float leaf of the two-leaf rule |
| RISC-V `lp64`, `ilp32` | the integer rule, as a `u16` | `a0` | an integer leaf |

The float registers above the 16 bits belong to nobody on System V, Win64 and
AAPCS64: mach writes zeros there and reads only the low 16 bits. The RISC-V
psABI boxes a float narrower than its register, so mach sets those bits to ones,
as clang does. The rule depends on the ABI, not on Zfh: without Zfh the value
still rides an `f` register.

The Win64 row is clang's. Mach's windows target is the Microsoft x64
convention, and MSVC has no half type, so clang is the only compiler for that
convention that has one. clang places `_Float16` the same way under
`x86_64-pc-windows-msvc` and `x86_64-w64-windows-gnu`. mingw-w64 GCC does not.
It places a scalar `_Float16` as it would a 2-byte integer: in the integer
register of its positional slot, and returned in `AX`. GCC's
`function_arg_ms_64` sends only `float` and `double` to an xmm register. So a
scalar `f16` crossing to or from code GCC built for Windows disagrees with mach.
On that side, declare the parameter or result as a `float` whose low 16 bits
are the `f16`, which GCC places where clang places the `_Float16`. `f16` record
members are unaffected, since a record of 1, 2, 4 or 8 bytes rides its integer
slot under both compilers.

SPIR-V has no C boundary: a SPIR-V function takes and returns an `f16` as a
value like any other.

wasm's basic C ABI has no 16-bit float and clang refuses `_Float16` there, so no
C code can match one and an `ext fun` taking or returning an `f16` is refused with
`ext.type`. Pass its bits as a `u16`, by `:~u16`, or its value as an `f32`. A mach
function still passes one to another.

Every other convention has a C type to match in a declared parameter or result. In
the C-variadic tail an `f16` is held to the rule for a `float`: the callee reads a
`double`, and mach inserts no implicit conversion, so the argument is refused with
the cast to write, `::f64` (see
[Arguments in the variadic tail](#arguments-in-the-variadic-tail)):

```mach error is promoted to `f64` in a C-variadic argument
ext fun printf(fmt: *u8, ...) i32;

fun show(h: f16) i32 {
    ret printf("%f\n"::*u8, h); # error: `f16` is promoted to `f64` in a C-variadic argument. write the cast `x::f64`
}
```

A vector of `f16` lanes is a vector like any other at the boundary and follows
[Vector arguments and the C ABI](#vector-arguments-and-the-c-abi) for its size:
on AAPCS64 an `f16x8` is arm_neon.h's `float16x8_t` and an `f16x4` its
`float16x4_t`, each in the next `v` register.

## `bf16` and `__bf16`

`bf16` is C's `__bf16`, and every row and rule of
[`f16`](#f16-and-_float16) above holds for it with `__bf16` in place of
`_Float16`, wasm's refusal included, since each convention gives the two types one
treatment:

- the System V x86-64 psABI gives `__bf16` "the same size, alignment, parameter
  passing and return rules as `_Float16`",
- the RISC-V psABI gives it "the same parameter passing and return rules as for
  `_Float16`",
- AAPCS64 makes both the half-precision fundamental type,
- on Win64 clang places both alike, under the MSVC and the MinGW triple.

AAPCS64 does not distinguish the two formats in a homogeneous float aggregate, so a
record of an `f16` and a `bf16` is one and rides two `h` registers.

In a C-variadic tail a `bf16` is refused with the cast to write, `::f64`, as an
`f16` is. A `bf16x8` is arm_neon.h's `bfloat16x8_t`, and a `bf16x4` its
`bfloat16x4_t`.

## Symbol name

The declaration names a C declaration, so its linker symbol is whatever the
target's C toolchain emits for that identifier. On Linux and Windows that is the
name as written; on Darwin the C ABI prefixes an underscore, so `ext fun
mad_open` binds the `_mad_open` a C object there defines. You write the C name
either way — the prefix is never spelled in source.

Override the symbol outright with the `symbol` attribute:

```mach
#[symbol("write")]
pub ext fun libc_write(fd: i64, buf: *u8, n: i64) i64;
```

An overridden name is the C name, and the target's C symbol prefix is applied
to it just as it is to a declaration's own name: `#[symbol("write")]` binds the
`_write` a Darwin object carries and the `write` it carries elsewhere, and
`#[symbol("main")]` defines the entry every target's runtime calls. Writing the
prefix yourself does not work: on Darwin `#[symbol("_write")]` binds `__write`.
The prefix is only ever added, never stripped, as for a manifest claim. Inline
asm names the object symbol, so it spells the prefix (`call _main` on Darwin).

Common reasons to rename:

- The C name (e.g. `write`) would shadow other things in your namespace.
- The target's calling convention or ABI decorates symbol names and you
  need to match the decorated form.

## One symbol, one signature

A module may declare a function it also defines, by giving the `ext fun` and the
definition one symbol. Its object holds one function under that symbol, so every
`ext fun` of the symbol states the definition's signature, and two `ext fun`s of one
symbol state the same one. A pair whose signatures differ is refused with
`ext.signature` at the later of the two, with the earlier one pointed at:

```mach error which `sink` defines as `fun(i64, ptr) i64`
#[symbol("sink")]
fun sink(a: i64, p: ptr) i64 {
    ret a + (p :~ i64);
}

#[symbol("sink")]
ext fun c_sink(a: i64, p: *u8) i64; # error: `c_sink` declares the symbol `sink` as `fun(i64, *u8) i64`, which `sink` defines as `fun(i64, ptr) i64`. an `ext fun` states the signature of the definition it names
```

The signature is the Mach function type: the parameter types in order, the result
type and whether a C-variadic `...` ends it. Parameter names are no part of it, an
alias is the type it names, and a constant-time mode is no part of it either, since
a declaration with no body states none. It is never what the types lower to: `*u8`
and `ptr` differ although both are one pointer, and so do `VaList` and `ptr`, which
are both one pointer on System V x86-64 and differ on AAPCS64 linux. Deciding on the
Mach types keeps one answer for one source on every target.

The rule holds within one module, and across every module of an artifact that a
target compiles whole as one unit, as SPIR-V does (see [gpu.md](gpu.md)), since
those modules also become one object. Modules compiled apart each hold their own
declaration, and the link joins them by name.

## One symbol, one meaning

The rule above holds what a module states for one symbol to one signature. Beside
it stands a rule for what a module refers to by a symbol. A module that defines a
symbol refers to no other module's declaration by it, since its object holds one
function or global under the name and the reference would reach the module's own
definition, never the declaration it names. The reference is refused with
`name.clash`, with the module's definition and the other module's declaration
pointed at:

```mach fragment
# file: src/other.mach
#[constant_time("soft")]
pub fun gsoft[T](a: ^T) ^T {
    ret a + 3;
}

# file: src/evil.mach
#[symbol("example.other.gsoft$u64")]
pub fun evil(a: u64) u64 {
    ret a + 1000;
}

# file: src/main.mach
use example.other;
use example.evil;

# this module's object holds its own copy of `other.gsoft[u64]`, under that symbol
#[constant_time("soft")]
fun f(a: ^u64) ^u64 {
    ret other.gsoft[u64](a);
}

fun g(n: u64) u64 {
    ret evil.evil(n); # error: `example.evil.evil` has the symbol `example.other.gsoft$u64`, which this module defines as an instance of `example.other.gsoft`. a module refers to no other module's declaration by a symbol it defines
}
```

What a module defines is each function and global it declares with a body, each
test, and each instance or copy its object compiles, including an instance made
only because another instance it compiles calls it. Either may come first in the
module. Its own `ext fun` of its own definition means the definition, and the rule
above holds the two to one signature. Another module's declaration is a second
meaning even when it is an `ext fun` stating the same signature, and even where the
link would bind it to this module's definition. A module that defines nothing under
the symbol may refer to other modules' declarations of it, and the link decides what
it names. The modules a target compiles whole as one unit count as one module.

A `#[weak]` definition takes no part in the rule, either as the module's own
definition or as the declaration referred to: a weak definition is replaced at link
by the definition another module gives, so it is not this module's meaning of the
symbol. A module may define a default and call another module's replacement of it,
or the reverse, and the link binds the two (see
[attributes.md](attributes.md#weakstr--a-definition-as-a-link-time-default)).

An `ext fun` naming another module's definition is not checked against it. Where
its signature differs, the source is wrong about the definition, and every call
goes through the `ext fun` as written, at every optimisation level.

The refusal comes from a build, not from `mach check`, because the instances a
module's object compiles are known only once the object is made.

## Library attribution

On a two-level dynamic format — PE (Windows) or Mach-O (Darwin) — the `library`
attribute pins an `ext` import to the dependency that exports it:

```mach
#[library("ws2_32")]
ext fun WSAStartup(ver: u16, data: *u8) i32;
```

- The value names a link dependency by its identity: the table key of a
  `[link.X]` entry, `X`, or the `name` of a command-line `-l name`. A loader
  name (`libfoo.so.3`, an `LC_ID_DYLIB` install name, or `foo.dll`) does not
  bind: an import attributed to the loader name of an entry is refused
  (`import '<sym>' is attributed to '<loader>', the loader name of link entry
  '<key>'. #[library] names a link entry by its table key, so write
  #[library("<key>")]`). An import that a linked import library declares is
  attributed to the key of the entry that links that import library, never to
  the DLL name the import library records. The named library **must** be
  among the link's dependencies; pinning to one that is not is a hard link error
  (`import '<sym>' pinned to library '<lib>' not among the link's dependencies`),
  never a silent fallback. A key that equals a different dependency's loader
  name is rejected as ambiguous.
- An `ext` import with no `library` is unattributed. PE and Mach-O require every
  dynamic import to identify its provider, so an unattributed import is a hard
  link error on those targets.
- A symbol with **no `ext` declaration at all** — one a linked static archive
  leaves undefined — has nothing to carry `#[library]`. Its provider is named from the
  manifest instead, by the `symbols` key on the `[link.X]` entry that supplies
  it; see [manifest.md](manifest.md#linkname--link-requirements). The two
  declarations write the same attribution, so a symbol may be claimed only once.
  A claim is spelled like the source name, not like the object symbol: both routes
  key on the link name, and Mach applies the target's C symbol prefix to the
  manifest name just as it does to a declaration's.
- "Only once" is checked across every declaration, and two `#[library]`
  attributes are no exception. Two `ext` declarations that resolve to the same
  link name but name different libraries are a hard error identifying both
  (`import '<sym>' is attributed to library '<a>' by declaration '<d>' in module
  '<m>' and to library '<b>' by declaration ...`), so which library the import
  table names never depends on module load order. Two declarations naming the
  *same* library are accepted: they name one provider, which is what a shared
  binding declared in two modules does.
- Declarations under **different arms of one `$if` chain** are exempt, because no
  target selects both arms, so they never both apply. A target-conditional
  attribution is written the obvious way and is not a conflict.

`library` composes with `symbol`: the rename sets the imported symbol's name,
`library` sets the dependency it is imported from. On one decl the import is emitted
under the renamed symbol within the named library.

```mach
# imported as `socket` from the ws2_32 entry, called as `ws2_socket` in Mach
#[library("ws2_32")]
#[symbol("socket")]
ext fun ws2_socket(af: i32, kind: i32, proto: i32) i64;
```

A linked Windows COFF object compiled with C/C++ `dllimport` commonly refers to
`__imp_X`, the address of X's Import Address Table cell, instead of calling X
directly. The PE linker applies X's normal `#[library]` or manifest `symbols`
attribution, emits the undecorated loader import X, and resolves the object
reference to that IAT cell. If another object also refers to X directly, both
spellings share one import and one IAT entry; do not declare or map `__imp_X` as
a separate export.

`__imp_X` names that IAT cell, which the import table synthesizes — it is never
itself an export, so no library provides a symbol under that name. An import
whose loader-facing name still carries the prefix is a hard link error naming the
export it denotes, not something the image is allowed to carry: such an image
links clean and fails only when Windows loads it, with a missing-entry-point
error. Attribute and import the undecorated `X`; every `__imp_X` reference
resolves to its address cell from there.

On a format whose loader resolves imports by global search (ELF), an import is
not bound to a single dependency, so `library` has no effect on the emitted
binary — the value is still validated against the link's dependencies, but every
dependency is searched at load time regardless.

On wasm an import names the module its host supplies it from. `library` naming a
`[link.<key>]` entry of `kind = "module"` imports the function from that module,
under its link name (see [manifest.md](manifest.md#import-modules)). An import no
entry attributes comes from the module the system supplies, `wasi_snapshot_preview1`
on `wasi`. A freestanding `wasm32` target's system supplies none, so there an import
nothing defines and no entry attributes is a hard link error naming the function.

```mach
# imported as host.report by a module of a freestanding wasm32 target
#[library("host")]
ext fun report(n: i32);
```

## Vector arguments and the C ABI

At a platform boundary a 128-bit vector (`f32x4`, `i32x4`, …) follows the target's
**C** vector convention, so a call is bit-compatible with a C `__m128` parameter:

- **x86_64-windows (Microsoft x64):** the caller passes each vector argument **by
  reference** — it stores the vector to a 16-byte-aligned temporary and passes that
  temporary's address in the parameter's integer register (RCX/RDX/R8/R9) or, once
  those are exhausted, on the stack. A variadic vector argument is passed the same
  way. Vector **returns** ride XMM0, which both conventions already agree on.
- **Every other target** (System V, AAPCS64, RISC-V lp64d): a vector rides a vector
  register, which is what the convention says and what a boundary-free call would do
  anyway.

A vector **wider** than the target's vector register (`i32x8`, `f32x16`, …)
follows the C rule for a vector of that size on each convention, so a call is
bit-compatible with a C `int __attribute__((vector_size(32)))` parameter:

- **System V x86-64** (`linux` / `darwin`): the psABI makes a vector wider than
  the vector registers the target declares **MEMORY** class. As an argument its
  bytes are placed on the stack at its C alignment, its size (32 for `i32x8`, 64
  for `i32x16`), and it takes no register. As a result it is returned through the
  hidden result pointer, as gcc does. clang (Apple clang included) returns such a
  vector in `xmm0` and `xmm1` instead, against the psABI, so a C function built by
  clang that returns one disagrees with mach; declare the C side's result as a
  record of the same size, which clang returns as MEMORY. Apple clang also places
  such a vector *argument* on the stack at 16 bytes rather than at its C
  alignment, so it disagrees with mach wherever the vector's stack offset is not
  already a multiple of its size; on darwin declare the C side's argument as a
  record of the same size with `__attribute__((aligned(32)))` (or the vector's
  size), which Apple clang places as the psABI places the vector. Mach follows the
  psABI on darwin as on linux.
- **System V x86-64 with `avx`** (`x86-64-v3` and up): the vector register is
  `ymm`, so a 32-byte vector (`i32x8`, `f32x8`, `f64x4`) is SSE class and rides one
  `ymm` register, as an argument and as a result, which is what gcc and clang do at
  `-mavx`. Once the vector registers are used up it goes on the stack at its C
  alignment. A 64-byte vector is still wider than the register and MEMORY class, as
  above. A vector whose lanes compute at 256 bits there (every lane under `avx2`,
  the float lanes under `avx` alone) travels whole in its `ymm` register. An
  integer vector under `avx` without `avx2` computes on 128-bit halves, so it moves
  between `ymm` and its memory image with `vmovdqu`, and the function runs
  `vzeroupper` once the value has left the register (after storing incoming `ymm`
  arguments, and after storing a returned `ymm` value). A function that holds a
  value in a `ymm` register runs `vzeroupper` before each call and return that
  passes none in one, so the 128-bit instructions outside it do not pay for a
  dirty upper half. A call that places an argument above the 16-byte stack
  alignment realigns the caller's stack pointer to that argument's alignment, as
  the psABI requires of the argument area.
- **x86_64-windows (Microsoft x64):** the carrier table under [Windows vector
  carriers](#windows-vector-carriers): a pointer to a caller copy, and
  caller-provided result storage.
- **AAPCS64 and RISC-V lp64d:** C treats the vector as a composite larger than two
  registers: a pointer to a caller copy for an argument, and the indirect-result
  register for a return. Mach does the same.

The width that decides "wider" is the vector register the target declares under its
selected extensions: 16 bytes on every target mach has, and 32 on System V x86-64
once the target selects `avx`. Microsoft x64 passes a 32-byte vector by reference
whatever the extensions, so `avx` changes nothing there.

A size no C vector type has has no C rule to follow: C's `vector_size` takes a
power of two, so `i32x5` (20 bytes) and `f32x6` (24 bytes) have no C counterpart.
Mach keeps its own placement for such a vector on every target: a pointer to
its storage for an argument, and the indirect-result pointer for a return.

Every edge of the platform convention marshals the same way: a direct call to a
declared `ext fun`, a call to a `#[symbol]` or `#[export]` function, and a call
through a `#[convention("platform")]` function *pointer*. A mach function named
where such a type is expected is converted to it, so it is callable from C (see
[attributes.md](attributes.md#conventionname--calling-convention)).

## Linking external objects

An `ext fun` is only a forward reference — its definition must be supplied at
link time, either **statically** by an external precompiled object/archive or
**dynamically** by a shared library bound at load time. Provide those inputs to
`mach build` either on the command line or through the project manifest. An
undefined `ext` symbol that no static object defines and no shared library can
bind is a link error when code the link keeps refers to it. The link drops what
nothing reaches from the program's roots before it judges undefined symbols, so
an `ext fun` called only from functions nothing calls needs no definition: a
binding module may declare functions a given provider lacks, and a program that
never calls them links without them.

### Command line

C-toolchain-style flags, consumed by `mach build`:

```sh
# explicit object / archive / shared-library path
mach build . path/to/libfoo.o
mach build . path/to/libfoo.a
mach build . path/to/libfoo.so
mach build . path/to/libfoo.dylib
mach build . foo.dll

# search dir + library name, found by mink as a shared library
mach build . -L build/libs -l foo

# link against a system shared library (libc) dynamically
mach build . -l c
```

- A bare argument that contains a `/`, ends in `.o` (object) or `.a` (archive),
  or names a `.so`, `.dylib`, or `.dll` is treated as an explicit input. A
  relative path is read against the working directory, where it was typed, and
  nowhere else. A manifest's `local` path is anchored at the project that
  declares it instead (see
  [manifest.md](manifest.md#linkname--link-requirements)). Any other argument
  after the project is refused, since a library named without a path is
  `-l <name>`.
- `-l <name>` is handed to mink's library search, which finds it as the link
  runs. The directories are each `-L <dir>` in order, then the working
  directory, then the system's library directories the target's host row in
  mink's catalog states. A `-l` name is a shared library and nothing else: a
  static library is skipped, and a search that finds no shared library is
  refused. Link a static library by its path, or by a `[link.X]` entry with
  `kind = "static"`. mach keeps no search of its own. `-L` and `-l` may each be
  repeated.
- `-F <dir>` adds a framework directory, searched for a `framework` entry's
  bundle ahead of the system's framework being linked from its claim (see
  [manifest.md](manifest.md#frameworks)). It may be repeated.
- A library is searched for by name only where the target's environment
  provides system libraries. On Linux that is `env = "gnu"` in the target, or
  `--env gnu` on an entry build. A target that states no `env` refuses `-l c` (``the target states no environment that provides system libraries, so
  `c` has nowhere to be found (linux)``).

### Manifest

Artifacts name typed `[link.X]` requirements. Use `system` for a named library,
`framework` for a Darwin framework, or `local` for an object/archive/shared
library path. A `system` entry naming a library by a bare name is shared unless
it says `kind = "static"`, with no fallback in either direction (see
[manifest.md](manifest.md#linkname--link-requirements)). Filters select the
applicable target:

```toml
[link.foo-unix]
source  = "system"
name    = "foo"
sys      = ["linux", "darwin"]
arch     = ["*"]
abi     = ["*"]
export  = false

[link.foo-win]
source  = "system"
name    = "foo.dll"
sys      = ["windows"]
arch     = ["*"]
abi     = ["*"]
export  = false
```

The entries are mutually exclusive, so the binding selects the key with a
constant under `$if` and writes one attribution:

```mach
use std.types.string.str;

$if ($mach.build.sys == $mach.sys.windows) {
    val FOO: str = "foo-win";
}
$or {
    val FOO: str = "foo-unix";
}

#[library(FOO)]
ext fun foo_init() i32;
```

Manifest and command-line inputs are both included; a name that cannot be
resolved is a hard error.

### Scope

Loose `.o` relocatable objects and static `.a` archives are linked **statically**.
An archive contributes only the members that define a symbol left undefined by
the objects and members before it, selected to a fixed point within that
archive, so a vendored archive costs the binary exactly the members it uses.
A shared `.so`, `.dylib`, framework,
or `.dll` is a **dynamic** dependency: its format-specific canonical loader name
is recorded and undefined `ext` functions become run-time imports. A file no
object format reads is read as a GNU linker script where the target's system
uses them, as glibc's `libc.so` is: its `GROUP` and `INPUT` entries enter the
link in order, and each file it names is checked for the link's architecture as
it is read. A file the link names that is for another architecture, a shared
library among them, is refused. A static definition always wins over a
same-named dynamic import.

## Callbacks

A function type C calls, such as a callback a C library takes, is the
platform's convention, so its alias is marked `#[convention("platform")]`. A
mach function named where it is expected converts to it. An `ext fun` is the
platform's, and one taking or returning a function type of mach's convention is
refused (`convention.boundary`). See
[attributes.md](attributes.md#conventionname--calling-convention).

```mach
#[convention("platform")]
def Compare: fun(ptr, ptr) i32;

ext fun qsort(base: ptr, count: u64, size: u64, compare: Compare);
```

## See also

- [fun.md](fun.md) — regular function declarations
- [val-var.md](val-var.md) — `ext val` / `ext var`, the data analogue (foreign data imports)
- [visibility.md](visibility.md) — `pub` and `ext` modifiers
- [attributes.md](attributes.md) — `symbol`, `library`, and other codegen attributes
- [variadics.md](variadics.md) — the comptime pack `...`, which is a Mach calling convention and not this one

## Windows vector carriers

The `win64` ABI maps a vector's lane bytes to the following C carrier. This
mapping applies to arguments, returns, and typed function pointers, including
calls between Mach functions. It is independent of the selected C compiler.

| Vector extent | C carrier | Arguments | Return |
|---|---|---|---|
| 2 bytes | `unsigned short` | integer register or stack slot | low 16 bits of `RAX` |
| 4 bytes | `unsigned int` | integer register or stack slot | low 32 bits of `RAX` |
| 8 bytes | `__m64` | integer register or stack slot | `RAX` |
| 16 bytes | `__m128`, `__m128i`, or `__m128d` | pointer to a caller-owned, 16-byte-aligned copy | `XMM0` |
| Any other extent `N` | `struct { unsigned char bytes[N]; }` | pointer to a caller-owned, 16-byte-aligned copy | caller-provided result storage |

Include `<mmintrin.h>` for `__m64` and `<emmintrin.h>` for the 128-bit intrinsic
carriers. The byte-array carrier has exactly `N` bytes and no trailing padding.
The result-storage pointer for an aggregate return occupies the first integer
argument position, shifting the other arguments by one position. The callee
returns that pointer in `RAX`.

Lane zero occupies the first bytes. Each lane keeps its little-endian integer
or IEEE floating-point bit representation. Carrier conversion copies bits,
without numeric conversion, lane widening, or padding between lanes. Signed
and floating-point lanes therefore use the same transport as unsigned lanes
of the same width. A C function can inspect or construct lane bytes with a
union or `memcpy`. Only the vector's `N` bytes belong to the value, even when
its argument temporary has additional alignment padding.

For example, `i16x4` uses `__m64`, `f32x4` uses a 128-bit intrinsic carrier,
and `f32x3` uses `struct { unsigned char bytes[12]; }`. The memory layout of
an enclosing Mach record is a separate contract from this function-boundary
carrier mapping.

A generic C extension such as `short __attribute__((vector_size(8)))` is not
a substitute for `__m64`: GCC and Clang assign that extension different Windows
argument and return conventions. Declare the carrier above at the boundary.
