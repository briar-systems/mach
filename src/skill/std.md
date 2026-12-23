# Mach standard library

std is the `std` dependency of a `mach init` project: free functions over records, no methods, no hidden allocation, every failure returned as a value. The core skill covers `res`, `opt`, `err`, `sel`, `fin` and imports.

Do not guess names from another language (`dnit`, `length`, `str_index_of`). Find a declaration with the language server's workspace symbols and hover it for the signature, ownership and every failure case. `dep/std/doc/std/<module path>.md` holds the same per module (`collections/map.md` for `std.collections.map`). For which module does what, see the `modules` reference.

## Where habits from other languages fail

- **No methods, no type argument inference.** A collection is a record. Its operations are module functions that take it by pointer and take explicit type arguments on every call: `vector.push[i64](?v, 7)`.
- **No global allocator.** Every allocating call takes `*A.Allocator` (`use A: std.allocator;`), so you pass `?a`.
- **Every outcome is a tag.** Allocation, I/O, parsing and lookup return `res`, `err` or `opt`. Read `.some` or `.ok` only under a `sel` guard, never on a call result.
- **`get` gives a pointer into the container** (`opt[*T]`), dead after any growth.
- **`str` is a nul-terminated `*u8`** with no length and no owner, and `nil` reads as empty. `View` (`std.types.view`) is a borrowed span with a length: not terminated, not a `str`. Copy it with `str_copy_slice` before passing it to a `str` API.
- **Printing fills type-directed `{}` holes**, not `%d`. A record, tag, `View` or `^` secret has no rendering. `bool` and `char` are integers, so a bool prints `1` or `0` and a char its number unless the hole is `{:c}`.
- **Map keys go by pointer** to `get`, `contains` and `remove`, by value to `insert`. `length` and `is_empty` take every collection by pointer.
- **`dnit` frees the container, not its elements.** Free owned strings in a `Vector[str]` first. `insert` on an existing map key overwrites the value without freeing the old one and keeps the old key, so a new owned key is still yours.
- **Thread entries are `fun(*u8)`.** Pass `(?ctx)::*u8` and cast back inside.
- **Handles close by pointer:** `stream.close(?f)`.

