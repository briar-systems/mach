[mach](../README.md) / [lsp](README.md) / **json**

# mach.lsp.json

JSON-RPC message reading and LSP payload construction

reading goes through the `json` package: a message is parsed once into a real
Value tree and every field is reached by navigating it. the server used to
scan the raw body for a quoted key, which matched that key ANYWHERE in the
document - including inside an opened file's own source text, which for a
language server is attacker-shaped input. structure, ordering, nesting, and
escapes are now the parser's problem, not a scanner's.

a parsed tree borrows its string bytes from the message body and the std
parser has no free entry, so a message is parsed into a per-message arena
that `Reader` resets once the message is handled. that also retires the
per-field owned-string bookkeeping the scanner required.

writing stays a `Buf` append sink: LSP payloads are shaped by the data
(a diagnostic's related locations, a rename's per-file edits), so the
fragment count is only known while emitting. string escaping is the std
emitter's, so a control byte or a non-ASCII identifier survives the trip.

Source: [`src/lsp/json.mach`](../../../src/lsp/json.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Buf`](#buf) | `rec` | a growable byte buffer for assembling one JSON payload |
| [`Message`](#message) | `rec` | one parsed JSON-RPC message and the arena its tree lives in |
| [`Reader`](#reader) | `rec` | a reusable per-message parse arena |

| On `Buf` | |
| :--- | :--- |
| [`buf_init`](#buf_init) | construct an empty buffer over `alloc`; no allocation until the first push |
| [`buf_dnit`](#buf_dnit) | release a buffer's storage; safe on an already-released or failed buffer |
| [`buf_push`](#buf_push) | append `s` verbatim (no escaping) |
| [`buf_push_byte`](#buf_push_byte) | append one byte verbatim |
| [`buf_writer`](#buf_writer) | a `std.io.writer` view over `b`, so the std JSON escaper can emit into it |
| [`buf_push_quoted`](#buf_push_quoted) | append `s` as a quoted JSON string, escaped by the std emitter |
| [`buf_push_usize`](#buf_push_usize) | append `value` in base 10 |
| [`buf_push_i64`](#buf_push_i64) | append `value` in base 10 with a leading sign for negatives |
| [`buf_len`](#buf_len) | bytes written so far, as a mark for `buf_rewind` |
| [`buf_rewind`](#buf_rewind) | discard everything written after `mark` |
| [`buf_str`](#buf_str) | the buffer's contents as a nul-terminated string BORROWED from the buffer - invalidated by any later push and freed by `buf_dnit` |
| [`buf_push_id`](#buf_push_id) | append a JSON-RPC id verbatim, preserving its wire type |
| [`buf_push_range`](#buf_push_range) | append the bytes of `s` in `[from, to)` |

| On `Reader` | |
| :--- | :--- |
| [`reader_init`](#reader_init) | construct a message reader over `backing` |
| [`reader_dnit`](#reader_dnit) | release the reader's arena |
| [`reader_alloc`](#reader_alloc) | the reader's arena as an Allocator, for values that live as long as the message |
| [`read`](#read) | parse one message body into the reader's arena |
| [`release`](#release) | roll the arena back, retiring every tree parsed since the last release |

| Functions | |
| :--- | :--- |
| [`member`](#member) | the object member `key` of `v`, or nil when absent or `v` is not an object |
| [`member2`](#member2) | the member `key` of the member `outer` of `v`, or nil at any miss |
| [`element`](#element) | the `index`-th element of array `v`, or nil when out of range |
| [`count`](#count) | the number of elements in array or object `v`, 0 for anything else |
| [`is_null`](#is_null) | whether `v` is present and JSON null |
| [`text`](#text) | the decoded text of string value `v`, allocated from `alloc` |
| [`number`](#number) | the integer value of number `v`, or `fallback` when absent or not a number |
| [`boolean`](#boolean) | the boolean value of `v`, or `fallback` when absent or not a boolean |
| [`text_equals`](#text_equals) | whether string value `v` equals `s` after decoding |
| [`free_str`](#free_str) | release a string returned by `text` |
| [`quote`](#quote) | `s` as an owned, quoted, escaped JSON string literal |
| [`format_usize`](#format_usize) | `value` rendered in base 10 as an owned string |
| [`format_i64`](#format_i64) | `value` rendered in base 10 as an owned string, with a sign for negatives |
| [`id_text`](#id_text) | a request id rendered as its JSON token text, owned by `alloc` |
| [`dup`](#dup) | an owned copy of `s` |

---

## Buf

```mach
pub rec Buf {
    a:      *Allocator;
    data:   *u8;
    len:    usize;
    cap:    usize;
    failed: bool;
}
```

a growable byte buffer for assembling one JSON payload

the fixed-shape responses in this server are assembled by summing their
fragment lengths and appending into one exact allocation. that pattern does
not survive a payload whose SHAPE is data-dependent - a diagnostic's
relatedInformation array, a document's semantic tokens - where the fragment
count is only known while emitting. `Buf` is the append-only sink for those:
grow-by-doubling, nul-terminated on read, and total under allocation failure
(a failed grow latches `failed` and every later push is a no-op, so callers
check once at the end rather than at every push).

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*Allocator` | allocator backing `data` |
| `data` | `*u8` | the bytes written so far, or nil before the first push |
| `len` | `usize` | bytes written |
| `cap` | `usize` | allocated bytes in `data` |
| `failed` | `bool` | an allocation failed; the contents are incomplete and `buf_str` is nil |

### buf_init

```mach
pub fun buf_init(alloc: *Allocator) Buf
```

construct an empty buffer over `alloc`; no allocation until the first push

| Parameter | |
| :--- | :--- |
| `alloc` | allocator backing the buffer |
| **returns** | an empty Buf, released with `buf_dnit` |

### buf_dnit

```mach
pub fun buf_dnit(b: *Buf)
```

release a buffer's storage; safe on an already-released or failed buffer

### buf_push

```mach
pub fun buf_push(b: *Buf, s: str)
```

append `s` verbatim (no escaping). nil is a no-op

### buf_push_byte

```mach
pub fun buf_push_byte(b: *Buf, ch: u8)
```

append one byte verbatim

### buf_writer

```mach
pub fun buf_writer(b: *Buf, w: *std.io.writer.Writer)
```

a `std.io.writer` view over `b`, so the std JSON escaper can emit into it

| Parameter | |
| :--- | :--- |
| `b` | the buffer to wrap |
| `w` | writer initialized in place; borrows `b`, which must outlive it |

### buf_push_quoted

```mach
pub fun buf_push_quoted(b: *Buf, s: str)
```

append `s` as a quoted JSON string, escaped by the std emitter

escaping is `ESCAPE_ENSURE_ASCII`, so every emitted byte is printable ASCII
and a non-ASCII identifier or path survives as a `\uXXXX` escape rather than
raw bytes. nil renders as `""`.

### buf_push_usize

```mach
pub fun buf_push_usize(b: *Buf, value: usize)
```

append `value` in base 10

### buf_push_i64

```mach
pub fun buf_push_i64(b: *Buf, value: i64)
```

append `value` in base 10 with a leading sign for negatives

### buf_len

```mach
pub fun buf_len(b: *Buf) usize
```

bytes written so far, as a mark for `buf_rewind`

| Parameter | |
| :--- | :--- |
| `b` | the buffer |
| **returns** | the current length |

### buf_rewind

```mach
pub fun buf_rewind(b: *Buf, mark: usize)
```

discard everything written after `mark`

What lets a single-pass emitter speculate. A payload whose entries are only
known to be empty once walked - a rename group for a file that turns out to
contribute no edit - can open the entry, walk, and roll back, instead of
walking once to decide and again to write. A failed buffer stays failed.

| Parameter | |
| :--- | :--- |
| `b` | the buffer |
| `mark` | a length previously returned by `buf_len` |

### buf_str

```mach
pub fun buf_str(b: *Buf) str
```

the buffer's contents as a nul-terminated string BORROWED from the buffer -
invalidated by any later push and freed by `buf_dnit`. nil when a push failed
to allocate, so one check here covers every push

| Parameter | |
| :--- | :--- |
| `b` | the buffer |
| **returns** | a borrowed nul-terminated view, or nil when the buffer failed |

### buf_push_id

```mach
pub fun buf_push_id(b: *Buf, id: *json.value.Value)
```

append a JSON-RPC id verbatim, preserving its wire type

an id is a string, an integer, or null, and the response MUST echo the type
the request used. a parsed string's bytes are already wire-escaped, so they
are re-emitted as-is rather than decoded and re-escaped.

| Parameter | |
| :--- | :--- |
| `b` | buffer to append to |
| `id` | the request's id value, or nil for a message that carried none |

### buf_push_range

```mach
pub fun buf_push_range(b: *Buf, s: str, from: usize, to: usize)
```

append the bytes of `s` in `[from, to)`

Splicing a document for an incremental edit needs a substring append; going
through a temporary owned copy would allocate the whole prefix twice.

## Message

```mach
pub rec Message {
    root:  json.value.Value;
    valid: bool;
}
```

one parsed JSON-RPC message and the arena its tree lives in

`root` borrows string bytes from the body the caller still owns, so the body
must outlive the Message. `arena_reset` releases the tree.

| Field | Type | |
| :--- | :--- | :--- |
| `root` | `json.value.Value` | parsed root value; an object for any well-formed message |
| `valid` | `bool` | whether the body parsed at all |

## Reader

```mach
pub rec Reader {
    ar:    std.allocator.arena.Arena;
    ready: bool;
}
```

a reusable per-message parse arena

one server owns one Reader. `read` parses a body into it, `release` rolls the
arena back so the next message reuses the same chunks instead of allocating.

| Field | Type | |
| :--- | :--- | :--- |
| `ar` | `std.allocator.arena.Arena` | the arena backing every parsed tree |
| `ready` | `bool` | whether `ar` was initialized |

### reader_init

```mach
pub fun reader_init(rd: *Reader, backing: *Allocator) bool
```

construct a message reader over `backing`

| Parameter | |
| :--- | :--- |
| `rd` | reader to initialize |
| `backing` | allocator the arena draws chunks from; must outlive the reader |
| **returns** | true when the arena was created |

### reader_dnit

```mach
pub fun reader_dnit(rd: *Reader)
```

release the reader's arena

### reader_alloc

```mach
pub fun reader_alloc(rd: *Reader) *Allocator
```

the reader's arena as an Allocator, for values that live as long as the message

| Parameter | |
| :--- | :--- |
| `rd` | the reader |
| **returns** | the arena allocator, or nil when the reader failed to initialize |

### read

```mach
pub fun read(rd: *Reader, body: str, len: usize) Message
```

parse one message body into the reader's arena

`body` is borrowed: the returned tree points into it and stays valid until
`release`. an unparseable body yields a Message with `valid` false, which the
caller answers with a JSON-RPC parse error rather than ignoring.

| Parameter | |
| :--- | :--- |
| `rd` | the reader owning the arena |
| `body` | nul-terminated message body, retained by the caller |
| `len` | body length in bytes |
| **returns** | the parsed message |

### release

```mach
pub fun release(rd: *Reader)
```

roll the arena back, retiring every tree parsed since the last release

## Functions

### member

```mach
pub fun member(v: *json.value.Value, key: str) *json.value.Value
```

the object member `key` of `v`, or nil when absent or `v` is not an object

| Parameter | |
| :--- | :--- |
| `v` | value to read |
| `key` | member name |
| **returns** | borrowed member value, or nil |

### member2

```mach
pub fun member2(v: *json.value.Value, outer: str, key: str) *json.value.Value
```

the member `key` of the member `outer` of `v`, or nil at any miss

| Parameter | |
| :--- | :--- |
| `v` | value to read |
| `outer` | outer member name |
| `key` | inner member name |
| **returns** | borrowed member value, or nil |

### element

```mach
pub fun element(v: *json.value.Value, index: usize) *json.value.Value
```

the `index`-th element of array `v`, or nil when out of range

### count

```mach
pub fun count(v: *json.value.Value) usize
```

the number of elements in array or object `v`, 0 for anything else

### is_null

```mach
pub fun is_null(v: *json.value.Value) bool
```

whether `v` is present and JSON null

### text

```mach
pub fun text(v: *json.value.Value, alloc: *Allocator) str
```

the decoded text of string value `v`, allocated from `alloc`

JSON escapes are resolved, so the result is the logical text the client sent.
nil when `v` is absent or not a string.

| Parameter | |
| :--- | :--- |
| `v` | value to decode |
| `alloc` | allocator backing the returned string |
| **returns** | owned nul-terminated text, or nil |

### number

```mach
pub fun number(v: *json.value.Value, fallback: i64) i64
```

the integer value of number `v`, or `fallback` when absent or not a number

### boolean

```mach
pub fun boolean(v: *json.value.Value, fallback: bool) bool
```

the boolean value of `v`, or `fallback` when absent or not a boolean

### text_equals

```mach
pub fun text_equals(v: *json.value.Value, s: str, alloc: *Allocator) bool
```

whether string value `v` equals `s` after decoding

compares against the DECODED text, so a client that escapes an ASCII byte in
a method name still matches.

| Parameter | |
| :--- | :--- |
| `v` | value to compare |
| `s` | expected text |
| `alloc` | scratch allocator for the decode |
| **returns** | true when `v` is a string equal to `s` |

### free_str

```mach
pub fun free_str(s: str, alloc: *Allocator)
```

release a string returned by `text`

| Parameter | |
| :--- | :--- |
| `s` | the string to release; nil is a no-op |
| `alloc` | the allocator it was taken from |

### quote

```mach
pub fun quote(s: str, alloc: *Allocator) str
```

`s` as an owned, quoted, escaped JSON string literal

the allocating counterpart to `buf_push_quoted`, for the fragment-assembled
payloads that still size themselves before filling.

| Parameter | |
| :--- | :--- |
| `s` | the text to quote; nil renders as `""` |
| `alloc` | allocator backing the result |
| **returns** | owned nul-terminated literal including its quotes, or nil |

### format_usize

```mach
pub fun format_usize(value: usize, alloc: *Allocator) str
```

`value` rendered in base 10 as an owned string

### format_i64

```mach
pub fun format_i64(value: i64, alloc: *Allocator) str
```

`value` rendered in base 10 as an owned string, with a sign for negatives

### id_text

```mach
pub fun id_text(id: *json.value.Value, alloc: *Allocator) str
```

a request id rendered as its JSON token text, owned by `alloc`

the response must echo the id with the wire type the request used, and the
fragment-assembled replies splice it in as text. nil when the message carried
no id, which marks a notification the server owes no response.

| Parameter | |
| :--- | :--- |
| `id` | the request's id value, or nil |
| `alloc` | allocator backing the result |
| **returns** | owned token text (`"abc"`, `7`, `null`), or nil when there is no id |

### dup

```mach
pub fun dup(s: str, alloc: *Allocator) str
```

an owned copy of `s`

