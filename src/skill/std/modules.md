# std module map

Names are a way in, not the full list. `dep/std/doc/std/<module path>.md` has every signature and error case.

Alias a module whose leaf name collides (`use A: std.allocator;`, `use fs: std.filesystem;`, `use io_error: std.io.error;`, `use std_args: std.args;`), and note that `std.allocator.heap` and `std.collections.heap` are both `heap`. Import a type or a hot function by its own name (`use std.collections.vector.Vector;`).

## Core

| Need | Module | Main names |
|---|---|---|
| entry point | `std.runtime` | import it in the file with `#[symbol("main")] fun main(argc: i64, argv: **u8) i64` |
| scalar aliases | `std.types.bool`, `size`, `char` | `bool` (`u1`), `true`, `false`, `usize`, `isize`, `char` (`u8`) |
| outcomes | `std.types.result`, `option`, `error` | `res`, `opt`, `err` |
| strings | `std.types.string`, `std.text.string`, `std.types.view` | `str`, `OwnedString`, `str_dup`, `str_free`, `View` |
| number parsing, UTF-8 | `std.text.parse`, `std.text.utf8` | `parse_i64`, `parse_f64`, `decode`, `validate` |
| allocators | `std.allocator` and children | `page`, `heap`, `arena`, `fixed`, `bump`, `testing`, `stack` (`mark`, `release`) |
| printing, formatting | `std.print`, `std.format` | `printlnf`, `eprintln`, `sprint`, `format` |
| readers, writers, errors | `std.io.reader`, `writer`, `error` | `Reader`, `Writer`, `read_all`, `write_all` |
| line input | `std.input` | `read_line`, `read_line_from` |
| abort | `std.system.panic` | `panic("msg")` writes to stderr and exits 255, adds no newline. For a state that must not continue |

## System

| Need | Module | Main names |
|---|---|---|
| files, directories, watching | `std.filesystem`, `std.filesystem.watch`, `std.io.stream` | `open`, `read_string`, `read_dir`, `File`, `close` |
| paths | `std.types.path` | `Path`, `join`, `parent`, `extension` |
| command line | `std.args`, `std.args.help` | `Flag`, `Command`, `parse`, `render` |
| environment, user folders | `std.process.env` | `value`, `environ`, `home_dir`, `config_dir` |
| child processes, exit | `std.process.exec` | `run`, `output`, `spawn`, `wait`, `exit` |
| signals and process events | `std.process.events` | |
| time | `std.chrono.time`, `duration`, `date`, `format` | `now`, `instant`, `Duration`, `date_from_time`, `rfc3339` |
| sleep, OS calls | `std.system.os` | `os.sleep(nsec)`, `os.Environment` |
| CPU features | `std.system.cpu` | `features()` |
| threads and sync | `std.sync.*` | `thread`, `mutex`, `atomic`, `once`, `condition`, `semaphore`, `channel`, `worker_pool`, `cancel` |

## Readers and writers

`Reader{ctx, fn_read}` and `Writer{ctx, fn_write}` are the byte stream interfaces.

| Writer over | Call |
|---|---|
| an open file, which must outlive it | `stream.writer(f)` (and `stream.reader(f)`) |
| a fixed buffer | `writer.memory(?mem, ?buf[0], cap)` takes at most `cap - 1` bytes, then `stalled` |
| growing memory | `writer.memory_growing(?mem, ?a)`, text via `writer.memory_text(?mem)` |
| another writer, buffered | `writer.buffered(?b, ?inner, ?buf[0], cap)`, then `writer.flush(?b)` before the end |
| your own sink | `Writer{ctx: (?state)::ptr, fn_write: f}` with `fun f(ctx: ptr, buf: *u8, len: usize) res[usize, WriteError]` |

| Use | Call |
|---|---|
| write all | `writer.write_all(?w, buf, len)`, `writer.write_str(?w, s)`, both `err[WriteError]` |
| one write | `writer.write(?w, buf, len)` gives the bytes accepted |
| read to the end | `reader.read_all(?a, ?r)` gives `res[Vector[u8], ReadError]`, `reader.read_str` an `OwnedString` |
| read exactly | `reader.read_exact(?r, buf, len)` |
| a line of stdin | `input.read_line(?buf[0], cap)` gives the length without the newline. `InputError` is `read: ReadError` (`read{eof{0}}` is end of input) or `too_long` |