```mach
use A: std.allocator;
use std.allocator.page;
use std.collections.map;
use std.collections.map.Map;
use std.collections.vector;
use std.collections.vector.Vector;
use std.format;
use std.io.writer;
use std.print;
use std.runtime;
use std.text.string.str_free;
use std.types.bool.bool;
use std.types.bool.true;
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.StrError;
use std.types.string.str;
use std.types.string.str_index_of;
use std.types.string.str_join;
use std.types.view.View;
use std.types.view.view;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }

    var v: Vector[i64] = vector.init[i64](?a);
    # wrong: var v: Vector[i64] = vector.init[i64](a);   -> type.mismatch
    fin { vector.dnit[i64](?v); }
    val pushed: res[usize, A.Error] = vector.push[i64](?v, 7);
    # wrong: val pushed: res[usize, A.Error] = v.push(7);   -> field.unknown
    # wrong: val pushed: res[usize, A.Error] = vector.push(?v, 7);   -> generic.missing_type_args
    if (sel pushed.err) { ret 2; }
    val first: opt[*i64] = vector.get[i64](?v, 0);
    # wrong: val first: *i64 = vector.get[i64](?v, 0);   -> type.mismatch
    # wrong: val first: *i64 = vector.get[i64](?v, 0).some;   -> tag.payload_unguarded
    if (sel first.none) { ret 3; }

    var m: Map[u32, i64] = map.init[u32, i64](?a);
    # wrong: var m: Map[u32, i64] = map.init(?a);   -> generic.missing_type_args
    fin { map.dnit[u32, i64](?m); }
    val put: res[bool, A.Error] = map.insert[u32, i64](?m, 7u32, 49);
    if (sel put.err) { ret 4; }
    var key: u32 = 7;
    val got: opt[*i64] = map.get[u32, i64](?m, ?key);
    # wrong: val got: opt[*i64] = map.get[u32, i64](?m, key);   -> type.mismatch
    if (sel got.none) { ret 5; }
    val n: usize = map.length[u32, i64](?m);
    # wrong: val n: usize = map.length[u32, i64](m);   -> type.mismatch

    val joined: res[str, StrError] = str_join(?a, "key", "=", "value");
    if (sel joined.err) { ret 6; }
    fin { str_free(?a, joined.ok); }
    val at: opt[usize] = str_index_of(joined.ok, "=");
    if (sel at.none) { ret 7; }
    val name: View = view(joined.ok, at.some);
    print.println(joined.ok);
    # wrong: print.println(name);   -> type.mismatch
    print.printlnf("n {} first {} got {} key {} bytes {:08x}", n, @first.some, @got.some, name.len, 3054u32);
    # wrong: print.printlnf("{}", name);   -> comptime.user_error
    # prints: n 1 first 7 got 49 key 3 bytes 00000bee

    val line: res[str, format.FormatError] = format.sprint(?a, "[{:<6}|{:>6}] {:c}{:c} {:b}", "ab", -12, 'h'::u32, 105u8, 5u8);
    if (sel line.err) { ret 8; }
    fin { str_free(?a, line.ok); }
    print.println(line.ok);
    # prints: [ab    |   -12] hi 101

    var mem: writer.Memory;
    var w:   writer.Writer = writer.memory_growing(?mem, ?a);
    fin { writer.memory_dnit(?mem); }
    val wrote: res[usize, format.FormatError] = format.format(?w, "{} {}", 1.5, true);
    if (sel wrote.err) { ret 9; }
    print.println(writer.memory_text(?mem));
    # prints: 1.5 1
    ret 0;
}
```

## Allocators

An `A.Allocator` must outlive everything allocated from it.

| Backing | Make | Release | Use for |
|---|---|---|---|
| `std.allocator.page` | `page.make(?a)` | nothing | simple programs, every request maps whole pages |
| `std.allocator.heap` | `heap.native_source(?src)`, `heap.init(?h, ?src, 0)`, `heap.allocator(?a, ?h)` | `heap.dnit(?h)` | general purpose, reclaims |
| `std.allocator.arena` | `arena.init(?ar, ?backing, 0)`, `arena.allocator(?a, ?ar)` | `arena.dnit(?ar)` frees all, `arena.reset(?ar)` rewinds | per-phase scratch with no individual frees |
| `std.allocator.fixed` | `fixed.make(?a, ?state, ?buf[0], cap)` | `fixed.reset(?state)` | a caller buffer, no OS memory, refuses with `exhausted` |
| `std.allocator.bump` | `bump.make(?a, ?state)` | none | never reuses |
| `std.allocator.testing` | `T.init(?t)`, `T.allocator_of(?t)` | `T.dnit(?t)` | tests |

`heap.allocator_owned` skips the lock for a heap only one thread touches. A long-lived program layers one heap over `heap.native_source` and an arena over the heap per unit of work, with a `fin` on each.

Raw arrays: `A.allocate[T](?a, n)` gives `res[*T, A.Error]` (nil for `n == 0`), `A.zallocate[T]` zeroes, then `A.reallocate[T](?a, p, old, new)` and `A.deallocate[T](?a, p, n)` with the same count. Index as `p[i]`.

## Who frees what

