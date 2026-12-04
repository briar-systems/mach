[mach](../README.md) / [lsp](README.md) / **parked**

# mach.lsp.parked

requests held until the snapshot they need exists

A request that must not answer from a snapshot behind its buffers - a rename,
a reference list, a code action (#251) - waits here while a rebuild that will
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

| On `Entry` | |
| :--- | :--- |
| [`entry_free`](#entry_free) | release one entry's owned strings |
| [`names`](#names) | whether `e` names `uri` |

| On `Queue` | |
| :--- | :--- |
| [`init`](#init), [`dnit`](#dnit) | |
| [`push`](#push) | hold a request, copying everything it needs |
| [`take`](#take) | move every held request out, leaving `q` empty |

---

## Entry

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

## Queue

```mach
pub rec Queue {
    alloc: *Allocator;
    items: *Entry;
    len:   usize;
    cap:   usize;
}
```

the held requests, oldest first

### init

```mach
pub fun init(alloc: *Allocator) Queue
```

### dnit

```mach
pub fun dnit(q: *Queue)
```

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
| **returns** | false when the copy could not be made; the caller answers it instead |

### take

```mach
pub fun take(q: *Queue) Queue
```

move every held request out, leaving `q` empty

