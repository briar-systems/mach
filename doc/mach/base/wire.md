[mach](../README.md) / [base](README.md) / **wire**

# mach.base.wire

the compiler's one binary codec. a Sink puts little-endian numbers, LEB128
numbers and byte runs, and a Source takes back the fixed-width numbers and
byte runs. the formats the compiler writes and reads (the link carrier,
object snapshots, cache records, the digest memo, recorded warnings, query
fingerprints and cache keys) are each a sequence of these. both fail sticky: once an operation fails every
later one does nothing, so a format writes or reads a whole record and
checks once at the end.

a sink measures, writing nothing, fills storage its caller sized (usually
by measuring first), grows storage it owns, or feeds a sha-256 digest, and
a format writes the same sequence to each. a source reads a bounded span and
never reads past it.

Source: [`src/base/wire.mach`](../../../src/base/wire.mach)

Uses types from [`mach.base.fail`](fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Destination`](#destination) | `def` | where a sink's bytes go |
| [`Sink`](#sink) | `rec` | where a format writes: a measure, fixed storage, grown storage or a digest |
| [`Source`](#source) | `rec` | a bounded span a format reads from |

| Functions | |
| :--- | :--- |
| [`measure`](#measure) | a sink that counts the bytes a sequence takes and writes none |
| [`fixed`](#fixed) | a sink that writes into storage its caller sized |
| [`grown`](#grown) | a sink that writes into storage it grows |
| [`digest`](#digest) | a sink that feeds a sha-256 digest |
| [`dnit`](#dnit) | release a grown sink's storage and leave any sink with nothing put |
| [`refuse`](#refuse) | fail a sink, unless it already failed |
| [`failure`](#failure) | a sink's first failure |
| [`bytes`](#bytes) | the bytes a fixed or grown sink holds |
| [`put_bytes`](#put_bytes) | put a byte run as it is |
| [`put_u8`](#put_u8) | put a u8 |
| [`put_u16`](#put_u16) | put a u16, little endian |
| [`put_u32`](#put_u32) | put a u32, little endian |
| [`put_u64`](#put_u64) | put a u64, little endian |
| [`put_sized`](#put_sized) | put a byte run's u32 length, then its bytes |
| [`take`](#take) | hand off a grown sink's bytes and leave the sink empty |
| [`digest_final`](#digest_final) | the digest of everything a digest sink was fed |
| [`source`](#source-1) | a source over a byte span |
| [`reject`](#reject) | fail a source, as what it read does not form a record |
| [`remaining`](#remaining) | the bytes a source has left to read |
| [`done`](#done) | whether every read of a source succeeded and together they consumed the whole span |
| [`take_bytes`](#take_bytes) | take a run of bytes in place |
| [`take_into`](#take_into) | take a run of bytes into storage |
| [`take_u8`](#take_u8) | take a u8 |
| [`take_u32`](#take_u32) | take a little-endian u32 |
| [`take_u64`](#take_u64) | take a little-endian u64 |
| [`take_count`](#take_count) | take a u32 count of entries |
| [`take_sized`](#take_sized) | take a byte run's u32 length, then its bytes in place |
| [`take_text`](#take_text) | take a sized run that is text, in place |
| [`copy_text`](#copy_text) | the text `take_text` gives, copied |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FIXED` | `Destination` | `1` |  |

## Types

### Destination

```mach
pub def Destination: u8
```

where a sink's bytes go

### Sink

```mach
pub rec Sink {
    to:      Destination;
    storage: *u8;
    cap:     usize;
    grown:   std.encoding.binary.Encoder;
    state:   crypto.hash.sha256.State;
    len:     usize;
    failed:  bool;
    failure: mach.base.fail.Fail;
}
```

where a format writes: a measure, fixed storage, grown storage or a digest

| Field | Type | |
| :--- | :--- | :--- |
| `to` | `Destination` | where the bytes go |
| `storage` | `*u8` | the fixed storage |
| `cap` | `usize` | the bytes of fixed storage |
| `grown` | `std.encoding.binary.Encoder` | the grown storage |
| `state` | `crypto.hash.sha256.State` | the digest being fed |
| `len` | `usize` | the bytes put so far |
| `failed` | `bool` | an operation failed, and every later one does nothing |
| `failure` | `mach.base.fail.Fail` | the first failure |

### Source

```mach
pub rec Source {
    data: *u8;
    len:  usize;
    pos:  usize;
    bad:  bool;
}
```

a bounded span a format reads from

| Field | Type | |
| :--- | :--- | :--- |
| `data` | `*u8` | the span |
| `len` | `usize` | its length in bytes |
| `pos` | `usize` | the bytes read so far |
| `bad` | `bool` | a read failed or the record was rejected, and every later read gives nothing |

## Functions

### measure

```mach
pub fun measure() Sink
```

a sink that counts the bytes a sequence takes and writes none

| Parameter | |
| :--- | :--- |
| **returns** | the sink |

### fixed

```mach
pub fun fixed(storage: *u8, cap: usize) Sink
```

a sink that writes into storage its caller sized

| Parameter | |
| :--- | :--- |
| `storage` | where the bytes go, borrowed |
| `cap` | its length in bytes, which a longer sequence fails the sink over |
| **returns** | the sink |

### grown

```mach
pub fun grown(a: *std.allocator.Allocator) Sink
```

a sink that writes into storage it grows

| Parameter | |
| :--- | :--- |
| `a` | owns the storage |
| **returns** | the sink, released by dnit or handed off by take |

### digest

```mach
pub fun digest() Sink
```

a sink that feeds a sha-256 digest

| Parameter | |
| :--- | :--- |
| **returns** | the sink, whose digest digest_final reads |

### dnit

```mach
pub fun dnit(s: *Sink)
```

release a grown sink's storage and leave any sink with nothing put

| Parameter | |
| :--- | :--- |
| `s` | the sink |

### refuse

```mach
pub fun refuse(s: *Sink, f: mach.base.fail.Fail)
```

fail a sink, unless it already failed

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `f` | why |

### failure

```mach
pub fun failure(s: *Sink) opt[mach.base.fail.Fail]
```

a sink's first failure

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| **returns** | the failure, none while every operation held |

### bytes

```mach
pub fun bytes(s: *Sink) *u8
```

the bytes a fixed or grown sink holds

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| **returns** | its storage, still the sink's, `s.len` bytes of it put |

### put_bytes

```mach
pub fun put_bytes(s: *Sink, data: *u8, len: usize)
```

put a byte run as it is

a run that overflows the sink's length or a fixed sink's capacity, a nonempty run with no
bytes, or a grown sink's allocator refusing fails the sink

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `data` | the run, nil only when it is empty |
| `len` | its length in bytes |

### put_u8

```mach
pub fun put_u8(s: *Sink, v: u8)
```

put a u8

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `v` | the number |

### put_u16

```mach
pub fun put_u16(s: *Sink, v: u16)
```

put a u16, little endian

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `v` | the number |

### put_u32

```mach
pub fun put_u32(s: *Sink, v: u32)
```

put a u32, little endian

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `v` | the number |

### put_u64

```mach
pub fun put_u64(s: *Sink, v: u64)
```

put a u64, little endian

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `v` | the number |

### put_sized

```mach
pub fun put_sized(s: *Sink, data: *u8, len: usize)
```

put a byte run's u32 length, then its bytes

| Parameter | |
| :--- | :--- |
| `s` | the sink, which a run longer than a u32 counts fails |
| `data` | the run, nil only when it is empty |
| `len` | its length in bytes |

### take

```mach
pub fun take(s: *Sink) res[*u8, mach.base.fail.Fail]
```

hand off a grown sink's bytes and leave the sink empty

| Parameter | |
| :--- | :--- |
| `s` | the sink, a grown one, any other being refused |
| **returns** | exactly the bytes put, the caller's in the sink's allocator, nil when there are none, or the sink's first failure |

### digest_final

```mach
pub fun digest_final(s: *Sink, out: *[32]u8)
```

the digest of everything a digest sink was fed

| Parameter | |
| :--- | :--- |
| `s` | the sink |
| `out` | holds the digest |

### source

```mach
pub fun source(data: *u8, len: usize) Source
```

a source over a byte span

| Parameter | |
| :--- | :--- |
| `data` | the span, borrowed |
| `len` | its length in bytes |
| **returns** | the source, at the span's first byte |

### reject

```mach
pub fun reject(r: *Source)
```

fail a source, as what it read does not form a record

| Parameter | |
| :--- | :--- |
| `r` | the source |

### remaining

```mach
pub fun remaining(r: *Source) usize
```

the bytes a source has left to read

| Parameter | |
| :--- | :--- |
| `r` | the source |
| **returns** | how many, 0 once the source failed |

### done

```mach
pub fun done(r: *Source) bool
```

whether every read of a source succeeded and together they consumed the whole span

| Parameter | |
| :--- | :--- |
| `r` | the source |
| **returns** | true when they did |

### take_bytes

```mach
pub fun take_bytes(r: *Source, n: usize) *u8
```

take a run of bytes in place

| Parameter | |
| :--- | :--- |
| `r` | the source, which fails when fewer bytes remain |
| `n` | how many bytes |
| **returns** | the run, inside the source's span, nil when the source failed |

### take_into

```mach
pub fun take_into(r: *Source, dst: *u8, n: usize)
```

take a run of bytes into storage

| Parameter | |
| :--- | :--- |
| `r` | the source, which fails when fewer bytes remain |
| `dst` | holds the run, left as it was when the source failed |
| `n` | how many bytes |

### take_u8

```mach
pub fun take_u8(r: *Source) u8
```

take a u8

| Parameter | |
| :--- | :--- |
| `r` | the source |
| **returns** | the number, 0 when none remains |

### take_u32

```mach
pub fun take_u32(r: *Source) u32
```

take a little-endian u32

| Parameter | |
| :--- | :--- |
| `r` | the source |
| **returns** | the number, 0 when fewer bytes remain |

### take_u64

```mach
pub fun take_u64(r: *Source) u64
```

take a little-endian u64

| Parameter | |
| :--- | :--- |
| `r` | the source |
| **returns** | the number, 0 when fewer bytes remain |

### take_count

```mach
pub fun take_count(r: *Source, min: usize) u32
```

take a u32 count of entries

| Parameter | |
| :--- | :--- |
| `r` | the source, which fails when that many entries cannot fit in what remains |
| `min` | the least bytes an entry takes, not 0 |
| **returns** | the count, 0 when the source failed |

### take_sized

```mach
pub fun take_sized(r: *Source, out_len: *usize) *u8
```

take a byte run's u32 length, then its bytes in place

| Parameter | |
| :--- | :--- |
| `r` | the source |
| `out_len` | the run's length, 0 when the source failed |
| **returns** | the run, inside the source's span, nil when the source failed |

### take_text

```mach
pub fun take_text(r: *Source, out_len: *usize) *u8
```

take a sized run that is text, in place

text is neither empty nor holds a NUL, and any other run rejects the source

| Parameter | |
| :--- | :--- |
| `r` | the source |
| `out_len` | the text's length, 0 where there is none |
| **returns** | the text's bytes, which no NUL ends, nil where there is none |

### copy_text

```mach
pub fun copy_text(r: *Source, a: *std.allocator.Allocator) res[str, mach.base.fail.Fail]
```

the text `take_text` gives, copied

| Parameter | |
| :--- | :--- |
| `r` | the source |
| `a` | owns the copy |
| **returns** | the copy, the caller's, nil where the source is rejected, or the allocator's refusal |

