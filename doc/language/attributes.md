# Attributes

An attribute attaches metadata to a declaration. It can provide source-use
notices or influence how the compiler emits the symbol: its linker name,
alignment, section placement, inlining, dynamic import attribution, constant-time
obligations, or exclusion from auto-vectorization.

Visibility (`pub` / `ext`) is separate. `#[export]` builds on `pub` and never
replaces it.

## Surface

An attribute is written as `#[...]`:

```
#[<name>]          # bare flag (e.g. naked)
#[<name>(args)]    # attribute with constant arguments
#[gpu.<name>(..)]  # an attribute of the GPU set
```

Every name is lowercase, with `snake_case` where it is several words. Only the
GPU set is dotted: it is a large domain that applies only to shader stages and
uses generic words such as `input` and `shared`.

> `#[...]` is the only attribute surface. A backtick is not a token: one
> outside a comment, a string literal or a character literal is a lexer error.

> One caveat the attribute form introduces: a line comment that begins `#[`
> (with no space) opens an attribute. Write such a comment with a separating
> space — `# [...]`.

## Grammar

```
#[deprecated]        # external uses warn
#[deprecated("msg")] # external uses warn with this message
#[testing]           # exists only for tests; omitted from ordinary builds
#[expect("key", ..)] # acknowledge the named warnings inside this declaration
#[symbol("name")]    # linker name override
#[weak("name")]      # a definition as a link-time default of that name
#[library("dep")]    # dynamic import attribution (ext only)
#[export]            # export from a shared library (pub only)
#[inline("always")]  # force inlining
#[inline("never")]   # forbid inlining
#[align(expr)]       # alignment; expr is a comptime integer
#[packed]            # lay a rec / uni / tag out with no padding (no arguments)
#[volatile]          # every access to a rec / uni / tag is a volatile access (no arguments)
#[section(".name")]  # place in a named object section
#[at(offset)]        # place a module global at an offset in the image
#[thread]            # one copy of a module var per thread (no arguments)
#[constant_time("soft")] # constant-time boundary; the mode is "soft" or "hard"
#[convention("platform")] # the calling convention a function or function type is called by: "mach" or "platform"
#[vectorize("never")] # opt out of auto-vectorization; "require" fails the build on a scalar loop, "uneven" runs the trips of an outer loop side by side
#[ifconvert("never")] # keep branches as branches, never turned into selects
#[naked]             # no prologue or epilogue; body as written (no arguments)
#[noreturn]          # control never comes back (fun, ext, or an asm statement; no arguments)
#[cold]              # the function is rarely called (fun or ext; no arguments)
#[result("fresh")]   # a promise of the pointer the result holds; the fact is "fresh"
#[param("n", "apart")] # a promise of the pointer parameter n for each call; the fact is "apart", "mut" or "ref"
#[pure]              # calls read and write no memory past the callee's frame (def of a function type, or ext)
#[relax("float-reassoc")] # a float relaxation this function's body permits, one per attribute
#[extension("a", "b")] # the function may use these instruction-set extensions
#[embed("path")]     # compile-time file embedding (val only)
#[intrinsic(tgt,set,name,...)] # the instruction or mirl operation this function is ("mirl" names every target, then its orderings)
#[handle(tgt,ctor,..)] # the target type this declares (bodyless def only)
#[abi_type("name")]   # a C type whose layout the target declares (bodyless def only)
#[gpu.stage("name")]     # GPU pipeline stage; makes the function an entry point
#[gpu.workgroup(x,y,z)]  # compute workgroup dimensions, constants or #[gpu.spec] vars (with #[gpu.stage("compute")])
#[gpu.depth("mode")]     # how a fragment stage's written depth bounds the raster's: "greater", "less" or "unchanged" (with #[gpu.stage("fragment")])
#[gpu.input(n)]          # shader interface input at location n (global only)
#[gpu.output(n)]         # shader interface output at location n (global only)
#[gpu.builtin("name")]   # pipeline built-in variable (global only)
#[gpu.uniform(set, bnd)] # descriptor-bound uniform block, read-only (global only)
#[gpu.storage(set, bnd)] # descriptor-bound storage buffer, read-write (global only)
#[gpu.storage(set, bnd, "readonly")] # the same buffer, with writes refused
#[gpu.storage(set, bnd, "writeonly")] # the same buffer, with reads refused
#[gpu.storage(set, bnd, "coherent")] # the same buffer, its writes visible across workgroups
#[gpu.sampler(set, bnd)] # descriptor-bound image / sampler handle (global only)
#[gpu.attachment(n)]     # input attachment index of a subpass input, beside its gpu.storage (global only)
#[gpu.push]              # push-constant block, read-only (global only)
#[gpu.spec(id)]          # specialization constant the host supplies (module var only)
#[gpu.shared]            # compute workgroup memory, zero when a stage starts (global only)
#[gpu.coherent]          # every access to a rec's storage is coherent across invocations (no arguments)
```

Attributes appear **before** the declaration they target, one per line or
space-separated on the same line. They attach to the immediately following
declaration only and do not bleed across declarations. Each attribute stands
at most once on a declaration: a second of the same name, with the same
arguments or others, is refused with `attribute.duplicate`. `param` and `relax`
repeat, each naming its own parameter or relaxation, and a second naming the
same one is refused the same way.

```mach fragment
#[inline("always")]
#[symbol("big")]
fun big(a: i64, b: i64) i64 { ... }

#[align(64)] #[symbol("g_lit64")]
pub var g_lit64: u8 = 7;
```

Each attribute is wrapped in its own clause: `#[<name>]` for a bare flag or
`#[<name>(args)]` for an attribute that takes arguments. Every argument is a
constant expression: a number is an integer, and every name, mode or path is a
string. No attribute takes a bare word. A mode is an argument of one
attribute, never a sibling attribute: `inline("never")`, not `noinline`.

### Constant arguments

Where an attribute takes a string or an integer, the argument is a constant
expression of that type, evaluated at compile time in the declaring module. A
literal is one. So is a `val`, one an `$if` arm selects, or one imported from
another module. An attribute's argument never depends on the build that
evaluates it, only on the constants in scope. `#[symbol]` gives the C name,
and the linker sees it with the target's C symbol prefix, as it sees an `ext`
declaration's name (see [`symbol`](#symbolstr--linker-name)), so the source
never spells Darwin's underscore. A `val` gated by comptime is how one
declaration names a different symbol per target.

```mach
$if ($mach.build.sys == $mach.sys.windows) {
    val SPIN: *u8 = "spin_win32";
}
$or {
    val SPIN: *u8 = "spin";
}

#[symbol(SPIN)]
pub fun spin() i64 {
    ret 0;
}
```

An argument that is not a constant expression, such as a `var` or a call, is
refused with `attribute.not_constant`, naming the attribute. A constant of the
wrong type is refused with `attribute.argument`.

A string argument is evaluated when the module loads where it can be, and
otherwise during type checking. A literal, a string `val` and a `val` an `$if`
arm selects are known when the module loads. A string only type checking can
compute, such as `$type_name(T)`, is known only once types are checked, and it
is accepted wherever nothing reads the attribute's strings before then:
`section`, `inline`, `vectorize`, `ifconvert`, `extension`, `intrinsic`, `handle`,
`abi_type`, `gpu.stage`, `gpu.depth` and `gpu.builtin`.

```mach
rec Packet { len: u32; }

#[section($type_name(Packet))]
pub var packets: u32 = 0;
```

The other string-taking attributes are read before type checking, or by the type
checking of another module, so each of their strings must be known when the
module loads: `symbol` and `weak` name what the link sees and `library` the
import's library, all registered as the module loads, `embed` names a file the
load reads, `deprecated` carries the notice every importer warns with,
`expect` names the warnings it acknowledges, `constant_time` gives the mode a
caller in another module relies on, `convention` the convention it calls by, and `gpu.storage` gives the access
qualifiers a shader in another module is checked against. Such a string computed
during type checking is refused with `attribute.not_constant`:

```
error[attribute.not_constant] the `symbol` attribute's arguments must be known when the module loads, and this one is known only once types are checked
```

## The attribute set

### `deprecated` / `deprecated(str)` — source-use notice

Marks a declaration deprecated. The optional argument is one constant string
carrying a message. Repeating the attribute, giving it more than one argument,
or giving it an argument that is not a constant string is an error. The attribute changes nothing about visibility, type identity, ABI or
codegen.

A use of the deprecated declaration from another source module warns at the
identifier, carrying the message. Value references, calls and type references
are covered, including through imports, re-exports and generic instantiation,
and each source site warns once even when a generic body is instantiated more
than once. The declaring module does not warn on its own uses, and an unused
import alone produces no warning.

```mach
# file: src/legacy.mach
#[deprecated("use replacement")]
pub fun old() i32 {
    ret replacement();
}

pub fun replacement() i32 {
    ret 1;
}

# file: src/main.mach
use example.legacy;

fun caller() i32 {
    ret legacy.old();  # warning: `old` is deprecated. use replacement
}
```

It applies to `fun`, `rec`, `uni`, `tag`, `def`, `val`, `var`, `use` and `fwd`
declarations, and to a tag case, where it is the only attribute a case accepts:

```mach
# file: src/reply.mach
#[deprecated("the whole tag")]
pub tag Old: u8 { empty; }

pub tag Reply: u8 {
    empty;
    #[deprecated("use fresh")]
    value: i64;
    fresh: i64;
}

# file: src/main.mach
use example.reply;

fun read(r: reply.Reply) i64 {
    if (sel r.value) { ret r.value; }  # both sites warn: tag case `value` is deprecated. use fresh
    ret 0;
}

fun make() reply.Reply {
    ret reply.Reply.value{1};  # construction warns too
}

fun stale() reply.Old {
    ret reply.Old.empty{};  # warning: `Old` is deprecated. the whole tag
}
```

A deprecated case warns at every external use that names it: `Reply.value{...}`
construction, the `sel place.value` test and the `place.value` payload place.
Descriptor forms that name no case in source (`Reply.[c]{...}`, `sel v.[c]`,
`v.[c]`) warn nowhere.

Notices follow imported symbols and re-exports. A `#[deprecated]` on a `use`
alias or a `fwd` re-export belongs to the forwarding module and replaces any
inherited notice for that exported name; a clean alias of the same canonical
definition keeps no notice. `test` blocks and comptime directives reject the
attribute because they declare no externally usable name.

### `testing` — test-only declaration

Marks a declaration as existing only for tests, giving a fixture the semantics
a [`test`](test.md) block already has. It takes no arguments and may appear
once.

A `#[testing]` declaration is resolved and type-checked in every build, so it
cannot rot, and a type error in one fails `mach build` as well as `mach test`.
It is omitted from IR and object files in ordinary builds and emitted under
`mach test`.

A reference to a `#[testing]` declaration is legal only from a `test` body or
from another `#[testing]` declaration, including its attributes. Any other
reference is an error at the use site. Every reference that names the
declaration is checked: value references, calls, address-of, type references
(a field, parameter or return type of a production declaration), generic
instantiation, comptime evaluation and attribute arguments. The check has no
same-module exemption.

