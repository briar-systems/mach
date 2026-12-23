# Mach standard library

std is the `std` dependency every `mach init` project declares. It is plain Mach: free functions over records, no methods, no hidden allocation, every failure returned as a value. This topic is how to use it well. The core skill covers `res`, `opt`, `err`, `sel`, `fin` and imports themselves.

## Finding a signature

Ask the language server, not the source. Workspace symbols find a declaration by name (`str_index_of`, `Vector`, `read_string`). Hover on a call or a `use` path shows the full signature and its docstring, which states ownership and every failure case. Go to definition only to read that docstring. Every module also has a generated reference at `dep/std/doc/std/<module path>.md` in your project (`dep/std/doc/std/collections/map.md` for `std.collections.map`), with the types, the functions and a table of every error case. Do not guess a name from another language: std spells things its own way (`dnit`, `length`, `str_index_of`, `format_duration`).

## Where habits from other languages fail

**No methods, no inference of type arguments.** A collection is a record and its operations are module functions that take it by pointer. Generic functions take explicit type arguments every call.

```mach fragment
vector.push[i64](?v, 7);
# wrong: v.push(7);              -> field.unknown
# wrong: vector.push(?v, 7);     -> generic.missing_type_args
# wrong: map.init(?a);           -> generic.missing_type_args
```

**No global allocator.** Every call that allocates takes `*A.Allocator` (`use A: std.allocator;`), so you pass `?a`. Whoever allocates says who frees, and with what (see Ownership).

```mach fragment
var v: Vector[i64] = vector.init[i64](?a);
# wrong: vector.init[i64](a)     -> type.mismatch
```

**Every std outcome is a tag you test.** Allocation, I/O, parsing and lookup return `res`, `err` or `opt`. A lookup that can miss gives `opt[*T]` pointing into the container. Read `.some` or `.ok` only under a `sel` guard, never on a call result directly.

```mach fragment
val third: opt[*i64] = vector.get[i64](?v, 2);
if (sel third.none) { ret 3; }
val x: i64 = @third.some;
# wrong: val x: *i64 = vector.get[i64](?v, 2);        -> type.mismatch
# wrong: val e: *i64 = vector.get[i64](?v, 2).some;   -> tag.payload_unguarded
```

**`str` is a nul-terminated `*u8`**, not a slice. It carries no length and no owner. `nil` reads as the empty string everywhere. A length-carrying borrowed span is `View` (`std.types.view`), which is not terminated and is not a `str`.

```mach fragment
print.println(s);
# wrong: print.println(key_view);   -> type.mismatch
```

**Printing is type-directed holes, not `%d`.** `{}` renders an integer, float, `str` or `ptr`. A record, tag, `View` or `^` secret has no rendering and the build refuses it. `bool` and `char` are integers, so a bool prints `1` or `0` and a char prints its number unless the hole is `{:c}`.

```mach fragment
print.printlnf("n {} hex {:x}", n, mask);
# wrong: print.printlnf("{}", key_view);   -> comptime.user_error
```

**Maps take keys by pointer.** `get`, `contains` and `remove` take `*K`, `insert` takes the key by value. `length` and `is_empty` take every collection by pointer.

```mach fragment
var key: u32 = 7;
val got: opt[*i64] = map.get[u32, i64](?m, ?key);
val n: usize = map.length[u32, i64](?m);
# wrong: map.get[u32, i64](?m, key);      -> type.mismatch
# wrong: map.length[u32, i64](m);         -> type.mismatch
```

**`dnit` frees the container, not its elements.** A `Vector[str]` of owned strings needs each string freed before `vector.dnit`. A map's `insert` on an existing key overwrites the value without freeing the old one.

**Thread entries are `fun(*u8)`.** Pass the context as `(?ctx)::*u8` and cast back inside.

```mach fragment
thread.spawn_with(work, (?shared)::*u8, ?t);
# wrong: thread.spawn_with(work, ?shared, ?t);   -> type.mismatch
```

**Handles close by pointer.** `stream.close(?f)`, since close invalidates the handle. An open file is a `std.io.stream.File`, and `std.filesystem` holds what works by path.

```mach fragment
fin { stream.close(?f); }
# wrong: fin { stream.close(f); }   -> type.mismatch
```

## Module map

