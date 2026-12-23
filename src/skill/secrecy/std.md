# Secrets in std

Signatures and doc comments are in `dep/std/doc/`. This lists what exists and the traps.

## `std.crypto.ct`

All are `#[constant_time("soft")]` except `begin` and `zeroize_plain`, so a constant-time caller may pass secrets to them. A comparison returns a secret `^u8` flag, 0 or 1, and one flag drives any width: `ct.select_u32(ct.eq[u8](x, y), a, b)`.

| Function | Use |
|---|---|
| `is_zero[T](a)`, `eq[T](a, b)`, `lt[T](a, b)`, `gt[T](a, b)` | flag. Unsigned `T` |
| `mask_u8/u16/u32/u64/usize(flag)` | all-ones or zero from the flag's low bit |
| `select_u8/u16/u32/u64/usize(flag, a, b)` | `a` when the flag is 1, else `b` |
| `eq_bytes(a, b, len)` | buffer equality flag, time depends on `len` only |
| `lookup_u8/u32/u64(table, len, idx)` | read at `idx: ^usize` from a `*^uN` table by full scan, cost linear in `len`. Out of range gives 0 |
| `zeroize(p: *^u8, n)` | kept wipe. `zeroize_plain(p: *u8, n)` for public-typed memory that may hold secrets |
| `copy_bytes(dst, src, n)`, `move_bytes(dst, src, n)` | secret copy. Only `move_bytes` allows overlap |
| `begin() bool`, `end()` | `begin` turns the hardware mode on for the thread across unmarked code and says whether it is on. `end` does nothing: the mode stays on |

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

## `std.memory.secret`

Secret storage, locked against paging, between two guard pages, zero-filled and aligned to `ALIGN`. Needs the pages capability. Linux keeps it out of core dumps, darwin and windows cannot.

- `allocate(size, out: **^u8)`, `deallocate(data, size)`, `allocate_typed[T](count, out: **T)`, `deallocate_typed[T](data, count)`. Each returns `err[io_error.Error]`.
- Release wipes before freeing. `(nil, 0)` is a successful no-op. A release refused as `INVALID` (wrong or misaligned pointer, size or count mismatch) writes nothing, so the storage is still live and unwiped. A failed native release leaves it wiped and still yours.
- A refused lock fails the allocation with operation `OP_LOCK`, never an unlocked fallback. A host that cannot lock or guard at all (wasi) refuses until the program calls `accept_unlocked()`.
- Borrows carry secret storage across `ptr` contexts such as worker tasks, since `*^u8` cannot become `ptr`: `borrow_acquire(data, size, out: *Borrow)` lends it to a handle. `borrow_data`, `borrow_size`, `borrow_wipe`, `borrow_fill`, `borrow_drain`, `borrow_copy` use it. `borrow_release` neither wipes nor frees. A dead handle is `CLOSED` (nil or 0 from `borrow_data` and `borrow_size`).

## Elsewhere

| Facility | Use |
|---|---|
| `std.memory.zero[T](p, count)` | `$zeroize` when `T` holds a secret, a raw fill otherwise |
| `std.crypto.rand.fill_secret(data: *^u8, len)` | fill from OS entropy. On error the storage is wiped |
| `std.io.file.secret.read_at(file, data, len, file_offset)`, `write_at` | positioned I/O straight into and out of `*^u8`, returning the count moved, which may be short. After a failed read the span is unspecified. `borrow_read_at` and `borrow_write_at` take a borrow |
| `std.system.timing.mode()` | `AVAILABLE` or `UNAVAILABLE`, whether the process can switch a hardware timing mode. `AVAILABLE` is 0, so compare by name |
| `std.system.dit` | `available() bool` and `engage() bool` on every target. `enable`, `disable`, `read` only on aarch64 other than windows. `enable` does not check availability |

`std.format` and `std.print` refuse a `^` argument, and a pointer to secret storage, with `comptime.user_error`. `std.derive` (`eq`, `hash`, `clone`, `fmt`, `check`) refuses a record with a `^` field the same way: write a secrecy-aware walk with `$is_secret`.
