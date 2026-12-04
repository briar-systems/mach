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

| On `Message` | |
| :--- | :--- |
| [`message_free`](#message_free) | release a message's owned body and zero it |
| [`read_message`](#read_message) | read one bounded frame from stdin |
| [`read_message_from`](#read_message_from) | read one bounded frame from `handle` |

| On `ReadStatus` | |
| :--- | :--- |
| [`READ_OK`](#readstatus), [`READ_EOF`](#readstatus), [`READ_MALFORMED`](#readstatus), [`READ_ERROR`](#readstatus) | |

| Functions | |
| :--- | :--- |
| [`write_failed`](#write_failed) | whether any response write has failed during this process |
| [`send_message`](#send_message) | frame and write `body` |
| [`write_frame_to`](#write_frame_to) | write one Content-Length frame to `fd` |

---

## Message

```mach
pub rec Message {
    body:     str;
    body_len: usize;
}
```

one received message. `body` is owned and nil-terminated

### message_free

```mach
pub fun message_free(msg: *Message, alloc: *Allocator)
```

release a message's owned body and zero it

| Parameter | |
| :--- | :--- |
| `msg` | message returned by read_message |
| `alloc` | allocator passed to read_message |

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

## ReadStatus

```mach
pub def ReadStatus: u8
```

read_message outcomes

| Name | Value | |
| :--- | :--- | :--- |
| `READ_OK` | `0` |  |
| `READ_EOF` | `1` |  |
| `READ_MALFORMED` | `2` |  |
| `READ_ERROR` | `3` |  |

## Functions

### write_failed

```mach
pub fun write_failed() bool
```

whether any response write has failed during this process

| Parameter | |
| :--- | :--- |
| **returns** | true after the first failed allocation or stdout write |

### send_message

```mach
pub fun send_message(body: str, alloc: *Allocator) bool
```

frame and write `body`

| Parameter | |
| :--- | :--- |
| `body` | nil-terminated JSON payload |
| `alloc` | allocator for the combined header/body frame |
| **returns** | true when fully written, false on allocation or stdout failure |

### write_frame_to

```mach
pub fun write_frame_to(handle: usize, body: str, len: usize) bool
```

write one Content-Length frame to `fd`

The supervisor's counterpart to `send_message`: same framing, but to a child's
input rather than this process's stdout, and without the process-wide
write-failure latch, which belongs to the client stream alone.

| Parameter | |
| :--- | :--- |
| `handle` | descriptor to write to |
| `body` | message body |
| `len` | body length in bytes |
| **returns** | true when the whole frame was written |