```mach fragment
# file: src/queue.mach
#[testing]
pub fun filled(n: u32) Queue { ... }

test queue__drains_in_order {
    var q: Queue = filled(3);          # a test body may use the fixture
    ...
}

#[testing]
fun drained() Queue { ret filled(0); } # so may another testing declaration

pub fun reset() Queue { ret filled(0); }
# error[testing.use] `filled` is a `#[testing]` declaration. only a test body or another
#        `#[testing]` declaration may reference it
```

The mark follows imports. A plain `use` of a testing declaration is itself
testing, so every reference through it is checked. A `#[testing] use` confines
its alias even when the target is an ordinary declaration. A `fwd` of a testing
declaration must itself be marked `#[testing]`, because an unmarked `fwd` puts
the name on a production surface. `pub #[testing]` is valid, and a dependency's
testing helper is usable from a dependent's tests.

A module the build reaches only through `#[testing] use` (or `#[testing] fwd`),
directly or through modules it reaches only that way, is loaded and checked in
every build but emitted only by `mach test`: an ordinary build compiles none of
its code. A module also reached through an unmarked import is emitted as usual.

It applies to `fun`, `rec`, `uni`, `tag`, `def`, `val`, `var`, `use` and `fwd`
declarations at module scope. `test` blocks reject it because they are already
test-only, and comptime directives reject it too. It cannot combine with
`ext` or with `symbol`, `section`, `stage`, `input`, `output`, `builtin`,
`uniform`, `storage`, `sampler` or `push`, because each names a consumer outside Mach
source that the check cannot see.

The mark is not a cycle escape: `mach test` builds with testing declarations
present, so a `use` cycle that only tests need is still an error. `mach doc`
omits testing declarations.

### `expect(key)` — acknowledge a warning

