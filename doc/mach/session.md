[mach](README.md) / **session**

# mach.session

the compiler session: the state one process keeps across its builds

a session owns the stores the phases read and write, which it hands them as one `Stores`
(mach.session.stores), and beside them the driver's own state, which no phase is handed: the
diagnostics, the query database, the open buffers and what is retained between builds. each is
worked by its own module. a session loads a file's text as an input of the query database, and
expires every view borrowed from it when an input changes.

Source: [`src/session.mach`](../../src/session.mach)

Uses types from [`mach.base.diagnostic`](base/diagnostic.md), [`mach.base.fail`](base/fail.md), [`mach.base.intern`](base/intern.md), [`mach.base.source`](base/source.md), [`mach.base.source.provider.overlay`](base/source/provider/overlay.md), [`mach.session.query`](session/query.md), [`mach.session.retention`](session/retention.md), [`mach.session.stores`](session/stores.md).

| Type | | |
| :--- | :--- | :--- |
| [`Session`](#session) | `rec` | the compiler's state across builds: the stores the phases read and write, and the driver's own |

| Functions | |
| :--- | :--- |
| [`is_threaded`](#is_threaded) | whether threads may do the session's work: its owner named a backing allocator and spans any of them may draw from |
| [`init`](#init) | a session holding its own source map |
| [`init_in`](#init_in) | a session whose texts go to `sources`, a map that outlives it, so a location it hands out still names its file once the session is released |
| [`init_over`](#init_over) | a session whose names are layered over `base` and whose texts go to `sources`: every id `base` has issued names the same string here and every file of `sources` the same text, so what was planned in another session, its manifests and its cells, is read and located here as it was planned |
| [`dnit`](#dnit) | release a session and everything it owns; a nil session holds nothing |
| [`expire_views`](#expire_views) | a change to the session's inputs or module identities expires every view borrowed from it |
| [`reset_type_projection`](#reset_type_projection) | drop the type store's field projections so they are rebuilt, expiring every borrowed view |
| [`next_parse_incarnation`](#next_parse_incarnation) | the next number naming one parse of a source, counting up from 1 |
| [`load_source`](#load_source) | load a file's text into the source map and set it as the file's input in the query database a text that differs from the one already loaded expires every borrowed view |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FILE_TEXT` | `mach.session.query.Kind` | `query.Kind{...}` | a file's text as the session loaded it, keyed by the file's index |

## Types

### Session

```mach
pub rec Session {
    view_generation: u64;
    alloc:           *std.allocator.Allocator;
    build_alloc:     *std.allocator.Allocator;
    backing:         *std.allocator.Allocator;
    spans:           *std.allocator.heap.Pool;
    stores:          mach.session.stores.Stores;
    owns_sources:    bool;
    diags:           mach.base.diagnostic.DiagnosticStore;
    queries:         mach.session.query.QueryDb;
    parse_sequence:  u64;
    overlays:        mach.base.source.provider.overlay.Store;
    retention:       mach.session.retention.Retention;
    environ:         std.system.os.Environment;
}
```

the compiler's state across builds: the stores the phases read and write, and the driver's own

| Field | Type | |
| :--- | :--- | :--- |
| `view_generation` | `u64` | counts the changes that expired every view borrowed from the session |
| `alloc` | `*std.allocator.Allocator` | owns what the session holds |
| `build_alloc` | `*std.allocator.Allocator` | what a build's project allocates from |
| `backing` | `*std.allocator.Allocator` | the freeing allocator scratch work draws from and returns to: it outlives the session and is shared by its codegen workers, so it is safe across threads. `alloc` unless the session's owner names its root |
| `spans` | `*std.allocator.heap.Pool` | the spans a module's own heap draws from and gives back to, which the session's owner names, with `backing`, for a session that compiles, nil for one that never does (see `is_threaded`) |
| `stores` | `mach.session.stores.Stores` | what a phase is handed of the session. the session owns each store, except the texts of a map it shares with the other sessions of an invocation, which outlives them |
| `owns_sources` | `bool` | `stores.sources` is the session's own |
| `diags` | `mach.base.diagnostic.DiagnosticStore` | what the phases report outside a query |
| `queries` | `mach.session.query.QueryDb` | the query database, the driver's alone |
| `parse_sequence` | `u64` | the last number given to a parse of a source |
| `overlays` | `mach.base.source.provider.overlay.Store` | the open buffers' texts, standing in for their files |
| `retention` | `mach.session.retention.Retention` | which modules the session keeps products for between builds |
| `environ` | `std.system.os.Environment` | the environment the processes the session starts inherit: the process's own unless the session's owner names another |

## Functions

### is_threaded

```mach
pub fun is_threaded(s: *Session) bool
```

whether threads may do the session's work: its owner named a backing allocator and spans any of them may
draw from. the work of any other session stays on the thread that owns it, as the editor's does

| Parameter | |
| :--- | :--- |
| `s` | the session |
| **returns** | true once its owner named both |

### init

```mach
pub fun init(alloc: *std.allocator.Allocator) res[Session, mach.base.fail.Fail]
```

a session holding its own source map

### init_in

```mach
pub fun init_in(alloc: *std.allocator.Allocator, sources: *mach.base.source.SourceMap) res[Session, mach.base.fail.Fail]
```

a session whose texts go to `sources`, a map that outlives it, so a location it hands out
still names its file once the session is released

### init_over

```mach
pub fun init_over(alloc: *std.allocator.Allocator, base: *mach.base.intern.Interner, sources: *mach.base.source.SourceMap) res[Session, mach.base.fail.Fail]
```

a session whose names are layered over `base` and whose texts go to `sources`: every id
`base` has issued names the same string here and every file of `sources` the same text, so
what was planned in another session, its manifests and its cells, is read and located here as
it was planned. `base` and `sources` outlive the session, and `base` takes no new names while
it lives

### dnit

```mach
pub fun dnit(s: *Session)
```

release a session and everything it owns; a nil session holds nothing

### expire_views

```mach
pub fun expire_views(s: *Session)
```

a change to the session's inputs or module identities expires every view borrowed from it. exhaustion
permanently refuses new borrowed views while teardown remains infallible

### reset_type_projection

```mach
pub fun reset_type_projection(s: *Session) err[mach.base.fail.Fail]
```

drop the type store's field projections so they are rebuilt, expiring every borrowed view

| Parameter | |
| :--- | :--- |
| `s` | the session whose type store is reset |
| **returns** | ok, or a failure when a query operation is active or query products are still borrowed |

### next_parse_incarnation

```mach
pub fun next_parse_incarnation(s: *Session) res[u64, mach.base.fail.Fail]
```

the next number naming one parse of a source, counting up from 1

| Parameter | |
| :--- | :--- |
| `s` | the session that issues the number |
| **returns** | the new number, or a failure once the counter is exhausted |

### load_source

```mach
pub fun load_source(s: *Session, path: str, text: str) res[mach.base.source.FileId, mach.base.fail.Fail]
```

load a file's text into the source map and set it as the file's input in the query database
a text that differs from the one already loaded expires every borrowed view

| Parameter | |
| :--- | :--- |
| `s` | the session to load into |
| `path` | the file's path, cleaned before it keys the source map |
| `text` | the file's text, which the query database copies as the input |
| **returns** | the file's id, or a failure when the path cannot be cleaned, the text is longer than 0xFFFFFFFF bytes, or the source map or query database refuses it |