| Need | Module | Main names |
|---|---|---|
| entry point | `std.runtime` | import it in the file with `#[symbol("main")] fun main(argc: i64, argv: **u8) i64` |
| scalar aliases | `std.types.bool`, `size`, `char` | `bool` (`u1`), `true`, `false`, `usize`, `isize`, `char` (`u8`), `char_is_digit`, `char_to_lower` |
| outcomes | `std.types.result`, `option`, `error` | `res`, `opt`, `err` |
| strings (borrowed queries, allocating builders) | `std.types.string` | `str`, `str_len`, `str_equals`, `str_compare`, `str_starts_with`, `str_ends_with`, `str_index_of`, `str_find`, `str_contains`, `str_copy_slice`, `str_join`, `str_trim`, `str_replace`, `str_to_lower`, `OwnedString`, `owned_dup`, `owned_dnit` |
| owned str copies and freeing | `std.text.string` | `str_dup`, `str_dup_range`, `str_free` |
| borrowed span | `std.types.view` | `View{data, len}`, `view`, `view_eq_str` |
| number parsing | `std.text.parse` | `parse_i64`, `parse_u64`, `parse_i64_exact`, `parse_f64`, `ParseError` |
| UTF-8 | `std.text.utf8` | `decode`, `encode`, `validate`, `count` |
| allocators | `std.allocator` and children | `Allocator`, `Error`, `allocate[T]`, `zallocate[T]`, `reallocate[T]`, `deallocate[T]`; backings `page`, `heap`, `arena`, `fixed`, `bump`, `testing` |
| raw memory | `std.memory` | `copy[T]`, `move[T]`, `fill[T]`, `zero[T]`, `equal[T]`, `raw_copy` |
| collections | `std.collections.*` | `vector.Vector`, `slice.Slice`, `map.Map`, `set.Set`, `deque.Deque`, `heap.Heap`, `bitset.Bitset`, `sort` |
| printing | `std.print` | `print`, `println`, `eprint`, `eprintln`, `printf`, `printlnf`, `eprintf`, `eprintlnf` |
| formatting to a writer or string | `std.format` | `format`, `sprint`, `write_value`, `write_u64`, `write_f64_g`, `FormatError` |
| readers and writers | `std.io.reader`, `std.io.writer` | `Reader`, `Writer`, `read_all`, `read_exact`, `write_all`, `buffered`, `memory`, `memory_growing` |
| I/O errors | `std.io.error` | `Error{kind, code, operation}`, `kind_name`, `retryable` |
| line input | `std.input` | `read_line`, `read_line_from` |
| files and directories | `std.filesystem` | `open`, `create`, `read_string`, `read_bytes`, `write_bytes`, `read_dir`, `create_dir_all`, `remove_all`, `exists`, `metadata`, `temp_create` |
| open files | `std.io.stream` | `File`, `read`, `write`, `seek`, `sync`, `close`, `reader`, `writer`, `STDIN`, `STDOUT`, `STDERR` |
| paths | `std.types.path` | `Path` (a `str`), `join`, `parent`, `filename`, `extension`, `stem`, `clean`, `is_abs` |
| command line | `std.args`, `std.args.help` | `of`, `get`, `Flag`, `Command`, `parse`, `given`, `value`, `operand`, `describe`, `help.render` |
| environment | `std.process.env` | `value`, `get`, `current_dir`, `environ` |
| child processes | `std.process.exec` | `run`, `run_shell`, `output`, `spawn`, `wait`, `code`, `exited`, `message` |
| exit, sleep, OS calls | `std.process.exec`, `std.system.os` | `exec.exit(code)`, `os.sleep(nsec)`, `os.Environment` |
| abort | `std.system.panic` | `panic("msg")` writes to stderr, exits 255 |
| time | `std.chrono.time`, `duration`, `date`, `format` | `now`, `instant`, `elapsed`, `Duration` (`i64` ns), `SECOND`, `MILLISECOND`, `format_duration`, `date_from_time` |
| threads and sync | `std.sync.*` | `thread`, `mutex`, `atomic`, `once`, `condition`, `semaphore`, `channel`, `worker_pool`, `cancel` |
| logging | `std.log` | `info`, `warn`, `error`, `debug`, `set_level`, `set_writer`, `logger` |
| integer math, bits, floats | `std.math`, `math.bits`, `math.float` | `min`, `max`, `clamp`, `abs`, `sat_add`, `next_pow2`, `bits.popcount`, `float.sqrt_f64` |
| randomness | `std.rand`, `std.crypto.rand` | `Rng`, `seed`, `next`, `range`, `shuffle`; `crypto.rand.fill` for secrets |
| hashing, encoding | `std.crypto.hash.*`, `std.encoding.*` | `fnv1a`, `siphash`, `hex.encode`, `binary.put_uint`, `leb128` |
| terminal | `std.terminal` | raw mode, `poll_key`, `size`, `read_input`, `write_output` |
| networking | `std.net.*` | `tcp`, `udp`, `socket`, `ip`, `resolve`, `async` |
| derived eq, hash, order | `std.derive`, `std.collections.natural` | see `mach skill comptime` |

Modules are imported by path. Two conventions keep call sites readable: alias a module whose leaf name collides with a local (`use A: std.allocator;`, `use fs: std.filesystem;`, `use io_error: std.io.error;`, `use std_args: std.args;`), and import a type or a hot function by its own name (`use std.collections.vector.Vector;`, `use std.types.string.str_len;`).

## Allocators and ownership

`A.Allocator` is a record of a context and the backing's function pointers. A backing fills one in, and every allocating call borrows it. The allocator must outlive everything allocated from it.

| Backing | Make | Release | Use for |
|---|---|---|---|
| `std.allocator.page` | `page.make(?a)` | nothing | simple programs: every request maps whole pages |
| `std.allocator.heap` | `heap.native_source(?src)`, `heap.init(?h, ?src, 0)`, `heap.allocator(?a, ?h)` | `heap.dnit(?h)` | general purpose size classes, reclaims |
| `std.allocator.arena` | `arena.init(?ar, ?backing, 0)`, `arena.allocator(?a, ?ar)` | `arena.dnit(?ar)` frees everything at once, `arena.reset(?ar)` rewinds | per-request or per-phase scratch: no individual frees needed |
| `std.allocator.fixed` | `fixed.make(?a, ?state, ?buf[0], cap)` | `fixed.reset(?state)` | no OS memory, bounded; refuses with `exhausted` |
| `std.allocator.bump` | `bump.make(...)` | none | brk-based, never reuses |
| `std.allocator.testing` | `T.init(?t)`, `T.allocator_of(?t)` | `T.dnit(?t)` | tests: guard pages, leak and double free counts, failure injection |

