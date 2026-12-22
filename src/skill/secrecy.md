# Mach secrecy and constant-time code

`^T` marks a value whose bits must not show in timing. In every function the checker refuses source that branches on a `^` value, indexes or loads through it, or gives it to a variable-latency operation. That promises nothing about the emitted code: only `#[constant_time("soft"|"hard")]` proves the same of a function's machine code. `^` is not confidentiality: nothing encrypts a secret, and nothing wipes it unless you call `$zeroize`.

## Rules where other habits go wrong

**1. Compare secrets without branching.** C's `if (memcmp(mac, tag, n) == 0)` and Rust's `==` are refused when an operand is `^`, in any function, attribute or not. A comparison is fine. Branching on its result is not. Compute a secret flag, then declassify only the final verdict.

```mach fragment
ret ct.eq_bytes(a, b, n):>u8 == 1;     # verdict declassified once, then public
# wrong: if (k > 10) { ret 1; } -> secret.branch
# wrong: for (i < k) { i = i + 1; } -> secret.branch
# wrong: ret a == 1 && b == 2; -> secret.branch
```

A secret left operand of `&&` or `||` is a branch. A secret right operand only makes the result secret.

**2. No table lookup by a secret.** S-box code from C (`sbox[k]`) is refused. Scan the whole table with `ct.lookup_u8`, `lookup_u32` or `lookup_u64`.

```mach fragment
ret ct.lookup_u8(table, 256, k);
# wrong: TABLE[k] -> secret.index
```

**3. No `/` or `%`, and no float arithmetic, on a secret.** Their latency depends on the operands on every target.

```mach fragment
# wrong: k / n -> secret.variable_latency
# wrong: a % 7 -> secret.variable_latency
# wrong: k * 2.0 -> secret.variable_latency      (k: ^f64)
```

**4. `:>T` is the only way to remove `^`, and `T` is exactly the operand's type with the outer `^` dropped.** `::` and `:~` can add `^` but never drop it. To publish part of a wide secret, narrow inside the secret type first, then strip.

```mach fragment
ret (k::^u8):>u8;                       # k: ^u64. narrow, then declassify
# wrong: k::u64 -> secret.cast_qualifier
# wrong: a:~u64 -> secret.cast_qualifier
# wrong: k:>u32 -> secret.strip_target
# wrong: a:^u32 -> syntax.expected_token
```

**5. Where the `^` sits matters.** `*^u8` is a public address of secret bytes, the normal buffer type. `^*u8` is a secret address, and any access through it is refused.

```mach fragment
# wrong: @p -> secret.address        (p: ^*u8)
# wrong: p[0] -> secret.address      (p: ^*u8)
```

**6. Secret storage never gets a public alias.** A `*^T` does not cast to `*T`, to `ptr` or to an integer, and a `*T` does not cast to `*^T`. The cast would let a secret be written through one alias and read back public through the other.

```mach fragment
# wrong: p::*u8 -> secret.cast_qualifier       (p: *^u8)
# wrong: p::*^u8 -> secret.cast_qualifier      (p: *u8)
# wrong: p::ptr -> secret.ptr_erase            (p: *^u8)
# wrong: p:~usize -> secret.cast_qualifier     (p: *^u8)
# wrong: p:>*u8 -> secret.strip_target         (p: *^u8. stripped, *^u8 is still *^u8)
```

**7. An array literal of secrets is spelled with the secret element type.** A public array lifts to `^[N]T`, never to `[N]^T`. A `^[N]T` coerces to `[N]^T` with no syntax.

```mach fragment
var k: [4]^u8 = [4]^u8{1, 2, 3, 4};
var w: ^[4]u8 = [4]u8{1, 2, 3, 4};     # also fine
var e: [4]^u8 = w;                      # fine: secret moves inward
# wrong: var x: [4]^u8 = [4]u8{1, 2, 3, 4}; -> type.mismatch
```

**8. The attribute needs a mode.** There is no bare form, and v6's `#[oblivious]` is gone.