| Produced by | You own | Release with |
|---|---|---|
| `vector.init`, `map.init`, `set.init`, `deque.init`, `heap.init` (collections) | the buffers, not the elements | `vector.dnit[T](?v)` and so on |
| `str_copy_slice`, `str_join`, `str_trim*`, `str_replace`, `str_repeat`, `str_to_*`, `str_dup`, `format.sprint`, `fs.read_string`, `path.join` / `parent` / `stem` / `clean` / `resolve` / `clone`, `exec.resolve` | a plain `str` of `str_len + 1` bytes | `str_free(?a, s)` (`std.text.string`) |
| `owned_dup`, `env.value`, `env.current_dir`, `reader.read_str` | `OwnedString{data, len, extent, a}` | `owned_dnit(?o)`, which knows its allocator |
| `fs.read_bytes`, `reader.read_all`, `exec.output` (`.bytes`) | `Vector[u8]` | `vector.dnit[u8](?v)` |
| `fs.read_dir` | `Vector[fs.Listed]` | `fs.listed_dnit(?v)` |
| `env.environ` | `Vector[env.Listed]` | `env.environ_dnit(?v)` |
| `writer.memory_growing` | the grown buffer | `writer.memory_dnit(?mem)` |
| `fs.open`, `create`, `open_append` | `stream.File` | `stream.close(?f)` |
| `thread.spawn*` | the thread | `thread.join(?t)` or `thread.detach(?t)` |

Put the release in a `fin` right after the success check, so every later `ret` runs it. A `dnit` result may be dropped. A nil or zeroed value is safe to tear down. A function that fails halfway through building a container frees it before returning the error.

## Outcomes

| Module | Tag | Cases |
|---|---|---|
| `std.allocator` | `A.Error` | `exhausted`, `overflow` (byte count exceeds `usize`), `invalid` (nil allocator, bad alignment), `release: io_error.Error` |
| `std.types.string` | `StrError` | `alloc: A.Error`, `bounds` |
| `std.format`, `std.print` | `format.FormatError` | `syntax`, `few_holes` (more arguments than holes), `many_holes` (more holes than arguments), `write: WriteError`, `alloc` (sprint). The `usize` cases are format string offsets |
| `std.io.writer` | `WriteError` | `stalled`, `would_block`, `native`, each with the bytes already written |
| `std.io.reader` | `ReadError` | `eof`, `would_block`, `native`, `alloc`. `eof{0}` is a clean end |
| `std.io.error` | `io_error.Error` record | `kind`, `code` (native errno, 0 if std raised it), `operation`. Also `io_error.kind_name(e.kind)`, `io_error.retryable(e)` |

Most modules with an error tag render it with `<module>.message(e)`. A miss that is not an error nests: `env.value` gives `res[opt[OwnedString], EnvError]`, so test `sel r.err`, then `sel r.ok.some`. Aliases such as `thread.Operation` and `time.Elapsed` hide a `res` or `err`: hover shows it. A print result may be dropped when output failure does not matter.

## Strings and text

`std.types.string` unless noted.

| Task | Call |
|---|---|
| length, empty | `str_len(s)`, `str_is_empty(s)` |
| compare | `str_equals(a, b)`, `str_compare(a, b)` (`i64` sign), `str_region_equals(s, start, len, other)` |
| search | `str_index_of(s, sub)`, `str_index_char(s, c)`, `str_last_index_of` give `opt[usize]`. `str_find(s, sub)` gives `opt[str]` into `s`. `str_contains`, `str_starts_with`, `str_ends_with` |
| allocate | `str_copy_slice(?a, s, start, len)`, `str_join(?a, s1, s2, ...)`, `str_trim(?a, s)`, `str_replace(?a, s, old, new)`, `str_repeat`, `str_to_upper`, all `res[str, StrError]` |
| copy whole | `str_dup(?a, s)` from `std.text.string` gives `res[str, A.Error]` |
| owned with a length | `owned_dup(?a, s)` gives `res[OwnedString, A.Error]` |
| borrow | `str_view(s)`, `view(p, len)`, `view_eq_str(v, s)` from `std.types.view` |
| characters | `std.types.char`: `char_is_space`, `char_is_digit`, `char_digit_val`, `char_to_lower` |
| integers | `parse.parse_i64(s, base)` reads a prefix, `parse_i64_exact` requires the whole string. `u64` and up to 512 bits. Base 0 detects `0x`, `0b`, `0o`. In `std.text.parse` |
| floats | `parse.parse_f64(s)`, `parse_f64_exact`, `parse_f64_hex` |
| UTF-8 | `std.text.utf8`: `decode(buf, len, ?cp)` gives bytes consumed, `encode(cp, buf, len)`, `validate`, `count` |