A.Error cases: `exhausted`, `overflow` (byte count does not fit `usize`), `invalid` (nil allocator, bad alignment), `release: io_error.Error` (the system refused a free).

Raw arrays: `A.allocate[T](?a, n)` gives `res[*T, A.Error]` (nil for `n == 0`), `A.zallocate[T]` zeroes, `A.reallocate[T](?a, p, old, new)`, `A.deallocate[T](?a, p, n)` must name the same count. Index the result as `p[i]`.

Who frees what:

| Produced by | Owned value | Release with |
|---|---|---|
| `vector.init`, `map.init`, `set.init`, `deque.init`, `heap.init` | the container's buffers | `vector.dnit[T](?v)` and so on. Elements are not visited |
| `str_copy_slice`, `str_join`, `str_trim*`, `str_replace`, `str_to_*`, `str_dup`, `format.sprint`, `fs.read_string`, `path.join`, `path.parent`, `path.clean` | a plain `str` sized `str_len + 1` | `str_free(?a, s)` from `std.text.string` |
| `owned_dup`, `env.value`, `env.current_dir`, `reader.read_str` | `OwnedString{data, len, extent, a}` | `owned_dnit(?o)`, which remembers its allocator |
| `fs.read_bytes`, `reader.read_all`, `exec.output` (`.bytes`) | `Vector[u8]` | `vector.dnit[u8](?v)` |
| `fs.read_dir` | `Vector[fs.Listed]` | `fs.listed_dnit(?v)`, frees names and vector |
| `env.environ` | `Vector[env.Listed]` | `env.environ_dnit(?v)` |
| `writer.memory_growing` | the grown buffer | `writer.memory_dnit(?m)` |
| `fs.open`, `fs.create`, `fs.open_append` | `stream.File` | `stream.close(?f)` |
| `thread.spawn*` | the thread | `thread.join(?t)` or `thread.detach(?t)` |

Release in a `fin` placed right after the success check, so every later `ret` runs it. A `dnit` result may be dropped there (`fin { vector.dnit[i64](?v); }`) or bound and ignored. A function that builds a container and fails halfway frees it itself before returning the error.

```mach
use A: std.allocator;
use std.allocator.page;
use std.collections.vector;
use std.collections.vector.Vector;
use std.collections.map;
use std.collections.map.Map;
use std.print;
use std.runtime;
use std.types.bool.bool;
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;
use std.types.size.usize;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }

    var v: Vector[i64] = vector.init[i64](?a);
    fin { vector.dnit[i64](?v); }
    var i: i64 = 0;
    for (i < 4) {
        val pushed: res[usize, A.Error] = vector.push[i64](?v, i * i);
        if (sel pushed.err) { ret 2; }
        i = i + 1;
    }
    val third: opt[*i64] = vector.get[i64](?v, 2);
    if (sel third.none) { ret 3; }

    var m: Map[u32, i64] = map.init[u32, i64](?a);
    fin { map.dnit[u32, i64](?m); }
    val put: res[bool, A.Error] = map.insert[u32, i64](?m, 7u32, 49);
    if (sel put.err) { ret 4; }
    var key: u32 = 7;
    val got: opt[*i64] = map.get[u32, i64](?m, ?key);
    if (sel got.none) { ret 5; }

    print.printlnf("len {} third {} map {} n {}", vector.length[i64](?v), @third.some, @got.some, map.length[u32, i64](?m));
    # prints: len 4 third 4 map 49 n 1
    ret 0;
}
```

A long-lived program does what the compiler does: one heap over the OS, an arena over the heap for each unit of work, `fin` on each in reverse order.

```mach fragment
var src: heap.Source;
var h:   heap.Heap;
heap.native_source(?src);
val err_begun: err[A.Error] = heap.init(?h, ?src, 0);
if (sel err_begun.err) { ret 1; }
fin { heap.dnit(?h); }
var backing:  A.Allocator;
val err_made: err[A.Error] = heap.allocator(?backing, ?h);
if (sel err_made.err) { ret 1; }
var ar:         arena.Arena;
val err_opened: err[A.Error] = arena.init(?ar, ?backing, 0);
if (sel err_opened.err) { ret 1; }
fin { arena.dnit(?ar); }
var a:         A.Allocator;
val err_armed: err[A.Error] = arena.allocator(?a, ?ar);
if (sel err_armed.err) { ret 1; }
```

## Outcomes in std

Each module names its failure tag. Match the case you can act on with `sel`, report the rest.

