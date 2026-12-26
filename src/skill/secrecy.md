# Mach secrecy and constant-time code

`^T` marks a value whose bits must not show in timing. In every function the checker refuses source that branches on a `^` value, indexes or loads through it, or gives it to a variable-latency operation. Only `#[constant_time("soft"|"hard")]` proves anything about the emitted machine code. `^` is not confidentiality: nothing encrypts a secret, or wipes it unless you call `$zeroize`.

## Rules where other habits go wrong

```mach
use std.runtime;
use std.crypto.ct;
use std.types.bool.bool;
use std.types.size.usize;

# compare without branching and declassify only the final verdict
fun same(a: *^u8, b: *^u8, n: usize) bool {
    ret ct.eq_bytes(a, b, n):>u8 == 1;
}

fun values(k: ^u32, w: ^u64, x: ^f64, n: u32, table: *^u8, i: ^usize) {
    # comparing a secret is fine, branching on the result is not: use mask arithmetic, ct.select_*
    # or :> a verdict
    val hit: ^bool = k > 10;
    # wrong: if (k > 10) { } -> secret.branch
    # wrong: for (k < n) { } -> secret.branch
    # a secret LEFT operand of && or || is a branch, a secret right one only taints
    val both: ^bool = n == 2 && k == 1;
    # wrong: val both: ^bool = k == 1 && n == 2; -> secret.branch
    # no table lookup by a secret: scan the whole table
    val s: ^u8 = ct.lookup_u8(table, 256, i);
    # wrong: val s: ^u8 = table[i]; -> secret.index
    # no /, % or float arithmetic on a secret, on any target
    val f: ^f64 = x;
    # wrong: val f: ^f64 = x * 2.0; -> secret.variable_latency
    val q: ^u32 = k >> 3;
    # wrong: val q: ^u32 = k / n; -> secret.variable_latency
    # wrong: val q: ^u32 = k % 7; -> secret.variable_latency
    # only :>T drops ^, and T is the operand's type less the outer ^. narrow first
    val low: u8 = (w::^u8):>u8;
    # wrong: val low: u8 = w::u8; -> secret.cast_qualifier
    # wrong: val low: u64 = w:~u64; -> secret.cast_qualifier
    # wrong: val low: u32 = w:>u32; -> secret.strip_target
    # wrong: val low: u64 = w:^u64; -> syntax.expected_token
}

fun arrays() {
    var key:   [4]^u8 = [4]^u8{1, 2, 3, 4};  # spell the secret element type
    var whole: ^[4]u8 = [4]u8{1, 2, 3, 4};   # a public array lifts to ^[N]T, never to [N]^T
    var view:  [4]^u8 = whole;               # ^[N]T coerces to [N]^T
    # wrong: var view: [4]^u8 = [4]u8{1, 2, 3, 4}; -> type.mismatch
}
```

```mach
use std.runtime;
use std.print;
use std.types.size.usize;

rec Key  { x: ^u32; }
rec Wide { x: ^u32; y: u32; }

# a run-time secret, not a compile-time value
val K: ^u64 = 7;

ext fun printf(fmt: *u8, ...) i32;

val PAD: u64 = 0;
# wrong: #[align(K)] val PAD: u64 = 0; -> secret.comptime

fun take($n: u64) u64 { ret n; }
# wrong: fun take($n: ^u64) u64 { ret 0; } -> secret.comptime

# *^u8 is a public address of secret bytes, the normal buffer. ^*u8 is a secret address
fun address(p: *^u8, q: ^*u8) ^u8 {
    ret p[0];
    # wrong: ret q[0]; -> secret.address
    # wrong: ret @q; -> secret.address
}

# secret storage never gets a public alias, in either direction
fun alias(p: *^u8, u: *u8) {
    val same: *^u8 = p;
    # wrong: val a: *u8 = p::*u8; -> secret.cast_qualifier
    # wrong: val a: *^u8 = u::*^u8; -> secret.cast_qualifier
    # wrong: val a: usize = p:~usize; -> secret.cast_qualifier
    # wrong: val a: ptr = p::ptr; -> secret.ptr_erase
    # wrong: val a: *u8 = p:>*u8; -> secret.strip_target
}

# a pointer cast keeps each shared byte's secrecy, and both ways beneath a pointer field. narrowing
# is fine, widening only over one class. only a by-value aggregate cast turns a byte public to secret
fun words(p: *^u8) *^u64 { ret p::*^u64; }
fun head(p: *Wide) *Key { ret p::*Key; }
# wrong: fun head(p: *Key) *Wide { ret p::*Wide; } -> secret.cast_qualifier

fun output(k: ^u64) {
    # a secret never chooses code or layout. declassify at the use if you mean the value
    val a: u64 = take(K:>u64);
    # wrong: val a: u64 = take(K); -> secret.comptime
    # wrong: $if (K > 3) { } -> secret.comptime
    # wrong: var a: [K]u8; -> secret.comptime
    # output is a public place: write :>T at the argument (std also refuses a *^T)
    print.printlnf("{}", k:>u64);
    # wrong: print.printlnf("{}", k); -> comptime.user_error
    # wrong: printf("%llu", k); -> secret.variadic
}

# a secret error is never silenced, #[expect] takes warnings only
fun quiet() {}
# wrong: #[expect("secret.branch")] fun quiet() {} -> expect.error_key
```