```mach fragment
#[constant_time("soft")]
# wrong: #[constant_time] -> attribute.arity
# wrong: #[constant_time("strict")] -> attribute.argument
# wrong: #[oblivious] -> attribute.unknown
```

**9. A constant-time function passes secrets only to constant-time callees.** The callee must be marked `soft` or `hard`, must not be `#[weak]`, and must not be `ext`. A function pointer must have a marked function type (see [Marked function types](#marked-function-types)). Calls that pass only public values, with no secret where the callee can reach it, may go anywhere.

```mach fragment
# wrong: plain(?t) -> secret.call_untrusted    (plain unmarked, t: ^u64)
# wrong: f(k) -> secret.call_untrusted         (f: fun(^u64) ^u64, a plain function type)
```

**10. A wipe of a local is not a wipe.** `x = 0` on a register-held `^` local may never touch memory. Wipe memory with `$zeroize(p, count)` or `ct.zeroize`.

**11. A secret never chooses code or layout.** A `val K: ^u64` is a run-time secret. Use it where a compile-time value is required and it is refused. Declassify at the use if you mean the value.

```mach fragment
take(K:>u64)                            # fun take($c: u64)
# wrong: $if (K > 3) { ret 1; } -> secret.comptime
# wrong: var buf: [K]u8; -> secret.comptime
# wrong: #[align(K)] -> secret.comptime
# wrong: fun take($n: ^u64) u64 -> secret.comptime
```

**12. Output is a public place.** C varargs and std formatting refuse a secret. Write `:>T` at the argument.

```mach fragment
print.printlnf("{}", k:>u64);
# wrong: c_printf("%lu\n", k) -> secret.variadic
# wrong: print.printlnf("{}", k) -> comptime.user_error
```

**13. A secret error is never silenced.** `#[expect]` only acknowledges warnings.

```mach fragment
# wrong: #[expect("secret.branch")] -> expect.error_key
```

## Secret types

| Type | Meaning |
|---|---|
| `^u32` | secret integer |
| `^[32]u8` | secret array. Elements read as `^u8`, a window `x[s, n]` is `^[n]u8` |
| `[32]^u8` | public array of secret elements |
| `*^u8` | public pointer to secret bytes. Index and deref freely, results are `^u8` |
| `^*u8` | secret pointer. Every access through it is refused |
| `^Rec`, `^Tag` | secret aggregate. `^Tag` also hides which case is active |
| `rec R { k: ^u64; n: u64; }` | public record with a secret field |
| `^^T` | same as `^T` |

`^` binds to the type on its right and nests with `*` and `[N]` in any order.

## How secrecy propagates

| Rule | Example |
|---|---|
| public lifts to secret implicitly | `val s: ^u32 = salt;` with `salt: u32` |
| a literal is public, and lifts | `var s: ^u32 = 5;` |
| any operation with a secret operand is secret, comparisons included | `a + b`, `a == b` give `^u32`, `^u1` |
| a secret combined with a literal stays secret, the literal stays public | `v << 3` is secret, `3` is no secret shift count |
| reading from a secret container is secret | `k.d[0]` of `d: ^[32]u8` is `^u8` |
| `?x` of a `^T` is `*^T`, `@p` of `*^T` is `^T` | |
| casting to a secret type is ordinary | `x::^u16`, `(c & 1)::^u16` |
| nothing becomes public except through `:>T` | |
| a value declassified in part is public only in that part | `t.lo:>u32` leaves `t.hi` secret |
| `:>` of a pointer makes only the address public | `^*^u8` to `*^u8` |
| `:>` of `^Tag` keeps its payload qualifiers | `o:>opt[u64]` then `sel` on the result |

Integer arithmetic, bitwise ops, shifts (by constant or variable), comparisons, stores, copies, calls and returns all accept secrets in any function. Multiply is also accepted everywhere, and is checked per target only inside a `#[constant_time]` function (see [Target capabilities](#target-capabilities)).

Generic bodies and pack (`va: ...`) bodies are checked per instance. A `T` bound to `^u64` is gated exactly as a spelled `^u64`, so a generic `larger[T]` that branches on `a > b` compiles for `u64` and is refused (`secret.branch`) at `larger[^u64]`.

Address comparison (`==`, `!=`, `<`, `<=`, `>`, `>=`) between `*^T` and any pointer gives a public `bool`, since the addresses are public. Between two `^*T` the result is secret.

## The gates

Checked in every function, by `mach check` and the language server:

| Construct with a secret | Key | Write instead |
|---|---|---|
| `if`/`for` condition, left of `&&`/`\|\|` | `secret.branch` | mask arithmetic, `ct.select_*`, or `:>` a verdict |
| array or pointer index | `secret.index` | `ct.lookup_*` |
| access through a `^*T` | `secret.address` | keep the pointer public (`*^T`) |
| `/`, `%`, float op, float intrinsic | `secret.variable_latency` | restructure, or declassify |
| `sel` on a `^Tag` | `secret.tag_case` | `:>` the tag, or keep cases public |
| argument of a C variadic | `secret.variadic` | `:>T` at the argument |
| comptime position | `secret.comptime` | `:>T` at the use |
| `::`/`:~` dropping `^`, adding `^` to a pointee | `secret.cast_qualifier` | `:>T` for values, never for pointees |
| `:>T` whose `T` is not the operand stripped | `secret.strip_target` | narrow first: `(k::^u8):>u8` |
| `*^T` (or a type holding one) to `ptr` | `secret.ptr_erase`, or `type.mismatch` when implicit | keep it typed |
| `uni` variants that differ in secrecy | `secret.variant_mismatch` | all secret or all public |
| pointer cast between generic layouts it cannot compare | `secret.variant_unprovable` | match sizes and alignments |

## Declassification

`x:>T` gives a public copy. The source keeps its secrecy. After `:>`, the value may decide a branch, form an index, address or length, go to public memory, be returned public and be passed to any function, in a constant-time function too.

Each `:>` is an author's claim. List them for review:

```sh
mach check . --declassified
```

```text
src/bin/main.mach:36:10: main: ^u64
```

One line per `:>` in the project's own modules: `file:line:column: function: type`. The function is `test <name>` in a test and `<module>` outside both. A cast in a generic body is listed once, with `T` for a type parameter. The listing goes to stdout and stays plain lines under `--report json`.

## Pointers and casts over secret storage

- A `^T` is stored only through a `*^T`.
- `::` and `:~` between pointer types are compared byte by byte over what both types cover. Every shared byte must have the same class. A narrowing is accepted. A widening is accepted only when every byte of both types has one class. Beneath a pointer field the match must be exact both ways.

```mach fragment
fun words(p: *^u8) *^u64 { ret p::*^u64; }   # fine: one class throughout
fun head(p: *Wide) *Key  { ret p::*Key; }    # fine: narrowing
# wrong: fun widen(p: *Key) *Wide { ret p::*Wide; } -> secret.cast_qualifier
```

(`rec Key { x: ^u32; }`, `rec Wide { x: ^u32; y: u32; }`. The extra `y` could be the next `Key`'s secret.)

- A by-value cast of an aggregate is the one place a byte may turn from public to secret.
- `$holds_secret` decides `ptr` erasure: a `*T` whose `T` holds a secret anywhere, through pointer fields too, is not a `ptr`.
- Secrecy holds for in-bounds accesses only. Indexing past a narrowed pointer is out of bounds and not covered.

## Comptime: `$is_secret` and `$holds_secret`

| Operand | `$is_secret` (outermost `^`) | `$holds_secret` (any byte) |
|---|---|---|
| `^u64`, `^Pair`, `^[4]u8`, `^*u8` | true | true |
| `*^u8` | false | true |
| `[4]^u8` | false | true |
| `rec S { id: u64; key: ^[32]u8; }` | false | true |
| `Box[^u64]` | false | true |
| `u64`, `[32]u8`, `Box[u64]`, `ptr` | false | false |

- A reflection walk asks `$is_secret(f.type)` per field. Asking `$holds_secret` of the record would redact public fields too.
- A memory primitive asks `$holds_secret(T)` to choose between a raw kernel and `$zeroize`.
- For a pointer field, ask `$is_secret($pointee_of(f.type))`.
- Shape predicates answer about the outermost constructor, so `$is_integer(^u64)`, `$is_record(^Rec)` and `$is_pointer(^*u8)` are false. A walk that classifies scalars and records and `$error`s on the rest refuses secrets by itself.
- `$size_of`, `$align_of`, `$length_of`, `$offset_of`, `$discriminant_of` and `$cases` see through `^`. `$type_name`, `$type_id` and type equality do not, so `^u64 == u64` is false.
- `$each x in KEY` over a secret constant array is fine. Each `x` is a run-time `^T` held to every gate.

```mach
use std.runtime;
use std.types.size.usize;

rec Session { id: u64; key: ^[4]u8; }

fun secret_fields[T]() usize {
    var n: usize = 0;
    $each f in $fields(T) {
        $if ($is_secret(f.type)) { n = n + 1; }
    }
    ret n;
}

$if (!$holds_secret(Session)) { $error("Session holds a secret"); }
$if ($is_secret(Session))     { $error("Session itself is public"); }
$if ($is_secret(*^u8))        { $error("a pointer to secret storage is public"); }
$if (!$holds_secret(*^u8))    { $error("but it holds a secret"); }
$if ($is_integer(^u64))       { $error("^u64 is not an integer to the shape predicates"); }
$if ($size_of(^u64) != 8)     { $error("size sees through ^"); }

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    ret (secret_fields[Session]() - 1)::i64;
}
```

```mach fragment
# wrong: $each x in $fields(^R) { } -> comptime.fields_not_record
# wrong: $pointee_of(^*u64) -> comptime.pointee_of
# wrong: #[embed("x.bin")] val K: ^[_]u8; -> embed.type
```

Embed a key public and copy it into a `^` `var` where it is used.

## `#[constant_time(mode)]`

Applies to a `fun` with a body, or a `def` of a function type. On a function it makes the build prove, on the final encoded code after optimization and register allocation:

- no branch, loop, index, address or division depends on a secret
- no instruction whose timing depends on its operands receives a secret, under the target's timing list
- no secret reaches public memory, a public result or a public argument except through `:>T`
- a secret is passed only to callees the caller may trust (below)

The function needs no attribute to compute on secrets. Without it, the source gates hold and nothing is promised about the emitted code.

| Mode | Behaviour |
|---|---|
| `"soft"` | Proven under every timing mode the processor may offer. The function saves, turns on and restores the hardware timing mode (aarch64 DIT) around itself where the processor has it, and runs without it where it does not. Builds on every machine target. |
| `"hard"` | Proven only under modes the build guarantees. A target that does not guarantee the timing of every instruction used is refused at build time with `secret.target_unguaranteed`, naming the missing feature. |

Use `"soft"` unless the build must fail where the hardware promise is missing. A `hard` function that builds on x86-64 proves nothing about aarch64 or riscv64. Build each target.

### Calls

A call trusts the callee's declaration and never reads its body. A constant-time function may pass a secret (any argument where `$holds_secret` of its type is true) only to a callee that is:

- named directly, or reached through a value of a marked function type
- declared `#[constant_time("soft")]` or `("hard")`. A generic's instances take its mode
- not `#[weak]`, and not `ext`
- in a mode the caller may rely on: a soft caller may call either. A hard caller may call hard, or soft only where the build guarantees every mode (every x86-64 build, aarch64 with `dit`, riscv64 with `zkt`, plus `zvkt` with a vector unit)

Anything else is `secret.call_untrusted`. A trusted callee's result is as its declaration states, so a public status it returns may decide a branch even after it was handed a secret.

A constant-time function is inlined only into another constant-time function that trusts it. A plain function is never inlined into one.

### Marked function types

```mach
use std.runtime;
use std.types.bool.bool;
use std.types.size.usize;

#[constant_time("soft")]
def Seal: fun(*^u8, usize) ^u64;

rec Cipher { id: u64; seal: Seal; }

#[constant_time("soft")]
fun sum(data: *^u8, n: usize) ^u64 {
    var acc: ^u64  = 0;
    var i:   usize = 0;
    for (i < n) {
        acc = acc + data[i]::^u64;
        i   = i + 1;
    }
    ret acc;
}

#[constant_time("soft")]
fun seal_with(c: *Cipher, data: *^u8, n: usize) ^u64 {
    ret c.seal(data, n);
}

# public addresses order freely, even to secret storage
fun overlap(a: *^u8, an: usize, b: *^u8, bn: usize) bool {
    ret a <= ?b[bn - 1] && b <= ?a[an - 1];
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var buf: [3]^u8 = [3]^u8{1, 2, 3};
    var c:   Cipher = Cipher{id: 1, seal: sum};
    if (!overlap(?buf[0], 3, ?buf[1], 1)) { ret 1; }
    ret (seal_with(?c, ?buf[0], 3):>u64 - 6)::i64;
}
```

- A marked alias names a function type carrying the mode. A soft type holds soft and hard functions, a hard type only hard ones.
- Hard converts to soft, and any marked type converts to the plain type, with no cast. Nothing converts the other way, and no cast adds a mode.
- The mode has no ABI effect. `nil` converts to a marked type.

```mach fragment
# wrong: val seal: Seal = sum_bytes; -> type.mismatch      (sum_bytes unmarked, or #[weak])
# wrong: val seal: Seal = raw:~Seal; -> cast.invalid
# wrong: #[constant_time("soft")] def Word: u64; -> attribute.misplaced
# wrong: #[constant_time("soft")] #[symbol("foo")] ext fun foo(k: ^u64) ^u64; -> attribute.misplaced
```

### What `secret.unverifiable` means

Reported by `mach build` only, never by `mach check`, when the walk of a constant-time function's encoded code finds what the source checker could not see. It names the function and the reason. Common causes:

- an `asm` block that branches on, addresses with, or divides a secret, or moves one into a public local, result, argument or store
- a secret float moved on riscv64, where Zkt lists no float instruction
- a record passed by value whose secret and public members share one float or vector register (x86-64 System V). Pass it by pointer, or order the members so they fall in different pieces
- a `#[thread]` variable named in a constant-time function on darwin
- an indirect jump, an instruction the tables leave undecided, or an `asm` write of `fpcr` or of the DIT bit

The rules an `asm` block inside a constant-time function is held to are in `mach skill asm`.

## Target capabilities

| Target | `soft` | `hard` | Secret multiply in a constant-time function | Secret float move |
|---|---|---|---|---|
| x86-64 (any OS) | builds | builds | always constant time | admitted |
| linux aarch64 | builds, DIT switched where present | refused unless `ext = ["dit"]` | needs DIT (soft runs it anyway) | admitted under DIT |
| darwin aarch64 | builds | builds (DIT in baseline) | constant time | admitted |
| linux riscv64 | builds | refused unless `ext = ["zkt"]` | needs `m` and `zkt` (soft admits it without) | refused (`secret.unverifiable`) |
| wasm32 | builds with warning `secret.target_unenforceable` | refused (`secret.target_unguaranteed`) | | |
| SPIR-V | refused (`secret.target_unverifiable`) | refused | | |

Constant time is a working feature on linux x86-64 and linux aarch64. Every other target is experimental: the same checks run, without independent cross-checking. Without `zvkt`, a constant-time function on riscv keeps vector lanes in scalar registers.

Select the timing feature per target in `mach.toml`:

```toml
[target.linux-aarch64-dit]
arch = "aarch64"
sys  = "linux"
abi  = "aapcs64"
ext  = ["dit"]

[target.linux-riscv64-zkt]
arch = "riscv64"
sys  = "linux"
abi  = "lp64d"
ext  = ["zkt"]
```

Selecting an extension asserts every machine the binary runs on has it. It never turns a mode on.

`$mach.build.ct_mul(op, width)` folds to 1 when that multiply is constant time under modes the build guarantees, the bar `hard` is held to. `op` is `low`, `high_u`, `high_s`, `high_su`, `wide_u` or `wide_s`. `width` is 8, 16, 32, 64 or 128. It is 1 for every cell on x86-64. For `low` at 64 it is 0 on linux aarch64 and linux riscv64, and 1 with `dit` or `zkt` selected. Use it to choose a fallback in a `soft` function. It cannot rescue a `hard` one: without `dit` or `zkt`, a `hard` function is refused on linux aarch64 and riscv64 whatever it contains, since no instruction's timing is guaranteed there.

```mach
use std.runtime;

#[constant_time("soft")]
fun product(a: ^u64, b: ^u64) ^u64 {
    $if ($mach.build.ct_mul(low, 64) == 1) {
        ret a * b;
    }
    $or {
        # shift and add, every step taken whatever the bits are
        var acc: ^u64 = 0;
        var i:   u64  = 0;
        for (i < 64) {
            val bit: ^u64 = (b >> i) & 1;
            acc = acc + ((a << i) & (0 - bit));
            i   = i + 1;
        }
        ret acc;
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    ret (product(argc::u64, 6):>u64 - 6)::i64;
}
```

A secret 128-bit `/` or `%` is refused like any secret division. The compiler never substitutes a loop for a multiply it cannot clear. It refuses.

## Memory: wiping, padding, hygiene

- `$zeroize(p, count)` zeroes `count` values at `p` (`*T` of any secrecy, no cast). No pass removes, narrows or merges it, and it never becomes a `memset` call. `count` must be public.
- Any store through a pointer that escapes the function survives too, whatever attributes the function carries. A store to a register-promoted local is not a wipe.
- Stack slots, spills and registers are not wiped on return. Wipe long-lived buffers yourself.
- A value of a type holding a secret has its padding zeroed when built, and copies move it whole. A public aggregate's padding and a union's unwritten bytes are unspecified and may hold an old secret. Write and send records member by member.
- Inside a constant-time function, a copy or fill of a secret needs a length known at compile time. `$zeroize` is the exception.

```mach fragment
# wrong: $zeroize(p, n); -> secret.variable_latency     (n: ^u64)
```

## std facilities

`std.crypto.ct` (every computational function is `#[constant_time("soft")]`, so a constant-time caller may pass secrets to it):

| Function | Use |
|---|---|
| `is_zero[T](a)`, `eq[T](a, b)`, `lt[T](a, b)`, `gt[T](a, b)` | secret `^u8` flag, 0 or 1. Unsigned `T` |
| `mask_u8/u16/u32/u64/usize(flag)` | flag to all-ones or zero mask |
| `select_u8/u16/u32/u64/usize(flag, a, b)` | `a` when flag is 1, else `b`, branch-free |
| `eq_bytes(a, b, len)` | buffer equality flag, time depends on `len` only |
| `lookup_u8/u32/u64(table, len, idx)` | secret-indexed read by full scan. Out of range gives 0 |
| `zeroize(p: *^u8, n)` | kept wipe. `zeroize_plain(p: *u8, n)` for public-typed memory |
| `copy_bytes(dst, src, n)`, `move_bytes(dst, src, n)` | secret copy without declassifying (`move_bytes` allows overlap) |
| `begin() bool`, `end()` | turn the hardware mode on for the calling thread across unmarked code |

Others:

| Module | Use |
|---|---|
| `std.memory.zero[T](p, count)` | `$zeroize` when `T` holds a secret, a raw fill otherwise |
| `std.memory.secret` | page-locked, guard-paged secret storage: `allocate(size, out: **^u8)`, `deallocate`, `allocate_typed[T]`, `deallocate_typed[T]` (wipe before release), `Borrow` handles with `borrow_acquire`, `borrow_wipe`, `borrow_fill`, `borrow_drain`, `borrow_copy`, `borrow_release`. `accept_unlocked()` opts in on hosts that cannot lock pages |
| `std.crypto.rand.fill_secret(data: *^u8, len)` | fill secret storage from the OS entropy source |
| `std.io.file.secret.read_at`, `write_at` | positioned file I/O straight into and out of `*^u8` |
| `std.system.timing.mode()` | `AVAILABLE` or `UNAVAILABLE`: whether the process can switch a hardware timing mode |
| `std.system.dit` | `available() bool` and `engage() bool` on every target. `enable`, `disable` and `read` on aarch64 other than windows only |

`std.format` and `std.print` refuse a `^` argument at comptime (`comptime.user_error`). The `std.derive` helpers (`eq`, `hash`, `clone`, `fmt`, `check`) refuse a record with a `^` field the same way. Write a secrecy-aware walk with `$is_secret` instead.

Worked example with the ct API:

```mach
use std.runtime;
use std.crypto.ct;
use std.types.bool.bool;
use std.types.size.usize;

val SBOX: [4]^u8 = [4]^u8{7, 1, 9, 4};

fun tags_match(a: *^u8, b: *^u8, n: usize) bool {
    ret ct.eq_bytes(a, b, n):>u8 == 1;
}

#[constant_time("soft")]
fun pick(k: ^u32, a: ^u32, b: ^u32) ^u32 {
    val flag: ^u8 = ct.lt[u32](k, 10);
    ret ct.select_u32(flag, a, b);
}

#[constant_time("soft")]
fun sub(table: *^u8, i: ^usize) ^u8 {
    ret ct.lookup_u8(table, 4, i);
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var x: [4]^u8 = [4]^u8{1, 2, 3, 4};
    var y: [4]^u8 = [4]^u8{1, 2, 3, 4};
    if (!tags_match(?x[0], ?y[0], 4)) { ret 1; }
    if (pick(argc::u32, 5, 6):>u32 != 5) { ret 2; }
    var t: [4]^u8 = SBOX;
    if (sub(?t[0], 2):>u8 != 9) { ret 3; }
    ct.zeroize(?x[0], 4);
    $zeroize(?y, 1);
    ret 0;
}
```

## Diagnostic keys

| Key | Reported by | Meaning |
|---|---|---|
| `secret.branch` | check | secret condition or `&&`/`\|\|` left operand |
| `secret.index` | check | secret index |
| `secret.address` | check (build for an `#[intrinsic]` declaration) | access through a `^*T` |
| `op.signature` | build | an `#[intrinsic]` declaration that takes a `^` value, or reads memory holding one, and returns a public type or writes public memory: return `^T` or a record of `^` fields, take `*^T` |
| `secret.variable_latency` | check (build for a float `#[intrinsic]` declaration) | `/`, `%`, float op, secret `$zeroize` count |
| `secret.tag_case` | check | `sel` on a `^Tag` |
| `secret.variadic` | check | secret into a C variadic |
| `secret.comptime` | check | secret in a compile-time position |
| `secret.cast_qualifier` | check | cast drops `^` or changes a pointee's secrecy |
| `secret.strip_target` | check | `:>T` with the wrong `T` |
| `secret.ptr_erase` | check | `*^T` to `ptr` |
| `secret.variant_mismatch` | check | `uni` variants (or a generic instance) disagree on secrecy |
| `secret.variant_unprovable` | check | pointer cast between layouts the checker cannot compare |
| `secret.call_untrusted` | check | secret passed to an untrusted callee from a constant-time function |
| `secret.unverifiable` | build | machine-code walk refused the function |
| `secret.target_unguaranteed` | build | `hard` on a target missing the timing guarantee |
| `secret.target_unenforceable` | build, warning | constant-time function on wasm |
| `secret.target_unverifiable` | build | constant-time function on SPIR-V |

Build every target you ship with `mach build -t <target>` to see the build-only keys. `mach check` does not report them.

## Not guaranteed

Confidentiality, memory hygiene, cache and power side channels, out-of-bounds accesses, anything after `:>T`, the code of unmarked functions, `asm` outside a constant-time function, and processor behaviour beyond the vendor timing lists. On x86-64 the list is Intel's. AMD publishes none.