| Module | Outcome | Cases and helpers |
|---|---|---|
| allocator | `A.Error` | `exhausted`, `overflow`, `invalid`, `release: io_error.Error` |
| types.string | `StrError` | `alloc: A.Error`, `bounds` |
| format, print | `format.FormatError` | `syntax: usize`, `few_holes: usize` (more arguments than holes), `many_holes: usize` (more holes than arguments), `write: WriteError`, `alloc` (sprint) |
| io.writer | `WriteError` | `stalled: usize`, `would_block: usize`, `native: WriteFailure`; payload is bytes already persisted |
| io.reader | `ReadError` | `eof: usize`, `would_block: usize`, `native: ReadFailure`, `alloc`; `eof{0}` is a clean end |
| io.error | `io_error.Error` record | `kind`, `code` (native errno, 0 if std raised it), `operation`; `io_error.kind_name(e.kind)` names it, `io_error.retryable(e)` |
| filesystem composites | `fs.FsError` | `io: io_error.Error`, `alloc`, `read`, `write`, `removal`, `exhausted`, `published` |
| process.env | `env.EnvError` | `native: io_error.Error`, `alloc`, `changed`, `unavailable` |
| process.exec | `exec.Error` | `exec.message(e)` renders it |
| text.parse | `parse.ParseError` | from `parse_*` |
| input | `input.InputError` | `read: ReadError` (`read{eof{0}}` is end of input), `too_long: usize` |
| sync.thread | `thread.Operation` = `err[ThreadError]` | `invalid`, `exhausted`, `unsupported`, `native: io_error.Error` |
| chrono.time | `time.Clock`, `InstantClock`, `Elapsed` | `res[Time, io_error.Error]`, `res[Instant, ...]`, `res[Duration, ...]` |

Results nest when a miss is not an error: `env.value` is `res[opt[OwnedString], EnvError]`, so test `sel r.err`, then `sel r.ok.some`. Existence queries (`fs.exists`, `fs.is_file`, `fs.is_dir`) answer `res[bool, io_error.Error]`, a missing path being `ok` false. Print and format results may be dropped when output failure does not matter. Several aliases name outcomes (`thread.Operation`, `time.Elapsed`, `log.Made`): hover shows what they expand to.

## Strings and text

| Task | Call |
|---|---|
| length, empty | `str_len(s)`, `str_is_empty(s)` (nil is empty) |
| compare | `str_equals(a, b)`, `str_compare(a, b)` (`i64` sign), `str_region_equals(s, start, len, other)` |
| search | `str_index_of(s, sub)` and `str_index_char(s, c)` give `opt[usize]`; `str_find(s, sub)` gives `opt[str]` pointing into `s`; `str_contains`, `str_starts_with`, `str_ends_with`, `str_last_index_of` |
| allocate | `str_dup(?a, s)` from `std.text.string`, `str_copy_slice(?a, s, start, len)`, `str_join(?a, s1, s2, ...)` (every argument a `str`), `str_trim`, `str_replace(?a, s, old, new)`, `str_repeat`, `str_to_upper` |
| owned with a known extent | `owned_dup(?a, s)` gives `res[OwnedString, A.Error]`, read `.data` and `.len`, release with `owned_dnit(?o)` |
| substring without copying | `view(s, len)` or `View{data: p, len: n}`, compare with `view_eq_str(v, s)` |
| characters | `std.types.char`: `char_is_space`, `char_is_alpha`, `char_digit_val`, `char_to_lower` |
| integers | `parse.parse_i64(s, 10)` reads a prefix, `parse.parse_i64_exact(s, 10)` requires the whole string; also `u64`, `i128`, up to `u512` |
| floats | `parse.parse_f64(s)`, `parse_f64_exact`, `parse_f64_hex` |
| UTF-8 | `utf8.decode(buf, len, ?cp)` returns bytes consumed, `utf8.encode(cp, buf, len)`, `utf8.validate`, `utf8.count` |
| build text | `format.sprint(?a, fmt, ...)` for one string, a memory writer for many pieces |

A `str` literal is a `str`. A `[N]u8` buffer becomes one as `?buf[0]` once it holds a nul. A `View` is never terminated, so convert with `str_copy_slice` before passing it to a `str` API.

## Formatting and printing

`print.printf(fmt, ...)` and `print.printlnf` write to stdout, `eprintf` and `eprintlnf` to stderr, `println(s)` and `eprintln(s)` print one `str`. `format.format(?w, fmt, ...)` writes to any `Writer`, `format.sprint(?a, fmt, ...)` allocates the result (free with `str_free`), `format.write_value(?w, x)` renders one value with no format string.

| Hole | Renders |
|---|---|
| `{}` | integer (8 to 512 bits) in decimal, `str` as text, `ptr` as `0x` hex, float as shortest round-trip decimal |
| `{:x}` `{:X}` `{:b}` | hex lower or upper, binary; a signed value shows its two's complement at 64 bits |
| `{:c}` | the integer's low byte as a character |
| `{:8}` `{:>8}` `{:<8}` `{:08}` `{:08x}` | width, right-aligned by default, `<` left-aligns, leading `0` zero-pads. Explicit `>` needs std 10.7 or later |
| `{{` `}}` | literal braces |

A bare integer literal in the argument pack is `i64` and a bare float literal `f64`, so suffix any other width (`255u8`). Hole and argument counts are checked at run time: the line is written as far as it goes and the result is `few_holes` or `many_holes`. A malformed hole is written as text and reported as `syntax`. For floats to a fixed number of significant digits use `format.write_f64_g(?w, x, digits)`.

