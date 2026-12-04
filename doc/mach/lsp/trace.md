[mach](../README.md) / [lsp](README.md) / **trace**

# mach.lsp.trace

the server's trace: notes about its own behaviour, and a record of messages

The LSP speaks JSON-RPC on stdout, so a trace goes to a file, or to stderr,
where an editor collects a server's own output. Where it goes and how much it
records are decided by `settings`, from the client's options, the environment
and the defaults, and applied here by `start` once `initialize` has said what
it configures (#264).

Nothing is written before that (#285). A line from before `initialize` is
kept in memory, and written once the destination is known, or dropped when
the trace turns out to be off. So a session is never split across two
destinations, and an option that silences the trace silences all of it.

What a trace may contain is a separate decision from whether it is on. A
message body is the user's source code: every `didOpen` carries a whole file
and every `didChange` carries whatever they just typed. So the default
records only what a message IS - direction, method, id, size, timing - and
the bodies need the `bodies` level, which is a deliberate second decision and
still capped. A line kept from before `initialize` never carries a body,
because the level that would allow one is not known yet.

Source: [`src/lsp/trace.mach`](../../../src/lsp/trace.mach)

| Functions | |
| :--- | :--- |
| [`mute_frames`](#mute_frames) | stop recording protocol frames in this process |
| [`settled`](#settled) | whether `start` has run |
| [`start`](#start) | apply the trace settings, and write or drop what was kept until now |
| [`set_level`](#set_level) | move the level, as `$/setTrace` does |
| [`log`](#log) | append a message to the trace, best-effort |
| [`enabled`](#enabled) | whether a line would be recorded, so a caller can skip building one it would drop |
| [`bodies`](#bodies) | whether message bodies may be written to the trace |
| [`frame`](#frame) | record one protocol frame |
| [`now_ns`](#now_ns) | monotonic nanoseconds, for span timing |
| [`logf`](#logf) | append one formatted line to the trace; a no-op when the trace is off |

| Constants | |
| :--- | :--- |
| [`LEVEL_OFF`](#constants) | how much a trace records: nothing, what each message is, or its body too |
| [`LEVEL_MESSAGES`](#constants), [`LEVEL_BODIES`](#constants) | |
| [`MAX_PATH`](#constants) | the longest trace file path, with its terminator |

---

## Functions

### mute_frames

```mach
pub fun mute_frames()
```

stop recording protocol frames in this process

### settled

```mach
pub fun settled() bool
```

whether `start` has run

### start

```mach
pub fun start(level: u8, file: str)
```

apply the trace settings, and write or drop what was kept until now

| Parameter | |
| :--- | :--- |
| `level` | the effective level |
| `file` | the file to append to, or nil for stderr |

### set_level

```mach
pub fun set_level(level: u8)
```

move the level, as `$/setTrace` does. it overrides whatever `start` chose,
and means nothing before it

### log

```mach
pub fun log(msg: str)
```

append a message to the trace, best-effort

| Parameter | |
| :--- | :--- |
| `msg` | null-terminated message to append; nil / empty is a no-op |

### enabled

```mach
pub fun enabled() bool
```

whether a line would be recorded, so a caller can skip building one it would
drop. before `start` every line is kept, since the trace may turn out on

### bodies

```mach
pub fun bodies() bool
```

whether message bodies may be written to the trace

### frame

```mach
pub fun frame(label: str, body: str, len: usize)
```

record one protocol frame

`label` names the direction ("recv" / "send"). The size is always recorded
because it is the part that is useful without being sensitive: it is how a
truncated or oversized frame is recognised. The body follows only when it has
been explicitly asked for, and only up to the cap - a truncated line says so
rather than trailing off, so a reader is never left wondering whether the
server sent something malformed or the log simply stopped.

| Parameter | |
| :--- | :--- |
| `label` | direction tag |
| `body` | the frame body |
| `len` | its length in bytes |

### now_ns

```mach
pub fun now_ns() i64
```

monotonic nanoseconds, for span timing

| Parameter | |
| :--- | :--- |
| **returns** | the monotonic clock reading in nanoseconds |

### logf

```mach
pub fun logf(fmt: str, va: ...)
```

append one formatted line to the trace; a no-op when the trace is off

| Parameter | |
| :--- | :--- |
| `fmt` | std.format hole syntax |
| `va` | comptime variadic argument pack |

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LEVEL_OFF` | `u8` | `0` | how much a trace records: nothing, what each message is, or its body too |
| `LEVEL_MESSAGES` | `u8` | `1` |  |
| `LEVEL_BODIES` | `u8` | `2` |  |
| `MAX_PATH` | `usize` | `512` | the longest trace file path, with its terminator |

