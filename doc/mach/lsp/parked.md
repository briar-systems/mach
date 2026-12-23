[mach](../README.md) / [lsp](README.md) / **parked**

# mach.lsp.parked

requests held until the snapshot they need exists

A request that must not answer from a snapshot behind its buffers - a rename,
a reference list, a code action - waits here while a rebuild that will
catch the snapshot up is on its way. The request is kept as the bytes it
arrived as, because the parse arena that produced its tree is released at the
end of every message, and re-dispatching the bytes later runs the handler
exactly as if the request had just arrived.

Arrival order is kept. The queue is owned by the analysis thread alone.

Source: [`src/lsp/parked.mach`](../../../src/lsp/parked.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Entry`](#entry) | `rec` | one held request |
| [`Queue`](#queue) | `rec` | the held requests, oldest first |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty queue whose copies `alloc` owns |
| [`dnit`](#dnit) | release every held request and the queue's storage |
| [`push`](#push) | hold a request, copying everything it needs |
| [`take`](#take) | move every held request out, leaving `q` empty |
| [`entry_free`](#entry_free) | release one entry's owned strings |
| [`names`](#names) | whether `e` names `uri` |
| [`holds`](#holds) | whether a request with this id token is held |

---

## Types

### Entry

```mach
pub rec Entry {
    body: str;
    len:  usize;
    uri:  str;
    id:   str;
}
```

one held request

| Field | Type | |
| :--- | :--- | :--- |
| `body` | `str` | the request's JSON text, owned |
| `len` | `usize` | byte length of `body` |
| `uri` | `str` | the document the request names, owned, or nil |
| `id` | `str` | the request id token as it appeared on the wire, owned |

### Queue

```mach
pub rec Queue {
    alloc: *Allocator;
    items: *Entry;
    len:   usize;
    cap:   usize;
}
```

the held requests, oldest first

## Functions

### init

```mach
pub fun init(alloc: *Allocator) Queue
```

an empty queue whose copies `alloc` owns

### dnit

```mach
pub fun dnit(q: *Queue)
```

release every held request and the queue's storage

### push

```mach
pub fun push(q: *Queue, body: str, len: usize, uri: str, id: str) bool
```

hold a request, copying everything it needs

| Parameter | |
| :--- | :--- |
| `q` | the queue |
| `body` | the request's JSON text |
| `len` | its byte length |
| `uri` | the document it names, or nil |
| `id` | its id token |
| **returns** | false when the copy could not be made, and the caller answers it instead |

### take

```mach
pub fun take(q: *Queue) Queue
```

move every held request out, leaving `q` empty

### entry_free

```mach
pub fun entry_free(alloc: *Allocator, e: *Entry)
```

release one entry's owned strings

### names

```mach
pub fun names(e: *Entry, uri: str) bool
```

whether `e` names `uri`

### holds

```mach
pub fun holds(q: *Queue, id: str) bool
```

whether a request with this id token is held

