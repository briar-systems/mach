[mach](../README.md) / [lsp](README.md) / **memo**

# mach.lsp.memo

the semantic token answers kept so a `full/delta` request can be answered

one answer is retained for an open document. it is released when the document closes, when a fresh `full` replaces
it, or when an answer carries no result id.

Source: [`src/lsp/memo.mach`](../../../src/lsp/memo.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Prior`](#prior) | `rec` | the previous full answer for one open document, the array a delta is expressed against |
| [`Memo`](#memo) | `rec` | every retained prior answer, at most one per open document |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty memo over `alloc` |
| [`dnit`](#dnit) | release every retained answer and the slot array |
| [`forget`](#forget) | drop the retained answer for `uri`, if any |
| [`find_prior`](#find_prior) | the retained answer for `uri`, or nil |
| [`remember`](#remember) | make `ints` the retained answer for `uri`, replacing `prior` when it is the document's existing entry |

---

## Types

### Prior

```mach
pub rec Prior {
    uri:    str;
    id:     usize;
    data:   *i64;
    len:    usize;
    cap:    usize;
    in_use: bool;
}
```

the previous full answer for one open document, the array a delta is
expressed against

| Field | Type | |
| :--- | :--- | :--- |
| `uri` | `str` | owned copy of the document URI |
| `id` | `usize` | the result id the client was told for it |
| `data` | `*i64` | the flat integer array of that answer, owned |
| `len` | `usize` | integers in `data` |
| `cap` | `usize` | integers allocated for `data` |
| `in_use` | `bool` | whether the slot holds an answer |

### Memo

```mach
pub rec Memo {
    alloc:   *Allocator;
    entries: *Prior;
    len:     usize;
    next_id: usize;
}
```

every retained prior answer, at most one per open document

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*Allocator` | allocator for the slot array, URIs and integer arrays |
| `entries` | `*Prior` | slot array |
| `len` | `usize` | slots in `entries` |
| `next_id` | `usize` | the next result id to hand out. ids are never reused in a session, so a client holding an old one is told so by a full answer |

## Functions

### init

```mach
pub fun init(alloc: *Allocator) Memo
```

an empty memo over `alloc`

### dnit

```mach
pub fun dnit(m: *Memo)
```

release every retained answer and the slot array

### forget

```mach
pub fun forget(m: *Memo, uri: str)
```

drop the retained answer for `uri`, if any. called when the document closes

### find_prior

```mach
pub fun find_prior(m: *Memo, uri: str) *Prior
```

the retained answer for `uri`, or nil

### remember

```mach
pub fun remember(m: *Memo, prior: *Prior, uri: str, id: usize, ints: *i64, len: usize, cap: usize)
```

make `ints` the retained answer for `uri`, replacing `prior` when it is the
document's existing entry. when no slot can be had the array is freed and the
document keeps no answer, which the next delta request meets as a full reply