A literal is a `str`, and a `[N]u8` buffer holding a nul becomes one as `?buf[0]`. A line of stdin is `input.read_line(?buf[0], cap)`. For byte streams (`Reader`, `Writer`, writing into a buffer) see the `modules` reference.

## Formatting and printing

`print.printf`, `printlnf` write to stdout, `eprintf`, `eprintlnf` to stderr, `println(s)` and `eprintln(s)` take one `str`. `format.format(?w, fmt, ...)` writes to a `Writer`, `format.sprint(?a, fmt, ...)` allocates, `format.write_value(?w, x)` renders one value.

| Hole | Renders |
|---|---|
| `{}` | integer (8 to 512 bits) in decimal, `str` as text, `ptr` as `0x` hex, float as shortest round-trip decimal |
| `{:x}` `{:X}` `{:b}` | hex, upper hex, binary. A signed value up to 64 bits shows its 64-bit two's complement |
| `{:c}` | the low byte as a character |
| `{:8}` `{:<8}` `{:08x}` | minimum width, right-aligned unless `<` (`>` is explicit right), leading `0` zero-pads |
| `{{` `}}` | literal braces |

A bare literal argument is `i64` or `f64`, so suffix any other width (`255u8`). Hole count and syntax are checked at run time and returned as the error, `print` and `format` having written what they could. Fixed significant digits: `format.write_f64_g(?w, x, digits)`. Fixed decimals: `write_f64_f`.

## Testing

`std.allocator.testing` catches what the page allocator forgives: a read past the end of an allocation faults, frees are checked and allocation failure can be forced. Its ordinals count every request since `T.init`, so offset by `T.attempt_count`. `T.walk` runs an attempt once per failure point. Also `live_count`, `double_free_count`, `size_mismatch_count`. One `Testing` is not thread safe.

```mach
use A: std.allocator;
use T: std.allocator.testing;
use std.collections.vector;
use std.collections.vector.Vector;
use std.types.error.err;
use std.types.result.res;
use std.types.size.usize;

fun squares(a: *A.Allocator, n: i64) res[Vector[i64], A.Error] {
    var v: Vector[i64] = vector.init[i64](a);
    var i: i64         = 0;
    for (i < n) {
        val pushed: res[usize, A.Error] = vector.push[i64](?v, i * i);
        if (sel pushed.err) {
            vector.dnit[i64](?v);
            ret res[Vector[i64], A.Error].err{pushed.err};
        }
        i = i + 1;
    }
    ret res[Vector[i64], A.Error].ok{v};
}

test squares__frees_on_refusal {
    var t:     T.Testing;
    val began: err[A.Error] = T.init(?t);
    if (sel began.err) { ret 1; }
    fin { T.dnit(?t); }
    val made: res[Vector[i64], A.Error] = squares(T.allocator_of(?t), 100);
    if (sel made.err) { ret 2; }
    var v: Vector[i64] = made.ok;
    vector.dnit[i64](?v);
    if (!T.clean(?t)) { ret 3; }
    T.fail_at_ordinal(?t, T.attempt_count(?t) + 2);
    val refused: res[Vector[i64], A.Error] = squares(T.allocator_of(?t), 100);
    if (!sel refused.err) { ret 4; }
    if (T.leaked(?t)) { ret 5; }
    ret 0;
}
```

Related: the `comptime` topic (packs, `std.derive`), the `secrecy` topic (`^` values, `std.crypto.ct`, `std.memory.secret`), the `ffi` topic (linking C, which affects threads), the `cli` topic (building and running).
