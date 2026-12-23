[mach](../README.md) / [lsp](README.md) / **pending**

# mach.lsp.pending

the client requests the worker still owes an answer, as the supervisor sees them

The supervisor answers these itself when the worker dies, and bounds the ones
being handled with the request deadline. Both need every outstanding
request, not the newest: a client sends a request while another waits, and an
id may be a string, which is answered by echoing its token back unchanged.

A held request is waiting for a build, not being handled, so it is
kept but does not count as active until the worker says it resumed.

Not thread-safe: the supervisor guards it with its own lock.

Source: [`src/lsp/pending.mach`](../../../src/lsp/pending.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Request`](#request) | `rec` | one outstanding request |
| [`Ledger`](#ledger) | `rec` | the outstanding requests, oldest first |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty ledger taking its entries from `alloc`, released with `dnit` |
| [`dnit`](#dnit) | release every request the ledger holds, leaving it empty |
| [`open`](#open) | record a request the client sent |
| [`close`](#close) | forget a request the worker answered |
| [`hold`](#hold) | mark a request held for a build, or resumed from one |
| [`active`](#active) | whether any request is being handled rather than held |
| [`take`](#take) | move every request out, leaving `l` empty |

---

## Types

### Request

```mach
pub rec Request {
    id:   str;
    held: bool;
}
```

one outstanding request

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `str` | its id token as it appeared on the wire, owned |
| `held` | `bool` | the worker is holding it for a build |

### Ledger

```mach
pub rec Ledger {
    alloc: *Allocator;
    items: *Request;
    len:   usize;
    cap:   usize;
}
```

the outstanding requests, oldest first

## Functions

### init

```mach
pub fun init(alloc: *Allocator) Ledger
```

an empty ledger taking its entries from `alloc`, released with `dnit`

### dnit

```mach
pub fun dnit(l: *Ledger)
```

release every request the ledger holds, leaving it empty

### open

```mach
pub fun open(l: *Ledger, id: str) bool
```

record a request the client sent

| Parameter | |
| :--- | :--- |
| **returns** | false when it could not be recorded, so a crash will not answer it |

### close

```mach
pub fun close(l: *Ledger, id: str) bool
```

forget a request the worker answered

| Parameter | |
| :--- | :--- |
| **returns** | whether it was outstanding |

### hold

```mach
pub fun hold(l: *Ledger, id: str, held: bool)
```

mark a request held for a build, or resumed from one

### active

```mach
pub fun active(l: *Ledger) bool
```

whether any request is being handled rather than held

### take

```mach
pub fun take(l: *Ledger) Ledger
```

move every request out, leaving `l` empty