## Types and propagation

| Type | Meaning |
|---|---|
| `^u32`, `^Rec` | secret value |
| `^[32]u8`, `[32]^u8` | secret array, public array of secrets. Elements read as `^u8`, a window `x[s, n]` of the first is `^[n]u8` |
| `*^u8` | public pointer to secret bytes, index and deref freely |
| `^*u8` | secret pointer, every access through it refused |
| `^Tag` | also hides which case is active |

`^` binds to the type on its right, nests with `*` and `[N]` in any order, and `^^T` is `^T`.

- A public value or literal lifts to `^T` implicitly (`var s: ^u32 = 5;`), or by cast (`x::^u16`).
- Any operation with a secret operand is secret, comparisons included. A literal beside it stays public, so `3` in `v << 3` is no secret shift count.
- A read from a secret container is secret, `?x` of a `^T` is `*^T`, and `@p` of `*^T` is `^T`.
- Everything the rules above do not refuse (arithmetic, multiply, shifts, comparisons, stores, calls, returns) accepts secrets in any function.
- Comparing addresses with a `*^T` on either side gives a public `bool`. Comparing two `^*T` gives a secret.
- Generic and pack (`va: ...`) bodies are checked per instance: a `larger[T]` that branches on `a > b` compiles for `u64` and is refused (`secret.branch`) at `larger[^u64]`.

## Declassification

`x:>T` gives a public copy, usable for anything (branch, index, length, public memory or result, any callee), in a constant-time function too. The source stays secret, and only the part declassified is public: `t.lo:>u32` leaves `t.hi` secret. On a pointer it publishes the address alone (`^*^u8` to `*^u8`). On a `^Tag` it keeps the payload qualifiers: `o:>opt[u64]`, then `sel`.

The build takes each `:>` on trust. `mach check . --declassified` lists the project's own on stdout as `file:line:column: function: type` (plain lines even under `--report json`, a generic cast once with `T`).

## Comptime: `$is_secret` and `$holds_secret`

`$is_secret(T)` asks about the outermost `^`. `$holds_secret(T)` asks whether any byte is secret, following pointers.

| Operand | `$is_secret` | `$holds_secret` |
|---|---|---|
| `^u64`, `^Pair`, `^[4]u8`, `^*u8` | true | true |
| `*^u8`, `[4]^u8`, `Box[^u64]`, `rec S { id: u64; key: ^[32]u8; }` | false | true |
| `u64`, `[32]u8`, `Box[u64]`, `ptr` | false | false |

- A reflection walk asks `$is_secret(f.type)` per field (`$holds_secret` of the record would redact public fields too), and `$is_secret($pointee_of(f.type))` for a pointer field.
- A memory primitive asks `$holds_secret(T)` to pick a raw or a secret-safe kernel.
- Shape predicates see only the outermost constructor, so `$is_integer(^u64)`, `$is_record(^Rec)` and `$is_pointer(^*u8)` are false.
- `$size_of`, `$align_of`, `$length_of`, `$offset_of`, `$discriminant_of` and `$cases` see through `^`. `$type_name`, `$type_id` and type equality do not (`^u64 == u64` is false).
- `$each x in KEY` over a secret constant array is fine, each `x` a run-time `^T`.
- `#[embed]` into `^[_]u8` is `embed.type`. Embed public and copy into a `^` `var` at the use.