## Collections

A container is made by `init` over `?a`, operated on by pointer and released by `dnit`.

| Module | Type and operations |
|---|---|
| `std.collections.vector` | `Vector[T]`: `push`, `pop`, `get`, `set`, `insert`, `remove`, `swap_remove`, `truncate`, `clear`, `reserve`, `extend(?v, slice)`, `shrink`, `items` |
| `std.collections.slice` | `Slice[T]{data, size}`: `slice.make[T](p, n)`, `get`, `set` |
| `std.collections.map` | `Map[K, V]`, see below |
| `std.collections.set` | `Set[K]`: `insert`, `contains`, `remove`, `iter`, `next` |
| `std.collections.deque` | `Deque[T]`: `push_back`, `push_front`, `pop_back`, `pop_front`, `get` |
| `std.collections.heap` | `Heap[T, heap.Min]` or `heap.Max`: `push`, `pop`, `peek`. `HeapBy[T]` takes a comparison |
| `std.collections.bitset` | `Bitset`: `set`, `clear`, `get`, `toggle`, `count` |
| `std.collections.sort` | on a pointer and length: `sort[T](data, len)`, `sort_by[T](data, len, cmp)` with `fun(*T, *T) i64`, `sort_stable[T](data, len, scratch)` (scratch of `len / 2`), `binary_search` gives a `SearchPosition`, `reverse` |

`Map` hashes and compares keys by their natural hash and equality (integers, floats, `str` by content, records field by field). `init_by` gives a `MapBy` with your `fun(*K) u64` and `fun(*K, *K) bool`. `init_keyed` gives a `MapKeyed` under SipHash, for keys an untrusted peer picks (`siphash.random_key`). Their functions end in `_by` or `_keyed`. `Set` has the same three forms. Iteration order is unspecified, an insert may end a walk, and `Entry` holds pointers into the map:

```mach
use std.collections.map;
use std.collections.map.Map;

fun total(m: *Map[u32, i64]) i64 {
    var it:  map.Iter            = map.iter[u32, i64](m);
    var e:   map.Entry[u32, i64];
    var sum: i64                 = 0;
    for (map.next[u32, i64](m, ?it, ?e)) {
        sum = sum + @e.value;
    }
    ret sum;
}
```

## Smaller modules

| Module | Use |
|---|---|
| `std.memory` | `copy[T](dst, src, n)` (no overlap), `move[T]` (overlap allowed), `fill[T](p, v, n)`, `zero[T](p, n)`, `equal[T](a, b, n)`. `raw_*` work on `ptr` and bytes |
| `std.math` | `min`, `max`, `clamp`, `abs` on `i64`, `umin`, `umax` on `u64`, `sat_add`, `sat_sub`, `sat_mul`, `is_pow2`, `next_pow2`, `ceil_div`, `log2` |
| `std.math.bits`, `std.math.float` | `popcount`, `clz`, `ctz`, `byte_swap`, rotates. `sqrt_f64`, `floor_f64`, `fma_f64`, `sin_f32` |
| `std.rand` | `rand.make()` or `rand.seed(a, b, c, d)` gives an `Rng`: `next(?r)`, `range(?r, lo, hi)` (hi excluded), `shuffle[T]`. Not for secrets |
| `std.crypto.rand` | `fill(buf, len)` for secrets, `u64`, `u32` |
| `std.crypto.hash.*` | `fnv1a`, `siphash` |
| `std.encoding.*` | `hex.encode(src, n, dst, cap)`, `hex.decode`, `binary.put_uint(dst, v, size, order)`, `binary.get_uint`, `leb128` |
| `std.log` | `log.info(msg)`, `warn`, `error`, `debug` write logfmt lines to stderr. `log.set_level`, `log.set_writer(?w)` (borrowed for every later call), `log.logger(...)` for a separate sink |
| `std.terminal` | `enable_raw`, `disable_raw`, `poll_key`, `size`, `read_input`, `write_output`, `is_terminal` |
| `std.net.*` | `tcp`, `udp`, `socket`, `ip`, `local` (same-host), `dns`, `resolve`, `async` |
| `std.derive` | derived `eq`, `hash`, `clone`, `fmt`, see the `comptime` topic |
