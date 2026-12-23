[mach](../README.md) / [lsp](README.md) / **transport**

# mach.lsp.transport

bounded LSP base-protocol framing over stdin/stdout

reads one `Content-Length` frame at a time, distinguishes clean EOF from a
truncated / malformed frame and an OS error, and caps both headers and bodies
before allocating from attacker-controlled lengths. writes are latched: once
stdout fails, every later send reports false without attempting more output.

Source: [`src/lsp/transport.mach`](../../../src/lsp/transport.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Message`](#message) | `rec` | one received message |
| [`ReadStatus`](#readstatus) | `def` | read_message outcomes |

| Functions | |
| :--- | :--- |
| [`message_free`](#message_free) | release a message's owned body and zero it |
| [`write_failed`](#write_failed) | whether any response write has failed during this process |
| [`read_message`](#read_message) | read one bounded frame from stdin |
| [`read_message_from`](#read_message_from) | read one bounded frame from `handle` |
| [`send_message`](#send_message) | frame `body` and write it to stdout |
| [`write_frame_to`](#write_frame_to) | write one `Content-Length` frame to `handle`, without the stdout write-failure latch, which belongs to the client stream alone |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `READ_OK` | `ReadStatus` | `0` |  |
| `READ_EOF` | `ReadStatus` | `1` |  |
| `READ_MALFORMED` | `ReadStatus` | `2` |  |
| `READ_ERROR` | `ReadStatus` | `3` |  |

## Types

### Message

```mach
pub rec Message {
    body:     str;
    body_len: usize;
}
```

one received message. `body` is owned and nil-terminated

### ReadStatus

```mach
pub def ReadStatus: u8
```

read_message outcomes

## Functions

### message_free

```mach
pub fun message_free(alloc: *Allocator, msg: *Message)
```

release a message's owned body and zero it

| Parameter | |
| :--- | :--- |
| `alloc` | allocator passed to read_message |
| `msg` | message returned by read_message |

### write_failed

```mach
pub fun write_failed() bool
```

whether any response write has failed during this process

| Parameter | |
| :--- | :--- |
| **returns** | true after the first failed stdout write |

### read_message

```mach
pub fun read_message(msg: *Message, alloc: *Allocator) ReadStatus
```

read one bounded frame from stdin

| Parameter | |
| :--- | :--- |
| `msg` | output message, owned on READ_OK and zeroed otherwise |
| `alloc` | allocator for bounded header and body storage |
| **returns** | READ_OK, clean READ_EOF, READ_MALFORMED, or READ_ERROR |

### read_message_from

```mach
pub fun read_message_from(handle: usize, msg: *Message, alloc: *Allocator) ReadStatus
```

read one bounded frame from `handle`

The supervisor relays frames between the client and a worker child, so the
framing is no longer tied to this process's stdio. Bounds, EINTR handling,
and the clean-EOF distinction are the same wherever the bytes come from.

| Parameter | |
| :--- | :--- |
| `handle` | descriptor to read from |
| `msg` | output message, owned on READ_OK and zeroed otherwise |
| `alloc` | allocator for bounded header and body storage |
| **returns** | READ_OK, clean READ_EOF, READ_MALFORMED, or READ_ERROR |

### send_message

```mach
pub fun send_message(body: str) bool
```

frame `body` and write it to stdout

| Parameter | |
| :--- | :--- |
| `body` | nil-terminated JSON payload |
| **returns** | true when fully written, false when this or an earlier write to stdout failed |

### write_frame_to

```mach
pub fun write_frame_to(handle: usize, body: str, len: usize) bool
```

write one `Content-Length` frame to `handle`, without the stdout write-failure latch, which
belongs to the client stream alone

| Parameter | |
| :--- | :--- |
| `handle` | descriptor to write to |
| `body` | message body |
| `len` | body length in bytes |
| **returns** | true when the whole frame was written, or `body` is nil |