```mach
use A: std.allocator;
use std.allocator.page;
use std.format;
use std.io.writer;
use std.print;
use std.runtime;
use std.text.string.str_free;
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.str;
use std.types.string.StrError;
use std.types.string.str_join;
use std.types.string.str_len;
use std.types.string.str_index_of;
use std.types.string.str_starts_with;
use std.types.view.View;
use std.types.view.view;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }

    val joined: res[str, StrError] = str_join(?a, "key", "=", "value");
    if (sel joined.err) { ret 2; }
    val s: str = joined.ok;
    fin { str_free(?a, s); }

    val at: opt[usize] = str_index_of(s, "=");
    if (sel at.none) { ret 3; }
    val key: View = view(s, at.some);

    val line: res[str, format.FormatError] = format.sprint(?a, "{} has {} bytes, key {} bytes, {:08x}", s, str_len(s), key.len, 3054u32);
    if (sel line.err) { ret 4; }
    fin { str_free(?a, line.ok); }
    print.println(line.ok);
    # prints: key=value has 9 bytes, key 3 bytes, 00000bee

    var mem: writer.Memory;
    var w:   writer.Writer = writer.memory_growing(?mem, ?a);
    fin { writer.memory_dnit(?mem); }
    val wrote: res[usize, format.FormatError] = format.format(?w, "[{:<6}|{:>6}]", "ab", -12);
    if (sel wrote.err) { ret 5; }
    print.println(writer.memory_text(?mem));
    # prints: [ab    |   -12]
    print.printlnf("{:c}{:c} {:b} {} {}", 'h'::u32, 105u8, 5u8, 1.5, str_starts_with(s, "key"));
    # prints: hi 101 1.5 1
    ret 0;
}
```

## Readers and writers

`Reader{ctx, fn_read}` and `Writer{ctx, fn_write}` are the byte-stream interfaces. Any source or sink adapts to one, and the generic helpers work over it.

| Get a writer | Call |
|---|---|
| over an open file | `stream.writer(f)` (the file must outlive it) |
| into a fixed buffer | `writer.memory(?mem, ?buf[0], cap)`; full means `stalled` |
| into growing memory | `writer.memory_growing(?mem, ?a)`, text via `writer.memory_text(?mem)`, release `writer.memory_dnit(?mem)` |
| buffered over another | `writer.buffered(?b, ?inner, ?buf[0], cap)`, then `writer.flush(?b)` before the end |
| your own sink | fill `Writer{ctx: (?state)::ptr, fn_write: my_write}` with `fun my_write(ctx: ptr, buf: *u8, len: usize) res[usize, WriteError]` |

| Use | Call |
|---|---|
| write everything | `writer.write_all(?w, buf, len)`, `writer.write_str(?w, s)`, both `err[WriteError]` |
| one write | `writer.write(?w, buf, len)` gives bytes accepted |
| read to the end | `reader.read_all(?a, ?r)` gives `res[Vector[u8], ReadError]`; `reader.read_str(?a, ?r)` an `OwnedString` |
| read exactly | `reader.read_exact(?r, buf, len)` |
| one line of stdin | `input.read_line(?buf[0], cap)` gives the length without the newline |

## Filesystem and paths

A `Path` is a UTF-8 `str`, so a literal passes as one. `fs.open`, `create` and `open_append` give a `std.io.stream.File`, whose `read`, `write`, `seek`, `sync` and `close` are in `std.io.stream`. These calls report `io_error.Error`. Composite calls (`read_string`, `read_bytes`, `write_bytes`, `read_dir`, `create_dir_all`, `remove_all`, `replace_bytes_atomic`) report `fs.FsError`, naming the step that refused. Each has a `_native` twin taking host units (UTF-16 on windows) for names that are not valid UTF-8. Modes are octal `i32` (`0o644`). `fs.replace_bytes_atomic(?a, p, data, len, 0o644, 0o755)` writes through a temporary and renames. `fs.temp_create(?a, prefix)` makes a `TempFile`, released by `fs.temp_close_and_remove(?tf)`.

```mach
use A: std.allocator;
use std.allocator.page;
use fs: std.filesystem;
use io_error: std.io.error;
use std.io.reader;
use std.io.stream;
use std.collections.vector;
use std.collections.vector.Vector;
use std.print;
use std.runtime;
use std.text.string.str_free;
use std.types.bool.bool;
use std.types.error.err;
use std.types.path;
use std.types.path.Path;
use std.types.option.opt;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.str;
use std.types.string.str_len;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }

    val dir_made: err[fs.FsError] = fs.create_dir_all(?a, "out/demo", 0o755);
    if (sel dir_made.err) { ret 2; }
    val joined: res[Path, A.Error] = path.join(?a, "out/demo", "note.txt");
    if (sel joined.err) { ret 3; }
    val p: Path = joined.ok;
    fin { str_free(?a, p); }

    val text: str = "one\ntwo\n";
    val wrote: err[fs.FsError] = fs.write_bytes(p, text, str_len(text), 0o644);
    if (sel wrote.err) { ret 4; }

    val read: res[str, fs.FsError] = fs.read_string(?a, p);
    if (sel read.err) { ret 5; }
    fin { str_free(?a, read.ok); }
    print.printf("{}", read.ok);

    val opened: res[stream.File, io_error.Error] = fs.open(p);
    if (sel opened.err) {
        print.eprintlnf("open failed: {}", io_error.kind_name(opened.err.kind));
        ret 6;
    }
    var f: stream.File = opened.ok;
    fin { stream.close(?f); }
    var r: reader.Reader = stream.reader(f);
    val all: res[Vector[u8], reader.ReadError] = reader.read_all(?a, ?r);
    if (sel all.err) { ret 7; }
    var bytes: Vector[u8] = all.ok;
    fin { vector.dnit[u8](?bytes); }

    val is_file: res[bool, io_error.Error] = fs.is_file(p);
    if (sel is_file.err) { ret 8; }
    print.printlnf("{} bytes, file {}, ext {}", vector.length[u8](?bytes), is_file.ok, path.extension(p));

    var listing: res[Vector[fs.Listed], fs.FsError] = fs.read_dir(?a, "out/demo");
    if (sel listing.err) { ret 9; }
    fin { fs.listed_dnit(?listing.ok); }
    var i: usize = 0;
    for (i < vector.length[fs.Listed](?listing.ok)) {
        val got: opt[*fs.Listed] = vector.get[fs.Listed](?listing.ok, i);
        if (sel got.some) {
            val e: *fs.Listed = got.some;
            if (sel e.name) { print.printlnf("entry {}", e.name); }
        }
        i = i + 1;
    }
    ret 0;
}
```