```mach
use std.runtime;
use std.types.size.usize;

rec Session { id: u64; key: ^[4]u8; }

val KEY: ^[2]u8 = [2]u8{1, 2};

fun secret_fields[T]() usize {
    var n: usize = 0;
    $each f in $fields(T) {
        $if ($is_secret(f.type)) { n = n + 1; }
    }
    ret n;
}

fun walk() usize {
    var acc: ^u8 = 0;
    $each x in KEY { acc = acc ^ x; }
    ret secret_fields[Session]();
    # wrong: ret secret_fields[^Session](); -> comptime.fields_not_record
    # wrong: $if ($is_integer($pointee_of(^*u64))) { } -> comptime.pointee_of
}
```

## `#[constant_time(mode)]`

On a `fun` with a body (or a `def` of a function type). The build then proves on the final encoded code, after optimization and register allocation:

- no branch, loop, index, address or division depends on a secret
- no instruction whose timing depends on its operands receives one, under the target's timing list
- none reaches public memory, a public result or a public argument except through `:>T`
- a secret is passed only to callees the caller may trust

| Mode | Behaviour |
|---|---|
| `"soft"` | Proven under every timing mode the processor may offer. Turns the hardware mode (aarch64 DIT) on around itself where the processor has it and runs without it where not. Builds on every machine target |
| `"hard"` | Proven only under modes the build guarantees. A target that does not guarantee the timing of every instruction used fails with `secret.target_unguaranteed`, naming the feature |

Use `"soft"` unless the build must fail where the hardware promise is missing. Constant time is a working feature on linux x86-64 and linux aarch64 and experimental elsewhere. A `hard` build on x86-64 proves nothing about another target, so build each with `mach build -t <target>`. See the `targets` reference.

### Calls

A call trusts the callee's declaration and never reads its body. A constant-time function may pass a secret (any argument of a type `$holds_secret` is true of) only to a callee that is all of:

- named directly, or reached through a value of a marked function type
- declared `#[constant_time]` (a generic's instances take its mode)
- not `#[weak]` and not `ext`
- in a mode the caller may rely on: a soft caller takes either, a hard caller takes hard, or soft only where the build guarantees every mode (x86-64, aarch64 with `dit`, riscv with `zkt`, plus `zvkt` with a vector unit)

A call that passes no secret may go anywhere, unless a secret sits in memory the callee could reach. A trusted callee's result is as declared, so a public status may decide a branch even after it was handed a secret. A constant-time function is inlined only into a constant-time one that trusts it, and a plain function is never inlined into one.

### Marked function types

```mach
use std.runtime;
use std.types.size.usize;

#[constant_time("soft")]
def Seal: fun(*^u8, usize) ^u64;

rec Cipher { id: u64; seal: Seal; }

fun plain(data: *^u8, n: usize) ^u64 { ret 0; }

#[constant_time("soft")]
fun first(data: *^u8, n: usize) ^u64 { ret data[0]::^u64; }

# the mode is required, there is no bare form
fun nop() {}
# wrong: #[constant_time] fun nop() {} -> attribute.arity
# wrong: #[constant_time("strict")] fun nop() {} -> attribute.argument
# wrong: #[oblivious] fun nop() {} -> attribute.unknown

#[constant_time("soft")]
fun seal_with(c: *Cipher, raw: fun(*^u8, usize) ^u64, data: *^u8, n: usize) ^u64 {
    ret c.seal(data, n);
    # wrong: ret plain(data, n); -> secret.call_untrusted
    # wrong: ret raw(data, n); -> secret.call_untrusted
}

fun build(raw: fun(*^u8, usize) ^u64) Cipher {
    val seal: Seal = first;
    # wrong: val seal: Seal = plain; -> type.mismatch
    # wrong: val seal: Seal = raw:~Seal; -> cast.invalid
    ret Cipher{id: 1, seal: seal};
}

# wrong: #[constant_time("soft")] def Word: u64; -> attribute.misplaced
# wrong: #[constant_time("soft")] ext fun foreign(k: ^u64) ^u64; -> attribute.misplaced
```

- Only a `def` alias marked with the attribute spells a marked type. A soft type holds soft and hard functions, a hard type only hard ones, and neither holds an unmarked, `#[weak]` or `ext` one.
- Hard converts to soft, and any marked type to the plain type, with no cast. Nothing converts the other way. `nil` converts to a marked type.
- The mode has no ABI effect.

### `secret.unverifiable`

Only `mach build` reports it, when the walk of the machine code finds what the source checker could not see. It names the function and reason. Common causes:

- an `asm` block that branches on, addresses with or divides a secret, or moves one into a public local, result, argument or store (the rules are in the `asm` topic)
- a secret float moved on riscv
- a by-value record whose secret and public members share one float or vector register (x86-64 System V): pass a pointer, or reorder the members
- a `#[thread]` variable named on darwin
- an indirect jump, an instruction the tables leave undecided, or an `asm` write of `fpcr` or the DIT bit

## Memory

- `x = 0` on a register-held `^` local is not a wipe. `$zeroize(p, count)` zeroes `count` values at `p` (`*T` of any secrecy, no cast), and no pass removes, narrows or merges it or makes it a `memset` call. A secret `count` is `secret.variable_latency`.
- No other store is a wipe. Release removes a loop of zeros into secret memory that nothing reads afterwards.
- Stack slots, spills and registers are not wiped on return. Wipe long-lived buffers yourself.
- A value of a type holding a secret has its padding zeroed when built, and copies move it whole. A public value's padding and a union's or tag's unused bytes may hold an old secret, so write and send records member by member.
- The check types those bytes as declared: a constant-time function that reads a union member other than the last written builds, and may branch on a stale secret.
- In a constant-time function a copy or fill of a secret needs a compile-time length, `$zeroize` excepted.

## std

`std.crypto.ct` has the branch-free compare, select, scan, copy and wipe, safe to pass secrets from constant-time code. `std.memory.secret` is page-locked secret storage. See the `std` reference.

## Diagnostic keys

The examples above show the other `secret.` keys. `mach check` and the language server report them all except those marked build.

| Key | Cause |
|---|---|
| `secret.address` | any access through a `^*T` (`@p`, `p[i]`, `p.x`). Build for an `#[intrinsic]` declaration |
| `secret.variable_latency` | also a float intrinsic (build for a float `#[intrinsic]` declaration) and a secret `$zeroize` count |
| `secret.variadic` | a secret, or a value holding one, into a C variadic, a spread pack included |
| `secret.ptr_erase` | `*^T`, or a pointer to a type holding a `^`, to `ptr` (`type.mismatch` when implicit) |
| `secret.tag_case` | `sel` on a `^Tag`. `:>` the tag, or keep cases public |
| `secret.variant_mismatch` | `uni` variants, or a generic instance of them, disagree on secrecy. A `tag`'s cases may differ |
| `secret.variant_unprovable` | pointer cast between generic layouts it cannot compare. Match sizes and alignments |
| `op.signature` | build. An `#[intrinsic]` declaration takes a `^` value, or reads memory holding one, yet returns public or writes public memory. Return `^T` or a record of `^` fields, take `*^T` |
| `secret.unverifiable` | build. The machine-code walk refused the function |
| `secret.target_unguaranteed` | build. `hard` on a target without the timing guarantee |
| `secret.target_unenforceable` | build, warning. Constant-time function on wasm |
| `secret.target_unverifiable` | build. Constant-time function on SPIR-V |

## Not guaranteed

Confidentiality, memory hygiene, cache and power side channels, out-of-bounds accesses (indexing past a narrowed pointer cast included), anything after `:>T`, the code of unmarked functions (their `asm` may read a secret left in a register, a caller's frame or a global), and processor behaviour beyond the vendor timing lists. On x86-64 the list is Intel's. AMD publishes none.
