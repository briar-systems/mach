[mach](../README.md) / [lsp](README.md) / **published**

# mach.lsp.published

the URIs the client is shown diagnostics on, as the supervisor relayed them

What a client shows is the last `publishDiagnostics` it was sent for each URI,
whichever worker sent it. A worker keeps its own record of what it published
and publishes only what differs from that record (`notes`), so a replacement,
whose record starts empty, never takes back what a dead worker left behind.
The supervisor relays every frame and outlives every worker, so the
record of what the client is shown is kept here, and a replacement starts
from what it can see.

Not thread-safe: only the thread relaying worker output touches it.

Source: [`src/lsp/published.mach`](../../../src/lsp/published.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Published`](#published) | `rec` | the URIs whose last publish carried at least one diagnostic, each owned |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty set taking its entries from `alloc`, released with `dnit` |
| [`dnit`](#dnit) | release every URI the set holds, leaving it empty |
| [`note`](#note) | record a publish on `uri`: shown when it carried diagnostics, cleared when not |
| [`take_at`](#take_at) | forget the URI at `i`, returning it to the caller to own |

---

## Types

### Published

```mach
pub rec Published {
    alloc: *Allocator;
    uris:  *str;
    len:   usize;
    cap:   usize;
}
```

the URIs whose last publish carried at least one diagnostic, each owned

## Functions

### init

```mach
pub fun init(alloc: *Allocator) Published
```

an empty set taking its entries from `alloc`, released with `dnit`

### dnit

```mach
pub fun dnit(p: *Published)
```

release every URI the set holds, leaving it empty

### note

```mach
pub fun note(p: *Published, uri: str, shown: bool) bool
```

record a publish on `uri`: shown when it carried diagnostics, cleared when not

| Parameter | |
| :--- | :--- |
| **returns** | false when a shown URI could not be recorded |

### take_at

```mach
pub fun take_at(p: *Published, i: usize) str
```

forget the URI at `i`, returning it to the caller to own