`path.filename(p)` and `path.extension(p)` borrow from `p`. `path.join`, `parent`, `stem`, `clean`, `resolve` and `clone` allocate a `Path` you free with `str_free`.

## Command line, environment, processes

`std.args.of(argc::usize, argv)` wraps main's arguments as `Args`, `args.get(a, i)` gives `opt[str]`, index 0 the program name. For real parsing declare the command line as data and `parse` it. The parser allocates nothing and keeps no copy, so the `Flag` and `Command` values are usually module `val`s. A flag is identified by its address. `--name value`, `--name=value`, `-n value`, clusters `-vv`, `--no-name` for `negatable`, `--` ending flags are all handled. Your program declares its own `--help` and decides exit codes. `std.args.help.render(?line, ?w, width)` prints a help page from the same records.

```mach
use A: std.allocator;
use std.allocator.page;
use std_args: std.args;
use std.collections.slice.Slice;
use std.io.writer;
use std.print;
use std.process.env;
use std.runtime;
use std.text.parse;
use std.types.bool.bool;
use std.types.bool.false;
use std.types.bool.true;
use std.types.error.err;
use std.types.option.opt;
use std.types.result.res;
use std.types.size.usize;
use std.types.string.OwnedString;
use std.types.string.owned_dnit;
use std.types.string.str;

val VERBOSE: std_args.Flag = std_args.Flag{long: "verbose", short: 'v', value: nil, repeat: true, negatable: false, help: "say more"};
val COUNT:   std_args.Flag = std_args.Flag{long: "count", short: 'n', value: "n", repeat: false, negatable: false, help: "how many"};
val COLOR:   std_args.Flag = std_args.Flag{long: "color", short: 0, value: nil, repeat: false, negatable: true, help: "color output"};

val FLAGS_N: usize = 3;
val FLAGS:   [FLAGS_N]*std_args.Flag = [FLAGS_N]*std_args.Flag{?VERBOSE, ?COUNT, ?COLOR};

val ROOT: std_args.Command = std_args.Command{
    name: "demo", aliases: Slice[str]{data: nil, size: 0}, help: "a demo", usage: "<file>...",
    flags: Slice[*std_args.Flag]{data: ?FLAGS[0], size: FLAGS_N},
    commands: Slice[*std_args.Command]{data: nil, size: 0},
    operand_min: 1, operand_max: std_args.OPERANDS_ANY, passthrough: false,
};

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var line: std_args.Parsed = std_args.parse(?ROOT, std_args.of(argc::usize, argv));
    if (sel line.refusal.some) {
        var mem: writer.Memory;
        var buf: [256]u8;
        var w:   writer.Writer = writer.memory(?mem, ?buf[0], 256);
        val described: err[writer.WriteError] = std_args.describe(?line, ?w);
        print.eprintln(writer.memory_text(?mem));
        # prints: unknown flag '--bogus' for 'demo'
        ret 2;
    }
    var n: i64 = 1;
    if (std_args.given(?line, ?COUNT)) {
        val parsed: res[i64, parse.ParseError] = parse.parse_i64_exact(std_args.value(?line, ?COUNT), 10);
        if (sel parsed.err) { print.eprintln("--count wants an integer"); ret 2; }
        n = parsed.ok;
    }
    val loud:  usize = std_args.occurrences(?line, ?VERBOSE);
    val color: bool  = std_args.on(?line, ?COLOR);
    print.printlnf("n {} verbose {} color {} operands {}", n, loud, color, std_args.operand_count(?line));
    # demo -vv -n 5 --no-color a b prints: n 5 verbose 2 color 0 operands 2
    var i: usize = 0;
    for (i < std_args.operand_count(?line)) {
        val op: opt[str] = std_args.operand(?line, i);
        if (sel op.some) { print.printlnf("operand {}", op.some); }
        i = i + 1;
    }

    var a:    A.Allocator;
    val made: err[A.Error] = page.make(?a);
    if (sel made.err) { ret 1; }
    val home: res[opt[OwnedString], env.EnvError] = env.value(?a, "HOME");
    if (sel home.err) { ret 3; }
    if (sel home.ok.some) {
        var h: OwnedString = home.ok.some;
        fin { owned_dnit(?h); }
        print.printlnf("HOME {} ({} bytes)", h.data, h.len);
    }
    ret 0;
}
```

