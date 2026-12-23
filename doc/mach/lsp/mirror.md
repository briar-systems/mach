[mach](../README.md) / [lsp](README.md) / **mirror**

# mach.lsp.mirror

what the supervisor must remember to rebuild a worker

Crash containment already answers the request a dying worker was holding and
tells the person what happened. It cannot bring the session back, because
everything the worker knew - which documents are open, what they currently
contain, what the client negotiated at `initialize` - lived only in the
process that died. The client is not going to send any of it again: `didOpen`
is sent once, and every `didChange` after it is a span against text only the
worker was keeping.

So the supervisor keeps its own copy. It is a mirror in the strict sense: it
is built only from frames the client sent, it is never consulted to answer a
request, and it exists to be replayed into a replacement worker so that worker
reaches the state the dead one was in.

The text is maintained rather than the frames that produced it. Keeping every
`didChange` would make replay exact at the cost of growing without bound for
the length of an editing session, and the splice that folds them together is
the same one the worker applies - `textedit` - so the two cannot drift.

Replay is deliberately NOT a transcript. `initialize` and `initialized` go out
verbatim because the worker must see exactly what the client negotiated, but
the open documents go out as freshly built `didOpen` notifications carrying
current text, because that is the state a new worker needs, not the history
that produced it.

Source: [`src/lsp/mirror.mach`](../../../src/lsp/mirror.mach)

Uses types from [`mach.lsp.positions`](positions.md).

| Type | | |
| :--- | :--- | :--- |
| [`Mirror`](#mirror) | `rec` | the replayable half of a session |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty mirror |
| [`dnit`](#dnit) | release every owned string and the slot array |
| [`replay_id`](#replay_id) | the request id whose replayed response must not reach the client |
| [`has_session`](#has_session) | whether there is anything to replay |
| [`is_open`](#is_open) | whether the client holds `uri` open |
| [`record`](#record) | fold one client frame into the mirror |
| [`replay`](#replay) | write the session into a worker's input as a sequence of client frames |

---

## Types

### Mirror

```mach
pub rec Mirror {
    alloc:      *Allocator;
    init_body:  str;
    init_id:    str;
    encoding:   mach.lsp.positions.Encoding;
    ready_body: str;
    trace_body: str;
    docs:       *Doc;
    len:        usize;
}
```

the replayable half of a session

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*Allocator` | allocator owning every string here |
| `init_body` | `str` | owned verbatim `initialize` request frame |
| `init_id` | `str` | owned id token of that request |
| `encoding` | `mach.lsp.positions.Encoding` | the position encoding that request settles on, which every later change's columns are counted in |
| `ready_body` | `str` | owned verbatim `initialized` notification frame, nil until seen |
| `trace_body` | `str` | owned verbatim last `$/setTrace` frame, nil until seen |
| `docs` | `*Doc` | open-document slots |
| `len` | `usize` | number of slots |

## Functions

### init

```mach
pub fun init(m: *Mirror, alloc: *Allocator)
```

an empty mirror

| Parameter | |
| :--- | :--- |
| `m` | the mirror to fill in |
| `alloc` | allocator owning everything the mirror keeps |

### dnit

```mach
pub fun dnit(m: *Mirror)
```

release every owned string and the slot array

| Parameter | |
| :--- | :--- |
| `m` | the mirror |

### replay_id

```mach
pub fun replay_id(m: *Mirror) str
```

the request id whose replayed response must not reach the client

`initialize` is replayed verbatim, so the replacement worker answers it with
the id the client used - an id the client already has a response for. Sending
the second one would be two responses for one request, which is exactly what
the worker's own dispatcher backstop exists to prevent. The supervisor drops
it instead, and this is how it recognises it.

| Parameter | |
| :--- | :--- |
| `m` | the mirror |
| **returns** | the borrowed id token, or nil when no initialize was seen |

### has_session

```mach
pub fun has_session(m: *Mirror) bool
```

whether there is anything to replay

| Parameter | |
| :--- | :--- |
| `m` | the mirror |
| **returns** | true once an `initialize` has been recorded |

### is_open

```mach
pub fun is_open(m: *Mirror, uri: str) bool
```

whether the client holds `uri` open

| Parameter | |
| :--- | :--- |
| `m` | the mirror |
| `uri` | a document URI |
| **returns** | true while the client holds it open |

### record

```mach
pub fun record(m: *Mirror, body: str, len: usize)
```

fold one client frame into the mirror

Unrecognised methods are ignored rather than stored: the mirror holds session
state, and a frame that does not change that state has nothing to contribute
to a replay.

| Parameter | |
| :--- | :--- |
| `m` | the mirror |
| `body` | the frame body |
| `len` | its length |

### replay

```mach
pub fun replay(m: *Mirror, to: usize) bool
```

write the session into a worker's input as a sequence of client frames

Order is the protocol's: the worker must be initialized before it is told
about a document. A write failure stops the replay - the replacement worker is
already gone, and pushing the rest of the session into a broken pipe would
only turn one failure into several.

| Parameter | |
| :--- | :--- |
| `m` | the mirror |
| `to` | the worker's input |
| **returns** | true when the whole session was written |