Acknowledges warnings a declaration raises on purpose. Each argument is a
constant string naming a warning key, or a family of keys, from the
[diagnostic key table](manifest.md#silencing-warnings). A warning of a named
kind raised inside the declaration, its doc comment and body included, is
neither printed nor counted. Warnings elsewhere, and warnings of other kinds,
still report.

```mach fragment
#[expect("vector.scalarize")]
#[testing]
fun divide_i32x4(a: i32x4, b: i32x4) i32x4 {
    ret a / b; # scalarizes on x86_64 and aarch64, by design
}

#[expect("float")]
test float__rounding {
    val x: f32 = 3.14159265358979; # float.inexact, acknowledged by its family
    ...
}
```

A warning is matched to the declaration whose source contains its site. That
holds for a warning raised late in the build, such as `vector.scalarize` from
the back end, and for a generic instance, whose warnings belong to the generic's
declaration. A warning replayed from the build cache is matched exactly as a
fresh one, and a warning `#[expect]` covers counts as acknowledged even when a
profile's `allow` silences its key too. A dependency's expectations govern its
own warnings, which a build shows only under `--dep-warnings` (see
[Whose warnings a build shows](manifest.md#whose-warnings-a-build-shows)).

An acknowledgement cannot rot silently. When a key the source alone decides
(`import.unused`, `decl.deprecated`, `doc.lint`, `float.inexact`) names no
warning raised inside the declaration, that is itself a warning,
`expect.unfulfilled`. A key whose warning depends on the target or on what the
build compiles, such as `vector.scalarize`, which a build without debug
information never raises, may be quiet in a given build, so its expectation is
not reported. A build with errors judges no expectation.

It applies to `fun`, `rec`, `uni`, `tag`, `val`, `var` and `test` declarations
and may appear once, naming every key it acknowledges. There is no
module-wide form: a profile's [`allow`](manifest.md#silencing-warnings)
silences a key across the build. An unknown key, a key that covers only
errors, and a key named twice are refused, since an error is never
acknowledged:

```
error[expect.error_key] `secret.branch` names an error, and an error is never acknowledged
```

### `symbol(str)` — linker name

Overrides the emitted or imported symbol name. Applies to functions and
globals.

```mach fragment
#[symbol("main")]
fun entry(argc: i64, argv: **u8) i64 { ... }

#[symbol("write")]
ext fun libc_write(fd: i64, buf: *u8, n: i64) i64;
```

Without `symbol`, the compiler mangles the Mach name — except on an `ext`
declaration, which names a C declaration and takes the target's C symbol name for
it (Darwin's underscore prefix, nothing elsewhere; see
[ext-fun.md](ext-fun.md)). `symbol` gives the C name, and the linker sees it with
the target's C symbol prefix, so `#[symbol("main")]` is `_main` on Darwin. Two definitions in one module cannot state one
name, and the second is refused with `name.duplicate`.
A module cannot refer to another module's declaration by a name it defines either,
and the reference is refused with `name.clash`. That rule and the one that holds each
`ext fun` of a symbol to one signature are in [ext-fun.md](ext-fun.md#one-symbol-one-signature).

A symbol names a definition for whatever refers to it by name, and keeps
nothing: the link keeps a function or global exactly while something it keeps
refers to it, so a definition nothing refers to is left out whatever symbol it
states. `main` is no exception. The link enters the image at the runtime's
entry, which calls `main`, and that call is what keeps it. A reference from an
`asm` block is a relocation like any other and keeps what it names.

A mangled name is the source FQN, dotted, with generic arguments after a `$`:
`std.types.string.str_len`, `std.collections.vector.push$ptr`. Each argument is
introduced by a run of `$` whose length is its nesting depth, so a nested
argument closes without a bracket — `f[Map[Vec[i64], str], u8]` is
`m.f$m.Map$$m.Vec$$$i64$$p$$u8$u8`, `str` being the `*u8` it aliases. `p$u8` is `*u8`, `sec$u32` is `^u32`,
`arr4$u8` is `[4]u8`, `fn$$i64$$u8` is `fun(u8) i64`, `fn$$void$$u8` is `fun(u8)`,
which returns nothing, `fnv$$i64$$u8` is the
C-variadic `fun(u8, ...) i64`, `fns$$i64$$u8` and `fnh$$i64$$u8` are `fun(u8) i64`
marked soft and hard, a record is its own dotted
origin FQN, a comptime value is its literal, and a variadic-pack instance carries
a `pack` marker before its element list. A test's symbol is its qualified name,
`<module path>#<identifier>` (see [test.md](test.md#grammar)). There is no prefix:
a mangled name always contains a `.` or a `#`, and a C identifier never can. A
`symbol` that spells a mangled name anyway is that name where the target's C prefix
is empty, so stating one the module also defines is refused with `name.duplicate`
there, while Darwin's underscore keeps the two apart. Both `.` and `$` are legal in an inline-asm symbol, so
any emitted symbol can be named from `asm` — but the spelling is not a stability
promise, and binding to one from C is not a supported use.

### `weak(str)` — a definition as a link-time default

Emits the function under the name given, as a weak definition: the program runs
it unless the link holds a strong definition of the name.

```mach fragment
# file: src/spawn.mach
#[weak("mach_thread_backend")]
fun backend(entry: *u8) i64 {
    ret -1;
}

# file: src/backend.mach, in the package that replaces it
#[symbol("mach_thread_backend")]
fun backend(entry: *u8) i64 { ... }
```

The replacement is an ordinary strong definition of the name: a
`#[symbol("name")]` function, or a definition in a C or asm object the link
takes. The name is spelled as `symbol` spells it, and it takes the target's C
prefix the same way. The default is replaced at link time only: a `#[weak]`
definition is hidden from other images, whether or not it is `pub`, so a shared
library keeps its own default unless the override is in its link. `#[export]` still
exports it, under the rule every export follows. A COFF object states the definition
as a weak external whose fallback is the body.

The compiler does not check the pairing. It compares no signatures and matches
no replacement to its default, so a replacement of another shape is the same
fault it would be between C objects, and a default nothing replaces is never
reported. Whichever definition the link keeps is the one every caller reaches,
the module defining the default included. Every call is a call of the symbol: it
is never inlined and never bound to the default's body, so the link's choice
holds at each one.

- A declaration is refused: an `ext` function or one with no body has nothing to
  default to, and there are no weak imports.
- One module cannot define a name twice, whichever of `weak` and `symbol` state
  it: a second definition is refused with `name.duplicate`, so a default and its
  replacement stand in two modules, and the build has to reach the module holding
  the replacement. Only the arms of a `$if` that are taken count.
- The argument is required and is not empty. A second `weak` on a function is
  refused with `attribute.duplicate`, and `weak` with `symbol` or with
  `inline("always")` is refused with `attribute.conflict`.
- A generic, comptime-parameter or pack function is refused: its instances have
  no one symbol.
- It applies to functions only, and it cannot stand with `testing`, as `symbol`
  cannot.
- A module compiled to a `spirv` object, as a project's modules are, refuses it
  with `spirv.unsupported`: SPIR-V linkage has no replaceable definition, and a
  module calls its own functions by id, never by name, so no link could replace
  the default.

### `library(str)` — dynamic import attribution

Pins an `ext` import to a specific dependency in the link set. Applies to
`ext` functions only.

```mach
#[library("ws2_32")]
#[symbol("WSAStartup")]
ext fun wsa_startup(ver: u16, data: *u8) i32;
```

- The value names a `[link.X]` requirement by its table key, `X`. A bare
  command-line `-l name` exposes `name`. A loader name such as `ws2_32.dll`
  does not bind, and an import attributed to one is refused with a message
  naming the entry whose key to write. The refusal comes from the link
  (`link.import_library`), so `mach check`, which links nothing, accepts it. Pinning to an absent dependency is a
  link error, never a silent fallback. A key may not equal a different
  dependency's loader name.
- PE and Mach-O use two-level namespaces, so every dynamic import on those
  targets needs a `library` attribution.
- On ELF (Linux) the loader resolves imports by global search, so `library`
  has no effect on the emitted binary; the value is still validated against
  the link's dependency set.
- On wasm an import names the module it comes from, and `library` naming an
  entry of `kind = "module"` makes that the import's module (see
  [manifest.md](manifest.md#import-modules)). On freestanding `wasm32`, whose
  system supplies no module, every import nothing defines needs it.
- `library` composes with `symbol`: the import is emitted under the renamed
  symbol within the named dependency.

### `inline(mode)` — force or forbid inlining

Takes one mode, `"always"` or `"never"`, and applies to functions only. It may
stand once on a function, so the two modes never meet.

`inline("always")` expands a function at every direct call the inliner may
expand, whatever its size. A build that optimizes runs the inliner over each
module (see [manifest.md](manifest.md), the `inline` pass), and it expands calls
of functions of the same module and of the modules it imports directly. Without
an attribute, a direct call is
expanded where the callee is small: at most 5 instructions after promotion of
its locals to values, or fewer than 25 where the call stands inside a loop of
the caller. Debug annotations are not instructions, so `debug = true` never
moves the decision. The inliner works bottom up, so a callee is expanded with
the calls the inliner already expanded into it.

The inliner never expands a call of an `inline("never")` function, a call
within a recursive call cycle, an indirect call, a call of a
[`weak`](#weakstr--a-definition-as-a-link-time-default), `naked` or
`vectorize` (in any mode) or `ifconvert("never")` function,
or any call inside a `vectorize("never")` function, whatever the attribute says. A `constant_time`
function is expanded only into another `constant_time` function whose call
trusts it by the two declarations alone (a `soft` caller, or a `hard` callee),
so its instructions never leave a constant-time validated body, and a function
that is not `constant_time` is never expanded into one. A function whose
`#[extension]` names an extension its caller's does not is never expanded into
it. Expanding a call removes no function: the function keeps its symbol and its
own code, a remaining call or a taken address still names it, and one nothing
reaches any more is left out by the link as any unreferenced function is. The
copied instructions keep their secrecy, their effects and their debug
locations, and record the call as the site they were inlined at.

A call of an `inline("always")` function that comes into a caller with an
expanded function is decided again there, by the caller's own extensions and
relaxations. A call of one that is never expanded, and still stands once the
module is optimized, is the warning `inline.unexpanded`, which names the rule
that kept it. A build that runs no inliner gives none. Neither does a call of a
function of another module that offers no body, nor one that an ordinary function
makes of a constant-time one, which stays a call by design.

A function of another module is expanded from the body that module offers its
importers, as it lowered it, before any optimization. A module offers each of
its functions another module may call that the rules above may expand: one that
is not `inline("never")`, `weak`, `naked`, `vectorize` in any mode,
`ifconvert("never")`, exported from a
shared image or run by the loader, that holds no inline
`asm`, that is `inline("always")` or smaller than 25 instructions after
promotion, and whose body names no string literal. A generic instance the body
names is carried with it.
A function that fails one of these is called across modules as before. A private
function never keeps a body out of the offer: naming follows the offer, so every
private function an offered body names, and every one those name in turn, is
compiled as one other modules may call, and is offered too where it passes the
rules. An `inline("always")` function is therefore expanded across modules
whatever its body calls, and a call it makes of an `inline("never")` helper stays
a call in each copy. A chain of calls through other modules is followed sixteen
modules on. Past that, only a call of an `inline("always")` function is sure to
be expanded. A private function no offered body names stays private to
its module. A generic instance
is never offered: each module that uses one compiles its own copy, which the
link folds or, where constant-time code calls it, keeps local. An offered
function is the one strong definition of its symbol, so the link binds every
other module's reference to that symbol to it, and the importer expands it
only where linking would have called it: an importer copies an offered body
only where it calls that function and does not define it, along with the
offered bodies of the same module that body calls, and only where it defines
no symbol the copied body names or defines. A `symbol`
function is offered like any other, and only a name a `symbol` states can meet
another module's, so a program in which no two modules state one symbol loses
no expansion by this. A target that
compiles an artifact as one module (`vulkan-spirv`) has every body to hand and
offers none. Because an importer copies those bodies, a build that runs the
`inline` pass keys each module's reused object on the whole of its direct
imports (see [manifest.md](manifest.md), the object cache).

```mach
#[inline("always")]
fun fast_path(x: i64) i64 {
    ret x * 2;
}
```

`inline("never")` forbids inlining a function into any caller, overriding the
size rule that would otherwise expand it.

```mach
#[inline("never")]
fun cold_path(code: i64) i64 {
    ret code * 100;
}
```

Use it to keep a function's frame and symbol real — for a profiler or stack
sampler to attribute its cost correctly, to keep a cold path from bloating a hot
caller's instruction cache, or to hold code size down on a constrained target.

- A second `inline` on the same function is refused with `attribute.duplicate`,
  so `"always"` and `"never"` never contradict each other.
- `vectorize`, in any mode, and `ifconvert("never")` already
  keep their function from being inlined as a side effect, so pairing any of
  them with `inline("never")` is legal but redundant.
- It changes nothing but which calls are expanded. It binds in every build, and
  a build that does not optimize runs no inliner at all, so `inline("never")`
  is inert there.

### `align(expr)` — alignment override

Sets the alignment of a global variable, a record, union or tag type, or a
function's entry, which the object places at that boundary. `expr` must
be a comptime integer — either a literal or a comptime expression such as
`$size_of(T)` or `$align_of(T)`, in both positions.

A type's alignment is settled during type resolution, before layouts are otherwise
known; the measured type's layout is established on demand when the intrinsic asks
for it, so the answer does not depend on whether `T` is declared above or below.

```mach
rec Pair { a: u64; b: u64; }

#[align(64)]
pub var cache_line: u8 = 0;

#[align($size_of(Pair))]
pub var g_cmp: u8 = 0;

#[align($align_of(Pair))]
rec Over { a: u8; }

#[align(64)]
fun hot(n: i64) i64 {
    ret n + 1;
}
```

A type aligned to a measurement of itself — `#[align($size_of(Self))]`, or two
types each aligned to the other's size — is a layout cycle and is reported as one,
naming the type that closes it.

- On a `var` / `val`, sets the global's section alignment and address
  alignment.
- On a `rec`, `uni` or `tag`, sets the type's own alignment, which is then inherited
  by any global of that type.
- On a `fun`, sets the alignment of the function's entry address. Without it
  a function still starts at the target's own entry alignment: 16 bytes on
  x86-64 and aarch64, and no padding on riscv. The
  bytes before an entry are an instruction that traps. `align` only raises the
  target's alignment, so a value below it changes nothing. A target that aligns no
  function's entry, as wasm and SPIR-V, refuses it where it is written
  (`target.unsupported_op`).
- On a target that does not address memory physically, as SPIR-V, a global has
  no address, and `align` on a `var` / `val` is refused where it is written.
- `align` does not apply to `def` aliases (transparent, no layout of their
  own).

The alignment holds for **every** object of the type, including a local on the
stack. An ABI only promises the stack 16 bytes at a call boundary, so a function
holding a local that asks for more gets a prologue that masks the stack pointer
down to the largest alignment its frame contains, and addresses its locals and
spills from there. The cost falls on those functions alone: one masking
instruction and up to `N - 16` bytes of frame. A function with nothing
over-aligned emits exactly the prologue it always did.

The frame pointer stays where the ABI put it, so incoming stack arguments, the
frame record and a stack walk through it are unaffected. Where such a function also
moves the stack pointer, as an `asm` block can, it copies the masked stack pointer
into a preserved base register (rbx on x86-64, x19 on aarch64, s1 on riscv) and
addresses its locals from there, which costs that register and its save only in
those functions.

### `packed` — no padding

Lays a `rec` or `uni` out with no padding: every field sits immediately after the
previous one, there is no padding at the tail, and the type takes no alignment from
its fields. On a `tag` it places the payload immediately after the discriminator
(see [tag.md](tag.md)). Takes no arguments.

`align` only ever raises alignment. `packed` is the inverse, and it exists for the
case where the layout is not mach's to choose — a C struct, a file header, a wire
frame, a vertex whose stride a buffer fixes. Without it such a shape cannot be
described as a record at all.

```mach
use std.print;
use std.runtime;

#[packed]
rec Header {
    magic:    u8;   # offset 0
    version:  u16;  # offset 1
    length:   u32;  # offset 3
    checksum: u64;  # offset 7
}  # $size_of == 15, $align_of == 1

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {} {}", $size_of(Header), $align_of(Header), $offset_of(Header, checksum));
    ret 0;
}
```

Naturally the same shape is 16 bytes, aligned to 8. `$size_of`, `$align_of` and `$offset_of` all
report the packed layout, and so does the code that reads and writes the fields —
there is one layout, not a declared one and an emitted one.

#### Composition with `align`

The two compose rather than conflict, and each owns one question:

- `packed` decides **padding** — none between fields, none at the tail.
- `align(N)` decides the **record's own alignment**, and rounds its size up to a
  multiple of `N`.

```mach
use std.print;
use std.runtime;

#[packed]
#[align(8)]
rec Frame { a: u8; b: u32; }  # fields at 0 and 1; $align_of == 8, $size_of == 8

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {} {}", $size_of(Frame), $align_of(Frame), $offset_of(Frame, b));
    ret 0;
}
```

#### Packing is not transitive

A `packed` record packs **its own** fields. A record it contains keeps its own
internal padding and is merely *placed* without padding. That is the rule that
composes: an inner type's layout does not change depending on who holds it.

```mach
use std.print;
use std.runtime;

rec Point { x: u8; y: u32; }  # natural: y at 4, size 8

#[packed]
rec Msg { tag: u8; p: Point; }  # p at offset 1, still 8 bytes; $size_of(Msg) == 9

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{} {} {} {}", $offset_of(Point, y), $size_of(Point), $offset_of(Msg, p), $size_of(Msg));
    ret 0;
}
```

A transitive rule would make `Msg` 6 bytes and silently change `Point`'s meaning
inside it. If the inner record must be packed too, write `#[packed]` on it as well.

#### What is refused

**The address of a packed field.** `?r.b` on a packed record would yield a `*u32`,
and a `*u32` states alignment 4 to everything downstream of it while the storage it
names has none. The access through such a pointer is correct on the targets mach
supports today; the **pointer type** is what is untrue, and it travels — an atomic,
which every ISA requires naturally aligned, is exactly what a caller does with a
pointer it was handed. The refusal covers the whole access chain, so `?r.arr[0]`,
`?r.inner.x` and `?p.b` through a `*Packed` are refused for the same reason.

`?r` on the **whole** record stays legal: a `*Packed` describes an align-1 pointee
correctly, and nothing is lost by handing it out. To work with a field's value, copy
it into a local.

This is fail-closed on purpose. Refusing can be relaxed later, once alignment can
ride in a pointer type; permitting cannot be tightened later without breaking
programs that came to depend on it.

**Atomics on a packed field** are refused by that same rule, not by one of their own.
`std.sync.atomic` is ordinary functions over `*i64`, so a pointer is the only route
an atomic has to a field, and there is no pointer to hand it.

**Vector fields.** A vector in a packed record is refused, including one reached
through an array or a nested record. Packing places the vector at an offset nothing
guarantees is a multiple of its width, and a vector's size and alignment can
disagree (`f32x3`, `f32x5`), so its footprint depends on its lane count through
aggregate layout and ABI classification. Store the lanes as scalar fields, or drop
`#[packed]` from the record.

**Interface blocks.** `packed` cannot apply to a `#[gpu.uniform]`, `#[gpu.storage]` or `#[gpu.push]` block:
its member offsets are fixed by the std140 / std430 layout rules and emitted as
explicit SPIR-V `Offset` decorations, which packing would contradict.

#### Target note: riscv64

Unaligned access is permitted-but-may-trap on RV64. Where the hardware does not do it,
Linux emulates the access in the kernel, so a packed field access there is expected to
be **correct and pathologically slow** — a trap-and-emulate round trip per access
rather than a load. Correctness tests on that target will pass and prove nothing about
usability, so treat a green riscv64 leg as evidence about correctness only.

This has not been measured on riscv64 hardware. It cannot be: qemu-user emulates a
misaligned guest load directly and never takes the kernel path, so a qemu measurement
shows no cost whether or not real silicon would.

#### Target note: alignment-faulting targets

Every access to a packed field states the alignment its offset admits in the record,
never its type's own. A target that does not carry out an access below its type's
alignment, as freestanding aarch64 (which runs with the MMU off, where such an access
faults) and freestanding riscv64 and riscv32 do, makes each such access of the widest
accesses that alignment admits, joined into the value or taken out of it in the
target's byte order. Linux, darwin, windows and uefi targets carry out the access as
one load or store.

x86-64 and aarch64 do unaligned scalar access in hardware. Both architectures define an
unaligned load or store to ordinary memory, and Linux runs aarch64 programs with alignment
checking off, so a packed field access there is one ordinary load or store. Its cost on
aarch64 hardware has not been measured either.

### `volatile` — every access to the type is a volatile access

`#[volatile]` on a `rec`, `uni` or `tag` declaration makes every load and store
of that type's storage volatile: the optimizer keeps each one, in program order,
at the width written. A volatile access is never elided as dead or redundant,
never hoisted out of a loop, never merged with its neighbour into a wider or
unaligned access, and never promoted to a register (`mem2reg` leaves a function
with one alone; `licm` refuses to hoist one; the bulk-memory combiner skips
one). It takes no arguments and applies to nothing else: `#[volatile]` on a
function or a variable is refused with `` `volatile` attribute applies only to
records, unions, and tags``.

Volatility is a property of a **declared type**, so every volatile access in a
program traces back to a declaration. There is no variable-level attribute and
no pointer qualifier (see [types.md](types.md#pointer)); a memory-mapped device is
expressed by declaring its register block as a volatile record and casting its
address to a pointer to it:

```mach
#[volatile]
rec Fb {
    status: u32;
    px:     [1024]u32;
}

val fb: *Fb = 0xB8000::*Fb;

fun fill(c: u32) {
    var i: u64 = 0;
    for (i < 1024) {
        fb.px[i] = c;  # one volatile store per iteration
        i        = i + 1;
    }
    fb.status = 1;  # a volatile store, ordered after the loop
}
```

The access decides by the storage it reaches, not by its form. A member
(`fb.status`), a projection, an index (`fb.px[i]`), a dereference (`@fb`) and a
whole-record copy are volatile alike, and so is a field of a plain record stored
inside a volatile one (`blk.ctl.bits` when `Blk` is volatile and `Ctl` is not),
because the storage is the volatile block. An indirection ends the walk: a
pointer field of a volatile record is itself read volatile, but what it points
at is ordinary storage unless its own type says otherwise. A raw scalar pointer
(`@p` with `p: *u32`) is never volatile, since it traces to no declaration.

A volatile record copied by value is a volatile copy in both directions, and a
`#[volatile]` type is compatible with `#[packed]` and `#[align(N)]`, which only
shape the layout. `rec.md`, `uni.md` and `tag.md` link here.

#### Reads of ordinary storage

Every other read is made for its value alone:

- The compiler may drop a read whose value nothing uses, and may make a read only on
  the paths that use its value. If the address could not be read, the program loses
  that fault with the value.
- The compiler never concludes from a read that its pointer was valid. A test of the
  pointer against `nil` stays, whether it comes before the read or after it.

```mach
rec Node {
    size: u64;
    next: *Node;
}

fun after(n: *Node, wanted: u1) *Node {
    val size: u64   = n.size;  # nothing uses it, so the read may go
    val next: *Node = n.next;  # may be read only where `wanted` holds
    if (n == nil) { ret nil; } # tested, whatever was read above
    if (wanted)   { ret next; }
    ret nil;
}
```

A read that must happen for its effect, as one that clears a device's register or
probes an address, is a read of a `#[volatile]` type.

### `section(str)` — object section placement

Places a function or global variable in a named section instead of the
default `.text` / `.data`.

```mach
#[section(".hottext")]
#[symbol("f_hot")]
fun f_hot(x: i64) i64 {
    ret x + 1;
}

#[section(".machsec")]
#[symbol("g_sec")]
pub var g_sec: u64 = 100;
```

The name is the section's name in the object, or a wasm object's data segment
name, and a linked image that has no named sections, as a flat image or a wasm
module, holds none. The named section is created if absent, and the globals of
one object that name it share that one section, each at its own aligned offset. A function's
section holds code, a `var`'s writable data, a `val`'s read-only data and a
`#[thread]` var's thread-local template. Cross-section calls and accesses use
ordinary relocations.

A named section is one unit to the link: it keeps all of it while anything it
keeps refers to any symbol in it, and leaves all of it out when nothing does.
A function or global that nothing refers to is not in the image, in a named
section or not, unless it is stated with `#[at]`, so a table a loader or the
hardware reads by its address, as an interrupt vector table, is stated with
`#[at]` or referred to from the entry's code. Naming a section keeps nothing.

A target that places no function in a section, as wasm and SPIR-V, refuses
`section` on a function where it is written, and a target that does not address
memory physically, as SPIR-V, refuses it on a global (`target.unsupported_op`).

### `at(offset)` — placement in the image

Places a module global at an integer offset in the image, counted from the start
of the region it runs in, or from the image base where it runs in none (see
[manifest.md](manifest.md#memory-regions)). The global becomes a section of its
own, which the link places at the offset, so a boot signature, a header a loader
looks for at a fixed byte or a page table at a known offset is stated in source.
The link keeps a placed global whether or not anything references it.

```mach fragment
#[at(510)]
val SIGNATURE: [2]u8 = [2]u8{0x55, 0xaa};
```

- It applies to a module `val` or `var` only, and takes one integer constant.
- It cannot combine with `section`, since a placed global is a section of its
  own, or with `thread`, since each thread's copy lies in its own block. An
  `ext` declaration places nothing.
- The link lays the image's other sections around a placed global, so none of
  their bytes overlap it. Two globals that overlap are refused at the link,
  naming both.
- It works on a flat image and on a `freestanding` ELF image, where the offset
  is the same address: from the start of the global's region, or from the base,
  where the image's first loaded byte lies. A system whose loader maps the
  image places it where it chooses, so an offset means nothing there, and mink
  refuses it. A target that does not address memory physically, as SPIR-V, has
  no image to place a global in, and refuses `at` where it is written
  (`target.unsupported_op`).

### `export` — a shared library's export

Exports a function or global from a shared library under its symbol name. It
requires `pub` and is refused with `attribute.requires` on a declaration that is
not `pub`, and with `attribute.misplaced` on an `ext` declaration, which another
image defines. It is also refused with `attribute.misplaced` on a generic,
comptime-parameter or pack function, whose instances have no one symbol, so one
instantiation is exported through a non-generic `#[export]` wrapper. `pub` alone states a module's interface to other Mach modules and
never exports. Takes no arguments, and `#[testing]` cannot combine with it. An
exported declaration is seen from outside the image wherever its project sits in
the build, so a dependency's `#[export]` is exported as the root project's is.

Every definition without it is seen from no other image, and a call or access to
it from inside its own image binds there. On ELF an export takes default
visibility, so another image loaded ahead of the library, as `LD_PRELOAD` loads
one, may preempt it, the library's own calls to it included, except an exported
`#[constant_time]` function that is not `#[weak]`, which takes protected
visibility: no other image replaces the code its callers in the library were
checked against. A PE DLL and a Mach-O dylib bind a library's calls to its own
exports when the library is linked, weak ones included, so nothing preempts them
there.
See [manifest.md](manifest.md#artifactname) for how each format spells it.

```mach fragment
#[export]
pub fun version() u32 { ... }
```

### `thread` — a thread-local module var

Gives each thread its own copy of a module-level `var`. Applies to a `var`
only. Its initializer is a constant, as every module binding's is, and it is
the template each thread's copy starts from. Nothing runs when a thread exits.

```mach fragment
#[thread]
var depth: u32 = 0;
```

- An executable reaches its thread-locals at offsets its link fixes, the
  local-exec model. A shared library reaches them at offsets its loader fixes
  when the process starts, the initial-exec model, and an `#[export]` one is
  exported with the library. General-dynamic access is never lowered, so a library that
  uses thread-locals and is opened with `dlopen` after start draws on the
  loader's small static thread-local reserve, and a loader that has none left
  refuses to open it.
- A thread-local an `ext` declaration names may live in another image, so it is
  reached as a library's is.
- The address of a thread-local is no constant, since each thread holds its
  copy at its own address. A module binding whose initializer takes one is
  refused with `global.init_not_constant`, with a note saying why.
- A shader interface role and `thread` are refused together.
- A `constant_time` function reaches a thread-local as it does a global, on
  every target but darwin, whose thread-locals are reached through a resolver
  call the constant-time check cannot see into, so there it is refused (see
  [secrecy.md](secrecy.md#constant_time-the-codegen-contract)).

### `constant_time(mode)` — constant-time boundary

Marks a function as a constant-time boundary. Applies only to a function with a
body, since the build proves the mark by walking the code it compiles: an `ext`
declaration's code is compiled elsewhere and checked by nothing here, so the mark
is refused there (`attribute.misplaced`). It takes one mode, `"soft"` or `"hard"`, which is required: a bare
`#[constant_time]` is refused. Inside it, in either mode, the emitted code may
not branch, index, address or divide on a secret, and a callee that receives a
secret must be constant time itself. masc's walk proves this on the encoded
code.

- `"soft"`: mirl saves, sets and restores the processor's data-independent
  timing mode (aarch64's DIT) around the function, guarded by std's
  availability byte where the target does not guarantee the mode. Without it
  the function runs anyway.
- `"hard"`: decided at compile time. The target must guarantee data-independent
  timing for every operation the function uses (aarch64 needs DIT in the
  baseline, riscv needs Zkt in the selection, x86-64's scalar cells pass), or
  the build is refused naming the missing feature.

See [secrecy.md](secrecy.md#soft-and-hard) for both modes.

Inline `asm` inside such a function is **validated rather than rejected**: the
block is parsed and walked for the same leaks, and refused only where a leak is
found or where the construct cannot be modelled. See
[secrecy.md](secrecy.md#constant_time-the-codegen-contract) for what is checked and
what is refused.

The **zeroizing-write** guarantee is *not* one of the attribute's obligations,
and it needs no attribute. It is the guarantee of one operation: `$zeroize` is a kept
fill that no pass may remove, in any function. No other store has it, and an
optimized build may remove a loop that stores zeros into secret memory. See
[secrecy.md](secrecy.md#the-zeroizing-write-guarantee)
for what that covers and what it does not.

```mach fragment
#[constant_time("hard")]
fun ct_eq(a: ^[8]u8, b: ^[8]u8) u8 { ... }
```

No function is required to carry it. The secret gates hold in every function
with or without it, and a function that computes on a secret without it compiles
with no promise about the timing of its code.

It is refused at the mark for a target whose instruction set classifies no
instruction's timing (SPIR-V, whose module a downstream compiler translates),
and warned at the mark for one that cannot guarantee any instruction's timing
(wasm, whose runtime decides the instructions that run).

On a `def` of a function type it marks the type with the mode instead, the one
alias that is not the type it is written as: a value of the alias holds only a
function declared constant time in that mode or a stronger one, and a
constant-time function may pass secrets through it. The alias must name a
function type that is not C-variadic and carries no mode yet, or the mark is
refused (`attribute.misplaced`). See [def.md](def.md#a-marked-alias-of-a-function-type)
and [secrecy.md](secrecy.md#function-types-marked-constant-time).

```mach fragment
#[constant_time("soft")]
def Seal: fun(^Key, *u8) u64;
```


### `convention(name)` — calling convention

States the calling convention a function, or the function type a `def` aliases,
is called by. It takes one name from a table of two: `"mach"`, mach's own
convention, and `"platform"`, the C convention the target's abi names. The
convention is part of the function type, as a constant-time mode is, so
`fun(*u8) *u8` and an alias of it marked `"platform"` are different types, and
two aliases of one signature and one convention name the same type. A function
or function type that states none is mach's, except one taking C variadic
arguments, which is only ever the platform's: `"mach"` on one is refused
(`attribute.argument`). On a `def` the alias must name a function type, or the
mark is refused (`attribute.misplaced`).

```mach fragment
#[convention("platform")]
pub def Entry: fun(*u8) *u8;
```

A function named where a function type of the other convention is expected
converts to it, as the name of the function and not as a cast: a value of one
convention never converts to the other.

Each function is called by its own convention. A symbol boundary (`ext fun`,
`#[symbol]`, `#[export]`, `#[weak]`, `#[naked]` and the entry) is the
platform's unless it states `"mach"`. A function type handed to C, such as a
callback, is marked `"platform"`.

- A platform signature that takes or returns a function type of mach's
  convention is refused (`convention.boundary`), since C would call it by the
  wrong convention.
- A definition replacing an imported `#[weak]` default must state the default's
  convention (`convention.weak`).
- A function named where the other convention is expected is reached through
  an entry, `<symbol>$platform` or `<symbol>$mach`, which the compiler makes
  once per function and convention and the linker merges. Where the target
  places every argument and result of the signature alike under both
  conventions, the function keeps every register the caller trusts it to, and
  it keeps no wider stack alignment at a call than its callers hand it, the
  function is named directly and no entry is made. On x86-64 under AVX mach's
  convention keeps the stack 32-byte aligned at a call where the platform's
  keeps 16, so there a mach function handed to the platform always goes through
  its `$platform` entry, which realigns.
- Nothing checks a function value cast to or from an address or integer, or
  reinterpreted with `:~`. Setting `MACH_CONVENTION_REPORT` in the environment
  notes each such cast that involves a function type of mach's convention
  (`convention.address`), to audit code that hands functions through addresses.

### `vectorize("never")` — opt out of auto-vectorization

Excludes a function from loop auto-vectorization, so its loops compile to scalar
code even in the release pipeline on a vector-capable target. Applies to
functions only, and takes one mode, `"never"` here, or `"require"` or `"uneven"` (below).

```mach fragment
#[vectorize("never")]
fun reference_sum(a: *i64, n: usize) i64 { ... }
```

A `#[vectorize("never")]` function is also declined by the inliner both ways, so the opt-out
survives inlining: it cannot be lost by the body moving into an unflagged caller, and no
call inside it is expanded, so a callee's loop never becomes scalar by moving into it. Use it
for a scalar reference twin in a differential test, or where vectorized codegen
is undesirable for a specific function. For a whole build no `vectorize` key exists:
`optimize` schedules vectorization and `passes.vectorise = false` leaves it out
(see [manifest.md](manifest.md#passes)).

### `vectorize("require")` — fail the build on a loop left scalar

Requires every loop of a function to be vectorized, and fails the build when
one stays scalar, with the reason the optimizer gives for that loop as the
error. Applies to functions only. It never changes what is generated: it turns
the [remark](readout.md#remarks) a build with `--passes` would show for the
loop into an error.

```mach fragment
#[vectorize("require")]
fun scale(dst: *f32, src: *f32, gain: f32, n: u64) { ... }
```

```
error[vector.required] 'scale' of 'demo' requires its loops vectorized, but this loop stays scalar, because a store in it may write the bytes a load of it reads. if no store through another pointer writes the bytes read through `src`, promise it on the function with `#[param("src", "apart")]`
```

What "a loop" means:

- Every innermost loop the function's optimized body holds. An outer loop is
  not vectorized itself under this mode, and is satisfied when its innermost
  loops are.
- A loop around an inner loop of a constant count that the optimizer unrolls
  whole. It ends as an innermost loop left scalar, so the build fails on it.
- A loop of a callee the inliner expanded into the function counts, since it
  runs in the function's code. A callee that must keep its own loops out of the
  requirement is marked `inline("never")`, or carries its own `vectorize`.
- A loop the optimizer removes, as one unrolled whole or folded to its result,
  leaves nothing to run scalar and is satisfied. The scalar tail a vectorized
  loop runs its last trips in is part of that loop, not a loop of its own.
- The function is never inlined into a caller, so its loops are checked where
  they run.

The error names the first loop left scalar, in the optimizer's words: a missing
fact, such as bytes a load reads that a store may write (fixed with
`#[param("<name>", "apart")]` where the caller can guarantee it), a loop shape
no vectorizer form takes, or a cost estimate that favors the scalar loop. Each
is the cause the loop's remark names. A function that requires vectorization
keeps its source locations and parameter names in every build, so the error
points at the loop. The check runs only where the build vectorizes: a profile
that does not optimize, or one with `passes.vectorise = false`, checks nothing.

### `vectorize("uneven")` — run the trips of an outer loop side by side

Lets the trips of a loop around another loop run side by side in a vector's
lanes, also where the inner loop runs a different number of times in each. An
unmarked function vectorizes only the inner loop's own trips, which a loop that
carries a value from trip to trip may not allow. Applies to functions only.

```mach fragment
# how many steps each point takes to leave the circle
#[vectorize("uneven")]
fun escape(re: *f64, im: *f64, steps: *i64, n: i64) {
    var i: i64 = 0;
    for (i < n) {
        val a: f64 = re[i];
        val b: f64 = im[i];
        var x: f64 = 0.0;
        var y: f64 = 0.0;
        var k: i64 = 0;
        for (k < 1000) {
            if (x * x + y * y > 4.0) { brk; }
            val t: f64 = x * x - y * y + a;
            y = 2.0 * x * y + b;
            x = t;
            k = k + 1;
        }
        steps[i] = k;
        i        = i + 1;
    }
}
```

Here up to eight points run at once under `x86-64-v3`. A lane whose point has
escaped waits with its result until at most one lane is left, which finishes
alone. The results are the ones the unmarked function gives.

Read what each outer trip needs into locals ahead of the inner loop, as `a` and
`b` here. A load behind a `brk` of the inner loop is one a lane that has left
would never make, so with `re[i]` read where `a` is used the nest stays scalar.

**It can make a loop slower**, so measure a loop with it and without it. The
compiler cannot know how often an inner loop runs, and takes the attribute as
your word that the lanes pay:

- It pays where the inner loops run many trips, and most where they also end at
  a point the processor cannot predict.
- It loses where they run only a few trips, or one small count every time. The
  lanes are set up once for each group of outer trips, and a nest of one or two
  inner trips took up to 1.8 times as long when measured.

It allows the lanes and does not demand them. A loop around another stays as it
was where no form fits it or the cost model declines, above all where:

- the inner loop loads from an address of each lane's own, as a walk over one
  string or list per outer trip does
- a `brk` or `ret` leaves the outer loop
- a secret decides when a lane leaves the inner loop.

A build with `--passes` says which it was, in a [remark](readout.md#remarks) at
the outer loop: that the nest runs in lanes, or why it stays scalar. Neither
fails the build. The function is never inlined into a caller, and its innermost
loops are vectorized as an unmarked function's are.

### `ifconvert("never")` — keep branches as branches

Excludes a function from if-conversion, so a branch whose arms only compute
values stays a branch instead of becoming a select (a conditional move on
x86-64). Applies to functions only, and takes one mode, `"never"`.

```mach fragment
#[ifconvert("never")]
fun decode(model: *Model, value: u32) u32 { ... }
```

A select costs both arms on every path and makes what follows wait on the
condition, where a branch the processor predicts well lets what follows start
early. The default stays a select, since nothing static tells which one a
branch's data favours: a search over a table indexed by random keys is faster as
a select, and one whose lookups are skewed is faster as a branch. The one
exception needs no attribute: a branch that chooses where a dispatch loop, such
as an interpreter's, loads its next instruction from always stays a branch. Mark the
function whose branches measure faster as branches. An `ifconvert("never")`
function is never expanded into a caller, so the statement never moves into an
unflagged one. Calls inside it are expanded as anywhere else, and a callee's
branches stay branches once they are part of it. For a whole build `passes.ifconvert = false` leaves the pass
out (see [manifest.md](manifest.md#passes)).

### `naked` — no prologue, no epilogue, body as written

Emits the function's body exactly as written and nothing else: no frame-pointer
record, no stack allocation, no callee-save stores, no argument moves, and no
return. Applies to functions only; takes no arguments.

```mach fragment
#[naked] #[symbol("_start")]
fun start() {
    $if ($mach.build.arch == $mach.arch.x86_64) {
        asm x86-64 {
            mov rdi, [rsp]        # argc, straight off the kernel-supplied stack
            lea rsi, [rsp+8]      # argv
            call main
        }
    }
    $or { asm armv8-a { ... } }
}
```

The programmer owns the frame, the stack alignment, the link register, and the
return. That is the whole point: a reset vector, an interrupt handler that must
return with `iret`/`rti` rather than `ret`, a syscall or context-switch stub, or
a thread entry point whose register state at entry *is* the interface.

- **The body may contain only inline `asm`** — plus the `$if $mach.build.arch`
  chain that is how mach spells per-ISA assembly. Any other statement is
  rejected. A local, an expression, or a `ret` lowers to code that assumes a
  frame the function does not have, and the result would run and return a wrong
  answer rather than fail.
- **No return is generated.** Control that falls off the end of the asm reaches
  a trap the compiler places there. Write the return the ABI (or the interrupt
  controller) actually calls for.
- **An asm block of a naked body binds no `{name}`.** The function has no frame
  to hold a local, so a binding is refused where the block is written.
- **Parameters and the return type are still checked** at every call site, so a
  naked function is called like any other. No moves are emitted for them: the
  arguments arrive in the ABI's registers and the body reads them there.
- **Mutually exclusive with `inline("always")`** — there is no coherent winner
  between a body spliced into a caller and one that owns its own frame — and
  with `constant_time`, since the compiler builds a constant-time function's
  entry and returns, where it switches the timing mode, and a naked body writes
  its own. Both combinations are rejected in sema. `inline("never")` is
  redundant: the inliner declines a naked function unconditionally.
- **A target that writes every entry itself refuses it.** Wasm and SPIR-V
  define each function's entry and return in their own form, so `naked` there
  is refused where it is written (`target.unsupported_op`). A naked function
  shared between targets is declared under a `$if` that leaves such a target out.
- **No unwind entry, unless it never returns.** A naked function states no
  frame, so the object holds no `.eh_frame` FDE, `.pdata` or compact unwind
  record for it, whatever the profile's `unwind` key says: its body is entered
  with no frame the compiler could describe. One that is `#[noreturn]` as well
  is the bottom of its stack, as a program's or a thread's first code is, and
  that much is known: with `unwind` on, its `.eh_frame` FDE states the return
  address undefined, so a debugger or a profiler ends its walk there. Windows'
  unwind codes have no such statement, so there it has no record either.
- **Debug info carries no `DW_AT_frame_base`** for a naked subprogram. Every
  other function has a frame base the compiler established and can name; this
  one does not, so it declares none rather than pointing at a register the asm
  may have moved.

Frame *elision* is a separate, automatic thing: the compiler already omits the
prologue for a leaf that provably never touches its frame. `naked` is the
declared form, and it is unconditional — it suppresses the frame whether or not
the compiler could prove it safe, because the proof obligation is the author's.
Merely containing an `asm` block does **not** suppress a frame: a function that
also makes a call gets one, since an unaligned call boundary (x86-64) or a
clobbered link register (aarch64, riscv64) is not something the author asked
for by writing assembly.

### `noreturn` — control never comes back

A function marked `#[noreturn]` never returns to its caller, and an `asm` block marked
`#[noreturn]` never falls through to the statement after it. Takes no arguments.

```mach fragment
#[noreturn]
pub fun exit(code: i32) {
    $if ($mach.build.arch == $mach.arch.x86_64) {
        #[noreturn]
        asm x86-64 {
            mov edi, {code}
            mov eax, 60
            syscall
        }
    }
    $or { $error("no exit for this architecture"); }
}
```

- **Checked where it is written.** A `noreturn` function states no result type and
  holds no `ret`, and control must not be able to reach the end of its body: it ends
  in a call to a `noreturn` function, a `noreturn` asm block, a `$error`, or a bare
  `for` no `brk` of its own leaves. Whether the end can be reached is decided as it
  is for a function with a result type, see
  [fun.md](fun.md#a-body-with-a-result-ends-in-ret), so a `$if` counts by the arm
  the build selects. Anything else is refused with `noreturn.returns`.
- **An `ext fun` may be marked.** Nothing checks a body the compiler does not see, so
  the declaration is the author's word, as it is for every other fact an `ext`
  declaration states.
- **A call to a `noreturn` function ends its block.** The compiler writes no code for
  what follows the call, so a function that ends in one has no epilogue and no return.
  The same holds after a `noreturn` asm block, and a local the block names is not
  written back after it.
- **A `noreturn` block is the one statement an attribute stands on.** `#[noreturn]` written before
  an `asm` statement marks the block. Every other attribute on a statement, and
  `noreturn` before any other statement, is refused with `attribute.misplaced`.
- **Only direct calls.** A function pointer states no `noreturn`, so a call through
  one is an ordinary call.

### `cold` — a rarely called function

A function marked `#[cold]` is one its callers rarely call, as an error reporter or a
failure path's constructor. Takes no arguments.

```mach fragment
#[cold]
fun report(code: i64) {
    print.printlnf("error {}", code);
}

fun parse(n: i64) i64 {
    if (n < 0) {
        report(n);
        ret 0;
    }
    ret n * 2;
}
```

- **It places code, and changes nothing a program computes.** A block that leads only
  to a call of a cold function, such as the `if` arm above, is laid out after the hot
  code, so the hot path runs straight through. So is a block only cold code reaches,
  and one every path from which reaches a cold call or a trap. The cold function's own
  code follows the module's other functions in its object.
- **The call stays a call.** A cold function is not inlined however small it is,
  unless it states `#[inline("always")]`, which wins.
- **An `ext fun` may be marked**, and a call from another module sees the mark as it
  sees `noreturn`. A `#[weak]` default keeps it too: which body runs changes nothing
  about how rarely it is called, unlike `constant_time` and `result`, which a caller
  takes of a weak default not at all.
- **Only direct calls.** A function pointer states no `cold`, so a call through one is
  an ordinary call. Anything but a `fun` or an `ext` is refused with
  `attribute.misplaced`.

### `result(fact)` — a promise of the result's pointer

`#[result(fact)]` promises a fact of the pointer a function's result holds. The
compiler never checks it and trusts it at every call, so a wrong promise is
undefined behaviour, as a wrong `ext` declaration is. The one fact is `"fresh"`.

```mach fragment
#[result("fresh")]
pub fun make_node(a: *Allocator) res[*Node, Error] { ... }

#[result("fresh")]
ext fun malloc(size: u64) ptr;
```

- **Fresh.** The pointer is `nil` or addresses an object that no pointer
  existing when the call returns can reach. An allocator's result is fresh, a
  result handed back from a cache or a global is not, and a reallocation that may
  give back its argument is not.
- **Which pointer.** The result itself where it is `ptr` or a typed pointer.
  Where it is a tag, the payload of its one case whose payload is a pointer, so
  `res[*T, E]` and `opt[*T]` promise their success payload and say nothing of the
  other cases. The rule is the result's shape alone, so no library type is
  special. A result with no such pointer, and a tag with more than one pointer
  case, are refused with `attribute.misplaced`. The rule reads the result as
  the declaration writes it, so a generic may promise `*T` or `opt[*T]` but not
  a bare `T`, whatever an instance makes of it.
- **What it buys.** The optimiser takes the object as one no other pointer of
  the caller reaches until the pointer is let out, so a store through it moves
  no load of other memory, as a length a loop reads on every trip.
- **Weak defaults** promise nothing to their callers, since another definition
  may replace the body that made the promise.
- It stands at most once on a function. A new fact is a new string argument.

### Pointer parameter promises with `param(name, fact)`

`#[param(name, fact)]` promises a fact of a pointer parameter of a function,
for each call of it. The facts are `"apart"`, `"mut"` and `"ref"`. A build
without the run-time checks never checks it and trusts it in the function's
body, so a wrong promise is undefined behaviour there. A build with them traps
on the breaks it can see (below).

```mach fragment
#[param("n", "apart")]
fun update_weights(n: *Neuron, rate: f64) {
    var i: u64 = 0;
    for (i < n.inputs.len) {
        val s: *Synapse = n.inputs.data[i];
        s.weight = s.weight + rate * n.error * s.input;
        i = i + 1;
    }
}
```

- **Apart.** During the call, take the span from the lowest to the highest byte
  accessed through `n`, or through an address computed from `n` by member,
  element or offset. No pointer not computed from `n` writes a byte of that
  span, and no byte such a pointer accesses is written through `n`. A pointer
  loaded from memory is such a pointer, even one loaded out of `*n`. Above, the
  store through `s` writes no byte of `*n`'s span, so the optimiser no longer
  has to read `n.inputs.data`, `n.inputs.len` and `n.error` again on each trip
  for fear the store changed them.
- **Mut.** Apart, and also: the pointer is never `nil`, and every byte of the
  value it points at (`$size_of` of its pointee) may be read and written for
  the whole call, whether or not the body reaches it, even where a loop runs no
  trip. The optimiser may then read or write those bytes on a path that did
  not, as a field kept in a register across a loop and stored once after it.
- **Ref.** Apart, and also: the pointer is never `nil`, every byte of the value
  it points at may be read for the whole call, and no byte of it is written
  during the call, through it or through any other pointer. The optimiser may
  then read it once and keep the value across stores and calls of the body,
  and may read it ahead of a loop that runs no trip.
- **Shared reads.** Two pointers may read the same bytes. If the call reads
  bytes 0 and 15 through `n`, its span also includes bytes 1 through 14.
  Writing byte 8 through an independent pointer violates the promise even
  though the call never reads that byte through `n`. A load through another
  pointer also conflicts with a write through `n` to the same byte.
- **Derived pointers.** A selection between two addresses derived from `n`
  retains the promise. Selecting between `n` and an unrelated pointer gives
  no proof for the selected address. A call that retains the pointer may
  make it available through later loads. The optimiser follows direct calls
  when their bodies show where the pointer goes.
- **Inlining.** The promise holds for one invocation. Ordinary inlining can
  carry it onto the copied accesses when the call site cannot repeat and
  there is room for its proofs. Otherwise the call stays in place.
  `#[inline("always")]` can expand a call without carrying its promises.
- **Run-time checks.** With [checks](manifest.md#profilename) enabled on
  targets with numeric addresses, the function tracks the span seen so far.
  A write through an independent pointer into that span traps, with a source
  location in debug builds. A write before the span covers that byte, a
  conflicting read, or a write inside a callee can go undetected. A `mut` or
  `ref` parameter that is `nil` traps on entry, and every write of the body
  outside its own unescaped locals is tested against the bytes a `ref`
  parameter promises, so a write of them through the `ref` pointer itself
  traps. That the bytes may be read or written for the whole call is not
  checked past `nil`. The check cannot establish that the promise holds.
  Disabling checks removes the instrumentation.
- **Which parameter.** The name must be a parameter of the function, of a
  pointer type (`ptr` or a typed pointer), and not comptime. Anything else is
  refused: a name that is no parameter with `attribute.argument`, and a
  parameter that is no pointer, or an `ext` function, with
  `attribute.misplaced`. A `mut` or `ref` parameter is a typed pointer, whose
  pointee's size is the bytes it promises, and `ptr` is refused with
  `attribute.misplaced`. A generic parameter `T` is no pointer whatever an
  instance makes of it.
- **Several parameters.** Write one `#[param]` for each parameter. A parameter
  named twice is refused with `attribute.duplicate`.
- **Weak defaults** promise nothing, since another definition may replace the
  body.

### `pure` — calls that depend on their arguments alone

`#[pure]` on an alias of a function type makes a pure function type, and on an
`ext` function declares that function pure. A call of a pure function reads and
writes no memory past its own frame, so its result depends on its arguments
alone. It may trap or never return, and does so alike for the same arguments.

```mach fragment
#[pure]
#[convention("platform")]
def Weight: fun(u64) u64;

pub fun energy(x: *u64, n: u64, weight: Weight) u64 { ... }

#[pure]
ext fun hypot(x: f64, y: f64) f64;
```

- **What it buys.** Two equal calls are one call, a call whose arguments do not
  change in a loop leaves it, and a loop that calls with what an earlier trip
  passed reuses that trip's result: above, `weight(x[i - 1])` reads the
  `weight(x[i])` of the trip before, the loop's first trip peeled to make it.
  A pure call ends no load's availability, so a load moves past it.
- **The type.** A pure function type is another type than the impure one. A
  value of a pure type converts to the impure type, never the other way, and a
  cast gives no purity.
- **Checked where it is given.** A function named where a pure type is
  expected, as `energy(x, n, square)`, converts to it, and is held to purity
  by the effects mirl infers of its body: one that reads or writes memory past
  its frame, through a pointer, a global or a call of something impure, is
  refused with `pure.effect`, naming the access. The check runs in every
  build, optimised or not, where the function's body is compiled in the same
  unit as the naming, as a function of the same module or a generic instance.
  A function whose body another unit compiles is trusted.
- **Trusted on `ext`.** An `ext` function's body is not compiled from mach, so
  `#[pure]` on it is trusted, and a wrong one is undefined behaviour. A value of
  any other function type, as a parameter of an impure type, does not convert
  to a pure type.
- It stands on an alias of a function type that takes no C variadic arguments,
  or on an `ext` function that takes none, and anywhere else is refused with
  `attribute.misplaced`.

### `relax(name)` — a float relaxation of one function

`#[relax(name)]` permits one departure from exact float semantics in the body
of one function, spelled as the profile's [`relax`](manifest.md) key spells it:
`"float-reassoc"` or `"float-contract"`. Several are several attributes, one per
line.

```mach fragment
#[relax("float-reassoc")]
#[relax("float-contract")]
fun dot(x: *f64, y: *f64, n: u64) f64 { ... }
```

- **The set.** A function's relaxations are the build's, from its profile,
  joined with its own. Every pass that relaxes reads the set of the function
  it is in, so one function may reassociate its sums while the rest of the
  program stays exact.
- **Inlining.** Code inlined into a function keeps no more than the function's
  own set, and the function keeps no more than the inlined code's: an
  expansion leaves the caller the meet of the two sets. A callee that holds no
  operation the caller's relaxation covers, as integer code, gives and loses
  nothing and is expanded as any other. An exact callee that holds one is
  expanded into a relaxed caller only where it states `inline("always")`,
  since the expansion would leave the caller's own operations exact. Inlining
  a relaxed function into an exact one never relaxes the caller's operations.
- **Arguments.** One argument per attribute: `#[relax("float-reassoc",
  "float-contract")]` is refused with `attribute.arity`. A name no relaxation
  spells is refused with `attribute.argument`, and a relaxation named twice on
  one function with `attribute.duplicate`.
- It stands on a function with a body. An `ext` function or one with none is
  refused with `attribute.misplaced`. Nothing checks a relaxation, which is a
  permission, never a promise.

### `extension(names)` — an outlier function

Lets one function use instruction-set extensions the target does not select.
Applies to a function with a body, once, and takes one or more extension names,
each a string.

```mach fragment
#[extension("sha", "ssse3")]
fun compress_sha_ni(state: *[8]u32, block: *[64]u8) {
    asm x86-64 {
        # sha256msg1, sha256rnds2, pshufb, ...
    }
}

fun compress(state: *[8]u32, block: *[64]u8) {
    if (cpu_has_sha_ni()) { compress_sha_ni(state, block); }
    or                    { compress_portable(state, block); }
}
```

Inside the function, inline `asm` may
use every instruction the named extensions admit, in addition to what the
target selects. The compiler builds the function's own code under the same
widened selection: a vector operation the named extensions compute is taken
whole there, so under `simd = "require"` an `i64x4` comparison in a function
naming `avx2` is accepted on a baseline x86-64 target, and the rest of the
program keeps the target's selection. **The caller owns the run-time check.** Calling an outlier on a
processor that lacks one of its extensions is undefined behaviour, typically an
illegal-instruction trap. The compiler neither inserts the check nor verifies
that one precedes the call, because only the program knows how it detects the
processor's features and when that answer holds.

- **Names come from every instruction set.** A name no extension catalog names
  is refused, and the refusal names the catalogs it was read against, masc's
  extension catalog of each instruction set it serves (riscv, x86, wasm, spirv and
  aarch64). It lists no names: the catalogs hold hundreds, the manifest's
  [`ext`](manifest.md#instruction-set-extensions) table says where each is read
  from, and the names are spelled as the instruction set's own sources spell them,
  so `float16` is no name where `Float16` is. A name a catalog holds that the compiler
  emits nothing against, or that another instruction set declares, admits
  nothing on this target and is not an error, so one
  declaration serves a multi-arch source: `#[extension("sse41", "sha2")]` admits
  `sse41` on x86_64 and `sha2` on aarch64, and an `asm armv8-a {}` block in an
  x86_64 build still refuses `sha256h` because the tag, not the attribute, picks
  the isa. Each name may appear once. The names are those the manifest's
  [`ext`](manifest.md#instruction-set-extensions) key takes, closed over
  what they imply (`sse41` admits `pshufb`), except the rows only a target
  selects (riscv `i`, `c`, `f`, `d`, `zkt`, and every spirv name, since a SPIR-V
  module declares what it holds once for all its functions, as the manifest
  [says](manifest.md#instruction-set-extensions)), which are refused with the
  reason. Which rows those are, and why, is masc's catalog's.
- **One predicate, everywhere.** A function's admitted set is the target's
  selection plus what the attribute names. An instruction requiring an extension
  is emitted only into a function whose admitted set holds it (see
  [asm.md](asm.md#extension-instructions)); the encoder checks every row against
  it, and the inliner declines to move a body whose function names an extension
  its caller's does not name, whether or not the target already selects it.
- **Only the instructions change.** The attribute admits instructions in the
  function's inline `asm`. It does not change how the compiler generates the
  rest of the body, which stays within the target's selection. The function is
  called through the ordinary ABI, and its address is an ordinary `fun(...)`
  value that dispatch through a pointer calls like any other.
- **It is never inlined into a caller that admits less.** The inliner declines
  to move an outlier's body into a function whose attribute does not name every
  extension the outlier's names, so the extension instructions stay behind the
  call the run-time check guards. `#[inline("always")]` does not override this. A
  caller naming a superset of the outlier's extensions may still inline it, and
  any function may be inlined *into* an outlier. A generic function's
  instances carry the attribute's set.
- **Nothing else changes.** The attribute composes with `inline`, `symbol`,
  `section` and `align`. `#[constant_time]` already refuses the instructions a
  constant-time check cannot model, and an extension row it can model is
  checked like any other.

### `embed(str)` — compile-time file embedding

Sources a `val`'s bytes from a file at compile time: the file's content **is**
the initializer. Applies to `val` only — not `var` (the storage is read-only
data) and not an `ext` data import (which has no storage here). Takes one
constant string argument.

```mach fragment
#[embed("assets/logo.qoi")]
val LOGO: [_]u8;          # length taken from the file's byte count

#[embed("boot/sector.bin")]
val SECTOR: [512]u8;      # length pinned; a size change fails the build
```

- The declaration carries no initializer of its own; writing one alongside
  `embed` is rejected. This is a second exemption to `val`'s
  requires-an-initializer rule, alongside `ext` (see
  [val-var.md](val-var.md#ext--foreign-data-imports)).
- Exactly one argument, a constant string, decoded like any string: a literal's
  escapes are its value, as they are for `symbol` and `section`.
- The path resolves relative to the **declaring source file's** directory. An
  absolute path is taken as written. The resolved file must lie inside the
  project root, reached through no linked directory. The file itself may be a
  symlink when what it leads to is inside the project. An embed that escapes
  (`../../outside.txt` from `src/`, or a link to such a file) or goes through a
  linked directory is refused at the attribute with `embed.escapes_root` (``
  the `embed` path is outside the project root or goes through a linked
  directory. an embedded file must be inside the project ``) and the file is
  never read. Keep assets under the project.
- A path holding `{artifact.<id>.out}` names the output of a required artifact
  and resolves against the **root project's** directory rather than the
  declaring file's directory; the required artifact is built first. The name is
  read in the manifest that owns the declaring module: the root's own module
  names an artifact the built artifact requires, and a dependency's module names
  an artifact that dependency's `export = true` library artifact requires,
  which the consumer's build produces for it. No other template variable may
  appear in an `embed` path. See
  [manifest.md](manifest.md#artifact-requirements).
- An embed of a required artifact's output is aligned to that output's format
  word, so its bytes can be read in place: 4 for a SPIR-V module, the target's
  address size for an ELF, COFF or Mach-O image, and 1 for a format read as a
  byte stream. It needs no `#[align]`, and a larger `#[align]` still raises it.
- The annotation must be `[_]u8` or `[N]u8`; the element type must be `u8`.
  `[_]` is an inferred array length, which an `#[embed]` declaration takes from
  the file and an array literal gives its own annotation (see
  [grammar.md](grammar.md#types)). A `[_]u8` embed can be asked for its own
  length: `$length_of(LOGO)` is its element count and `$size_of(LOGO)` its byte
  count, both folded at compile time (see
  [comptime-intrinsics.md](comptime-intrinsics.md)). The explicit `[N]u8` form
  is for pinning a size by contract, not for recovering one.
- An explicit `[N]u8` whose `N` disagrees with the file is rejected, naming
  both counts. This is how a declaration pins a fixed-size asset — a boot
  sector, a ROM image — so the build fails the moment it stops being that
  size.
- Bytes are placed in read-only data exactly like any other constant byte
  array: no runtime I/O, no copy. Works for every artifact kind and target,
  freestanding included.
- Two `#[embed]` globals whose files hold byte-identical content and whose final
  section name, kind, and alignment match share **one** read-only data placement
  within a module, so their addresses compare equal. This is specific to
  embedded data — an ordinary global is never merged this way, and a named
  object's address is otherwise its own.
- A missing file, a directory where a file is required, an unreadable file, and
  a file larger than the 4,294,967,295-byte array/section limit each report once,
  naming the declaration and the resolved path.
- The embedded file is a build input: its content digest feeds the embedding
  module's incremental cutoff, so editing the asset invalidates that module
  and an untouched asset stays a cache hit — see
  [manifest.md](manifest.md#stepname--build-steps) for the equivalent
  guarantee on `[step]` `in` entries.

### `intrinsic(owner, set, name)` — a function that is an instruction or an operation

A call of a function carrying this attribute is not a call: it becomes the
instruction or operation the attribute names, inline. The arguments are
strings, and the first, the owner, says which of two forms the declaration is.
An architecture's instruction takes exactly three, and any more is refused with
`attribute.arity`. One of mirl's operations takes its options after the three.

**An architecture's instruction.** An owner that is an architecture name, the one
the manifest's `arch` selects with, names an instruction of that target's
instruction set. On the selected architecture a call is that instruction, its
operands the parameters in order and its result the return type, checked against
the target's table. On any other architecture the declaration is an ordinary
function, so its body, if it has one, is what those targets run, and a bodyless
one is left undefined there, so a call of it fails to link. SPIR-V is the target with a table today, and
[gpu.md](gpu.md#intrinsictarget-set-name--a-function-that-is-a-target-instruction)
describes the form, its sets and which instructions it may name.

**One of mirl's own operations.** The reserved owner `"mirl"` names an operation
of mirl, the compiler's intermediate language, and holds on every target. The set
is `"ir"` and the name is the operation's:

```mach
#[intrinsic("mirl", "ir", "popcnt")]
pub fun popcount(v: u64) u64;

#[intrinsic("mirl", "ir", "clz")]
pub fun clz(v: u32) u32;

#[intrinsic("mirl", "ir", "ctz")]
pub fun ctz(v: u8) u8;

#[intrinsic("mirl", "ir", "fsqrt")]
pub fun sqrt(x: f64) f64;

#[intrinsic("mirl", "ir", "fminnum")]
pub fun min_number(a: f32x4, b: f32x4) f32x4;
```

The operations it may name are the integer operations `popcnt`, `clz`, `ctz` and
`bswap`, the float operations `fsqrt`, `ffloor`, `fceil`, `fint`, `fnearest`,
`fabs`, `fcopysign`, `fma`, `fmin`, `fmax`, `fminnum` and `fmaxnum`, and the
atomic operations `atomic.load`, `atomic.store`, `atomic.add`, `atomic.and`,
`atomic.or`, `atomic.xor`, `atomic.nand`, `atomic.xchg`, `atomic.smax`,
`atomic.smin`, `atomic.umax`, `atomic.umin`, `atomic.cmpxchg` and `fence`. An
atomic subtract is `atomic.add` of the negated value, which mirl computes as its
form `atomic.sub` where the target has one.

- `popcnt`, `clz`, `ctz` and `bswap` are the bit count, the leading zero count, the
  trailing zero count and the byte reversal. A zero input counts as the operand's
  width, so `clz(0)` and `ctz(0)` of a `u64` are 64. `bswap` takes an integer of a
  whole number of bytes, and one byte reversed is itself.
- `fsqrt` is the square root. `ffloor`, `fceil`, `fint` and `fnearest` round to an
  integer toward negative infinity, toward positive infinity, toward zero and to
  the nearest with ties to even, keeping the operand's sign on a zero result.
  `fabs` clears the sign bit and `fcopysign` gives its first operand with the sign
  of its second, both keeping every other bit, a NaN's payload included. `fma`
  computes its first operand times its second plus its third with one rounding.
- `fmin` and `fmax` are IEEE 754's minimum and maximum: a NaN when either operand
  is one, and negative zero below positive zero. `fminnum` and `fmaxnum` are its
  minimumNumber and maximumNumber: the other operand when exactly one is a NaN, a
  NaN only when both are, and negative zero below positive zero.

The float operations follow mirl's float semantics, rounding to nearest with ties
to even, exactly on every CPU target. On SPIR-V each carries the precision the
environment gives the instruction it becomes. Every target computes them, with its
own instruction where its selection has one and a short sequence where it does
not.

- The atomic operations take their memory orderings as options after the name,
  one for each ordering the operation states, in its order:
  - `atomic.load` its `order`, one of `relaxed`, `acquire` or `seq_cst`
  - `atomic.store` its `order`, one of `relaxed`, `release` or `seq_cst`
  - each read-modify-write its `order`, any of `relaxed`, `acquire`, `release`,
    `acq_rel` or `seq_cst`
  - `atomic.cmpxchg` its `success`, any of the five, then its `failure`, one of
    `relaxed`, `acquire` or `seq_cst`
  - `fence` its `order`, one of `acquire`, `release`, `acq_rel` or `seq_cst`

  A missing, extra or unknown ordering, or one
  the operation does not allow there, is refused with `attribute.argument`, naming
  the operation and the orderings each of its slots takes, and an option given to
  an operation with no ordering is refused the same way.
- `atomic.load` takes the address and returns the integer it reads, `atomic.store`
  takes the address and the integer it writes and returns nothing, and a
  read-modify-write takes the address and its integer and returns the integer held
  before. `atomic.cmpxchg` takes the address, the integer expected and the one to
  store, and returns the integer it found: the exchange happened exactly where
  that is the one expected, since it fails only where they differ. `fence` takes
  nothing and returns nothing.

```mach
#[intrinsic("mirl", "ir", "atomic.add", "seq_cst")]
pub fun fetch_add(ptr: *i64, v: i64) i64;

#[intrinsic("mirl", "ir", "atomic.cmpxchg", "seq_cst", "seq_cst")]
pub fun compare_exchange(ptr: *i64, expected: i64, desired: i64) i64;

#[intrinsic("mirl", "ir", "fence", "seq_cst")]
pub fun fence();
```

A call is the operation itself, with the effects mirl states for it. A pure one
folds on constants and moves and merges as any arithmetic does, and an atomic
access or a fence keeps its place among the accesses around it as its ordering
requires. A function value of the
declaration calls a function the compiler defines, whose body is the operation.

The declaration has no body, no type parameter, no `$` parameter and no pack, and
each is refused with `op.signature`. An owner of `"mirl"` with a set other than
`"ir"`, or a name it may not name, is refused with `op.unknown`. The signature is
held to the operation's own typing where the function is declared, whether or not
anything calls it: one parameter per operand, in order, refused with
`op.operand_count`, each of the type the operand takes, and the return type the
type the operation gives, each refused with `op.signature`. For the integer
operations that is one integer parameter, scalar or vector, and a return type of
the same type, and for `bswap` the integer's width is a whole number of bytes. For
the float operations it is one float parameter, two for `fcopysign` and the four
bounds and three for `fma`, all of one type, scalar or vector, and a return type
of that type. For an atomic operation the address is a pointer and its integers
are one type, which a load's and an update's return type is too.

The declaration also states what is secret, and it may give no secret back
public, since [`:>`](secrecy.md) is the only way to a public value. A secret an
operation takes, by value or by reading memory that holds one through its address,
makes its result secret, so the return type is `^T`, or a record whose every field
is secret. It may be written only to secret memory, so the address is a `*^T`. That
holds for the integer an exchange expects too, since the memory changes only where
it matches. A declaration that states otherwise is refused with `op.signature`, and
a secret address with `secret.address`. A secret float parameter is refused with
`secret.variable_latency`, as a secret operand of any floating-point operation is.

```mach
#[intrinsic("mirl", "ir", "popcnt")]
pub fun weight(v: ^u64) ^u64;

#[intrinsic("mirl", "ir", "atomic.add", "seq_cst")]
pub fun add_secret(ptr: *^u64, v: ^u64) ^u64;
```

These checks are part of building the
module, so `mach check` does not make them.

### GPU attributes

The `gpu.` attributes shape a pipeline stage and its workgroup, the shader
interface and specialization constants. They, with the handle types a target
mints (`handle`), are described in [gpu.md](gpu.md).

### `gpu.attachment(index)`: a subpass input's input attachment

A subpass input, a handle the target declares one (on SPIR-V an `image` of `Dim`
`SubpassData`), states the input attachment it reads by this attribute, beside the
`#[gpu.storage(set, binding)]` that binds it:

```mach fragment
#[gpu.storage(0, 0)] #[gpu.attachment(0)] var albedo: SubpassInput;
```

It takes one integer constant, an unsigned 32-bit one, and a negative or wider value is
refused with `attribute.argument`. It is required on a subpass input, which is refused
without it with `handle.unbound`, and refused with `attribute.misplaced` on anything
else. The SPIR-V target emits it as `InputAttachmentIndex`. See
[gpu.md](gpu.md#gpuattachmentindex-and-subpass-inputs).

### `gpu.coherent`: every access to the record is coherent

`#[gpu.coherent]` on a `rec` makes every load and store of that type's storage
coherent: a write is made available to the other invocations that share the memory,
and a read sees what they made available. It is how memory a physical pointer
reaches is made coherent, since a `gpu.storage` qualifier reaches only its own
binding. It takes no arguments and stands on a `rec` alone. A `uni` or a `tag` is
made coherent as a member of a `gpu.coherent` record. It follows `volatile` in deciding
which accesses it marks: the path of the access, which an indirection ends, so a
pointer to a member record not declared `gpu.coherent` leaves coherence behind. It orders nothing.
See [gpu.md](gpu.md#gpuinputn--gpuoutputn--gpubuiltinstr--gpuuniformset-binding--gpustorageset-binding--gpusamplerset-binding--gpupush--gpuspecid--gpushared--shader-interface).

### `abi_type(name)` — a C type whose layout the target declares

A bodyless `def` carrying this attribute declares a C type whose size and alignment
come from the **selected target** and whose contents the program never reaches.

```mach
#[abi_type("va_list")]
pub def VaList;
```

`va_list` is the only name, and the set is closed in the front end for the reason
`intrinsic`'s instruction names are: which target a module is built for is not a property
of the source, so a typo checked only where it is acted on would go unreported on
every other build of the same library. A target that declares no layout for the
named type refuses the declaration rather than substituting a default.

The type is an opaque aggregate of the declared extent. A value of one may be
received as a parameter and passed on, and nothing else: a local binding, a record
or union field, a global, a return position, a pointer or array of one, and a cast
in either direction are each refused where they are written. See
[ext-fun.md](ext-fun.md) for the recipe and for why forwarding is the whole scope.

## Applicability

Where each attribute stands. The declarations are named by their keyword,
`ext` is an `ext` import of any kind, and `case` is a tag case. An attribute
written anywhere else is refused with `attribute.misplaced`. The last column is
a further rule the attribute's own section states.

| Attribute | Stands on | Only on |
|---|---|---|
| `deprecated` | `fun`, `rec`, `uni`, `tag`, `def`, `val`, `var`, `use`, `fwd`, `case` |  |
| `testing` | `fun`, `rec`, `uni`, `tag`, `def`, `val`, `var`, `use`, `fwd` | not an `ext` declaration |
| `expect` | `fun`, `rec`, `uni`, `tag`, `val`, `var`, `test` |  |
| `symbol` | `fun`, `val`, `var` |  |
| `section` | `fun`, `val`, `var` |  |
| `library` | `ext` |  |
| `export` | `fun`, `val`, `var` | a `pub` declaration that is not `ext` |
| `inline` | `fun` |  |
| `align` | `fun`, `rec`, `uni`, `tag`, `val`, `var` |  |
| `packed` | `rec`, `uni`, `tag` | not a `gpu.uniform`, `gpu.storage` or `gpu.push` block |
| `volatile` | `rec`, `uni`, `tag` |  |
| `at` | `val`, `var` | not `ext`, `section` or `thread` |
| `thread` | `var` | no shader interface role |
| `constant_time` | `fun`, `def` | a function with a body, or an alias of a function type that is not C-variadic and carries no mode |
| `vectorize` | `fun` |  |
| `ifconvert` | `fun` |  |
| `naked` | `fun` |  |
| `noreturn` | `fun`, `ext`, an `asm` statement | a function that states no result |
| `cold` | `fun`, `ext` |  |
| `result` | `fun`, `ext` | a function whose result is a pointer, or a tag with one case whose payload is a pointer |
| `extension` | `fun` | a function with a body |
| `embed` | `val` | a `val` that is not `ext`, checked by `embed` itself |
| `intrinsic` | `fun` | a function, whose body, if it has one, is what other targets run, and which has none for `"mirl"` |
| `handle` | `def` | a `def` with no type, checked by `handle` itself |
| `abi_type` | `def` | a `def` with no type, checked by `abi_type` itself |
| `gpu.stage` | `fun` |  |
| `gpu.workgroup` | `fun` | a function that also carries `#[gpu.stage("compute")]` |
| `gpu.depth` | `fun` | a function that also carries `#[gpu.stage("fragment")]` |
| `gpu.input` | `val`, `var` | a `var`: an input takes no initializer and a `val` needs one, so a `val` is refused for its initializer (`attribute.conflict`) |
| `gpu.output` | `val`, `var` |  |
| `gpu.builtin` | `val`, `var` | a `var` where the built-in is an input, for the same reason |
| `gpu.uniform` | `val`, `var` |  |
| `gpu.storage` | `val`, `var` |  |
| `gpu.sampler` | `val`, `var` |  |
| `gpu.attachment` | `val`, `var` | a binding of a handle the target declares a subpass input, where it is required |
| `gpu.push` | `val`, `var` |  |
| `gpu.spec` | `val`, `var` | a `var` |
| `gpu.shared` | `val`, `var` | a `var` |
| `gpu.coherent` | `rec` |  |

The set is closed. New attributes require a compiler change. A name outside it
is refused with `attribute.unknown`, and the refusal lists every attribute.

## See also

- [test.md](test.md) — `test` blocks, whose semantics `testing` gives a declaration
- [ext-fun.md](ext-fun.md) — `ext` imports, `library` and `symbol` use cases
- [visibility.md](visibility.md) — `pub` / `ext` visibility (not attribute-controlled)
- [comptime-intrinsics.md](comptime-intrinsics.md) — `$size_of` / `$align_of` as `align` arguments
- [secrecy.md](secrecy.md) — `^` secret types and the `constant_time` contract
- [asm.md](asm.md) — inline `asm`, the only body a `naked` function may have, and the extension instructions `extension` admits
- [val-var.md](val-var.md) — `val` / `var` bindings, and the `embed` exemption to `val`'s initializer requirement
- [grammar.md](grammar.md#types) — the `[_]` inferred array length `embed` introduces
- [types.md](types.md) — the SIMD vector types a shader stage computes over and `intrinsic` operates on, and the handle types `handle` declares
- [manifest.md](manifest.md) — the removed `vectorize` profile key, and content-fingerprinted build inputs (`embed`, `[step]` `in`)