Parsed queries: `given` (any occurrence), `on` (last occurrence, false when negated), `value` (last value, nil if none), `values` and `next_value` (every occurrence), `occurrences`, `operand_count`, `operand(p, n)`, `rest` (after a passthrough `--`), `walk` and `step` (every event in order). Subcommands are `Command`s listed in `commands`; `line.command` and `line.depth` say which matched.

Environment: `env.value(?a, name)` allocates, `env.get(name, ?buf[0], cap)` copies into a buffer and reports the full length (length `>= cap` means truncated), `env.current_dir(?a)`, `env.environ(?a)`.

Processes: `argv` is a nil-terminated `[N]*u8` passed as `?arr[0]`, the environment `os.Environment.inherit{}` or `os.Environment.given{envp}` (`use system_os: std.system.os;`).

| Call | Gives |
|---|---|
| `exec.run(path, argv, envp)` | `res[exec.ExitStatus, exec.Error]` after the child exits |
| `exec.run_shell(cmd, cwd, envp)` | the same, through the host shell |
| `exec.output(?a, path, argv, envp)` | `res[exec.Output, exec.Error]`: `.status` and `.bytes` (stdout, free with `vector.dnit[u8]`) |
| `exec.spawn(...)`, `spawn_in`, `spawn_redirected`, `spawn_with_options` | `res[exec.Child, exec.Error]`, then `exec.wait(child)` or `try_wait`, `terminate_child` |
| `exec.resolve(?a, name)` | the executable found on PATH |
| status | `exec.exited(s)`, `exec.code(s)`, `exec.signaled(s)`, `exec.signal(s)` |
| end the process | return from `main`, `exec.exit(code)`, or `panic("msg")` (exit 255) |

```mach fragment
var argvv: [3]*u8 = [3]*u8{"/bin/echo", "hello", nil};
val out: res[exec.Output, exec.Error] = exec.output(?a, "/bin/echo", ?argvv[0], system_os.Environment.inherit{});
if (sel out.err) { print.eprintln(exec.message(out.err)); ret 7; }
var o: exec.Output = out.ok;
fin { vector.dnit[u8](?o.bytes); }
print.printlnf("code {} bytes {}", exec.code(o.status), vector.length[u8](?o.bytes));
```

## Time

`time.now()` is wall-clock `Time{sec, nsec}`, for timestamps and dates. `time.instant()` is monotonic `Instant`, for measuring and deadlines. Both return a `res` because the clock read can fail. `Duration` is `i64` nanoseconds, built from `duration.NANOSECOND`, `MICROSECOND`, `MILLISECOND`, `SECOND`, `MINUTE`, `HOUR` and compared with plain operators.

| Task | Call |
|---|---|
| measure | `time.elapsed(start)` gives `time.Elapsed` (`res[Duration, io_error.Error]`) |
| deadline | `time.instant_add(i, d)`, `time.remaining(deadline)` |
| unix seconds | `time.time_unix_sec(t)`, `time_unix_msec`, `time.unix(sec, nsec)` |
| render a duration | `duration.format_duration(d, ?buf[0], cap)` gives a `str` in `buf`, such as `2ms` |
| convert | `duration.duration_msec(d)`, `duration_sec(d)` |
| calendar | `std.chrono.date`: `date_from_time(t)`, `datetime_from_time(t)`, `days_in_month`, `is_leap_year`; `std.chrono.format` renders and reads dates |
| sleep | `system_os.sleep(nsec)` |

## Threads and sync

```mach
use std.chrono.duration;
use std.chrono.time;
use std.print;
use std.runtime;
use std.sync.atomic;
use std.sync.mutex;
use std.sync.mutex.Mutex;
use std.sync.thread;
use system_os: std.system.os;
use std.types.string.str;

rec Shared {
    lock:  Mutex;
    total: i64;
    hits:  i64;
}

fun work(arg: *u8) {
    val s: *Shared = arg::*Shared;
    var i: i64 = 0;
    for (i < 1000) {
        mutex.lock(?s.lock);
        s.total = s.total + i;
        mutex.unlock(?s.lock);
        atomic.fetch_add(?s.hits, 1);
        i = i + 1;
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    val started: time.InstantClock = time.instant();
    if (sel started.err) { ret 1; }

    var shared: Shared = Shared{lock: mutex.make(), total: 0, hits: 0};
    var t1: thread.Thread;
    var t2: thread.Thread;
    val s1: thread.Operation = thread.spawn_with(work, (?shared)::*u8, ?t1);
    if (sel s1.err) { ret 2; }
    val s2: thread.Operation = thread.spawn_with(work, (?shared)::*u8, ?t2);
    if (sel s2.err) { ret 3; }
    thread.join(?t1);
    thread.join(?t2);
    print.printlnf("total {} hits {}", shared.total, atomic.load(?shared.hits));
    # prints: total 999000 hits 2000

    system_os.sleep(2 * duration.MILLISECOND);
    val took: time.Elapsed = time.elapsed(started.ok);
    if (sel took.err) { ret 4; }
    var buf: [16]u8;
    val shown: str = duration.format_duration(took.ok, ?buf[0], 16);
    print.printlnf("took {} (>= 2ms: {})", shown, took.ok >= 2 * duration.MILLISECOND);
    ret 0;
}
```

| Need | Module and calls |
|---|---|
| threads | `thread.spawn(f, ?t)` for `fun()`, `spawn_with(f, arg, ?t)` for `fun(*u8)`, `spawn_owned` adds a destroy callback, `spawn_with_config` with `thread.Config` (`config_default(?c)`, stack size, `priority`); then `join(?t)` or `detach(?t)` |
| lock | `mutex.make()`, `lock`, `unlock`, `try_lock`. A `Mutex` is an `i64` |
| atomics | `atomic.load`, `store`, `fetch_add`, `fetch_sub`, `exchange`, `cas(ptr, ?expected, desired)` on `*i64`; `_word` forms on `*usize`; `fence`, `spin_hint` |
| one-time init | `once.make()`, `once.run(?o, ctx, init)` with `fun(ptr) err[i64]` |
| wait for a condition | `condition.make()`, `wait(?c, ?m)`, `wait_until`, `signal`, `broadcast` |
| counting | `semaphore.make(?s, initial, limit)`, `wait`, `try_wait`, `release` |
| bounded queue | `channel.make[T](?ch, ?storage[0], cap)`, `send`, `receive` (a `Status[T]`: `sent`, `received: T`, `full`, `empty`, `closed`, ...), `close`, `dnit` |
| thread pool | `worker_pool.make(?pool, ?tasks[0], qcap, ?threads[0], ?workers[0], n)`, `submit`, `shutdown_drain` |
| cancellation and deadlines | `std.sync.cancel` scopes, accepted by `send_scoped`, `receive_scoped`, `exec.wait_within` |

Every sync primitive lives in caller storage and allocates nothing. A static linux executable gets threads from std itself. A program that links a C library, or a shared library, must link a host-thread backend package, or `spawn` returns `unsupported`.

## Smaller modules

| Module | Use |
|---|---|
| `std.memory` | `copy[T](dst, src, n)` (no overlap), `move[T]` (overlap allowed), `fill[T](p, v, n)`, `zero[T](p, n)`, `equal[T](a, b, n)`; `raw_*` on `ptr` and bytes |
| `std.collections.sort` | `sort[T](data, len)`, `sort_by[T](data, len, cmp)` with `fun(*T, *T) i64`, `sort_stable[T](data, len, scratch)`, `is_sorted`, `binary_search` gives a `SearchPosition`, `reverse`, `swap` |
| `std.collections.slice` | `Slice[T]{data, size}`, `slice.make[T](p, n)`, `get`, `set`; `vector.items[T](?v)` gives one over a vector |
| `std.collections.vector` | also `pop`, `set`, `insert`, `remove`, `swap_remove`, `truncate`, `clear`, `reserve`, `extend(?v, slice)`, `shrink` |
| `std.collections.map` | `Map` hashes and compares keys by their natural eq and hash (integers, floats, `str` by content, records field by field); `MapBy` takes your `fun(*K) u64` and `fun(*K, *K) bool`; `MapKeyed` uses SipHash for keys an untrusted peer picks. Iterate with `var it: map.Iter = map.iter[K, V](?m);` then `for (map.next[K, V](?m, ?it, ?e)) { ... e.key, e.value ... }` with `var e: map.Entry[K, V];` |
| `std.collections.set`, `deque`, `heap`, `bitset` | same init, op, dnit pattern; `heap.Heap[T, heap.Min]` or `heap.Max` |
| `std.rand` | `rand.make()` or `rand.seed(a, b, c, d)` gives `Rng`; `next(?r)`, `range(?r, lo, hi)`, `shuffle[T]`. Not for secrets: use `std.crypto.rand.fill(buf, len)` |
| `std.log` | `log.info(msg)`, `warn`, `error`, `debug` write logfmt lines (`timestamp=... level=INFO message="..."`) to stderr; `log.set_level`, `log.set_writer(?w)`; `log.logger(...)` for a separate sink |
| `std.math` | `min`, `max`, `clamp`, `abs` on `i64`, `umin`, `umax` on `u64`, `sat_add`, `is_pow2`, `next_pow2`, `ceil_div`; `math.bits` and `math.float` for bit counts and float functions |
| `std.encoding` | `hex.encode(src, n, dst, cap)`, `hex.decode`, `binary.put_uint(dst, v, size, order)`, `binary.get_uint`, `leb128` |
| `std.system.panic` | `panic("msg")` for a state that must not continue; it does not add a newline |

## Testing with std

`std.allocator.testing` catches what the page allocator forgives: reads past the end fault, frees are checked, and allocation failure can be forced. Use it in `test` blocks to check that a function frees on every path.

```mach fragment
use A: std.allocator;
use T: std.allocator.testing;

test squares__frees_on_refusal {
    var t: T.Testing;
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

Ordinals count every request since `T.init`, so offset by `T.attempt_count`. `T.walk` runs an attempt once per possible failure point. Other checks: `live_count`, `double_free_count`, `size_mismatch_count`.

Other topics: `mach skill comptime` (packs and `std.derive`), `mach skill secrecy` (`^` values, `std.crypto.ct`, `std.memory.secret`), `mach skill ffi` (linking C, which affects threads), `mach skill cli` (building and running).
