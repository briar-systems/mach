[mach](../README.md) / [lsp](README.md) / **server**

# mach.lsp.server

top-level server state, lifecycle, message loop, and dispatch

owns the long-lived state of one server process: the lifecycle status, the
allocator, the compiler `session.Session` (SourceMap + DiagList), the
`editor.EditorSession` (per-buffer analysis), and the document registry that
binds LSP URIs to editor buffers. `run` reads framed messages until exit.
`dispatch` routes each by the row of `METHODS` naming its method. it handles the
lifecycle (initialize, shutdown, exit), document synchronization (didOpen,
didChange, didClose, didSave), workspace configuration and watched-file
notifications, and the language-feature requests: hover, definition,
typeDefinition, references, rename, prepareRename, documentSymbol, completion,
foldingRange, formatting, selectionRange, documentHighlight, signatureHelp,
inlayHint, semanticTokens (full, range, full/delta), codeAction, call hierarchy
(prepare, incoming, outgoing) and workspace/symbol. any other request is
answered with a `method not found` error.

Source: [`src/lsp/server.mach`](../../../src/lsp/server.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.jobs`](jobs.md), [`mach.lsp.json`](json.md), [`mach.lsp.memo`](memo.md), [`mach.lsp.parked`](parked.md), [`mach.lsp.project`](project.md), [`mach.session`](../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Server`](#server) | `rec` | the long-lived server state |

| Functions | |
| :--- | :--- |
| [`init`](#init) | build a server over the given allocator |
| [`dnit`](#dnit) | tear down the server's owned state |
| [`run`](#run) | read framed messages until input ends, handing each to the analysis thread |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `STATUS_UNINITIALIZED` | `u8` | `0` | lifecycle statuses: `initialize` has not arrived |
| `STATUS_RUNNING` | `u8` | `1` | requests are served |
| `STATUS_SHUTTING_DOWN` | `u8` | `2` | `shutdown` was answered, and only `exit` is served |
| `STATUS_EXITED` | `u8` | `3` | `exit` arrived, and the loop ends |

## Types

### Server

```mach
pub rec Server {
    status:         u8;
    exit_code:      i64;
    alloc:          *Allocator;
    s:              mach.session.Session;
    es:             mach.editor.EditorSession;
    docs:           mach.lsp.documents.Store;
    token_memo:     mach.lsp.memo.Memo;
    ws:             mach.lsp.project.Workspace;
    rd:             mach.lsp.json.Reader;
    q:              mach.lsp.jobs.Queue;
    cancels:        mach.lsp.jobs.Cancels;
    rd_client:      mach.lsp.json.Reader;
    stop:           i64;
    deferred:       bool;
    hover_markdown: bool;
    watch_dynamic:  bool;
    watch_state:    u8;
    held:           mach.lsp.parked.Queue;
    holding:        bool;
    body:           str;
    body_len:       usize;
    refresh_tokens: bool;
    refresh_hints:  bool;
    served_stale:   bool;
    refresh_seq:    u64;
}
```

the long-lived server state

| Field | Type | |
| :--- | :--- | :--- |
| `status` | `u8` | current lifecycle phase |
| `exit_code` | `i64` | process exit code to return from `run` |
| `alloc` | `*Allocator` | allocator backing all server-owned memory |
| `s` | `mach.session.Session` | compiler session (SourceMap + DiagList) |
| `es` | `mach.editor.EditorSession` | editor session over `s` (per-buffer analysis) |
| `docs` | `mach.lsp.documents.Store` | URI -> editor buffer registry |
| `token_memo` | `mach.lsp.memo.Memo` | semantic token answers kept for delta requests |
| `ws` | `mach.lsp.project.Workspace` | per-root project graphs backing cross-module analysis |
| `rd` | `mach.lsp.json.Reader` | per-message JSON parse arena, owned by the analysis thread |
| `q` | `mach.lsp.jobs.Queue` | message queue feeding the analysis thread |
| `cancels` | `mach.lsp.jobs.Cancels` | ids the client has withdrawn, written by the reading thread |
| `rd_client` | `mach.lsp.json.Reader` | the READING thread's parse arena, private to it |
| `stop` | `i64` | set once the reading thread should stop. read atomically |
| `deferred` | `bool` | a document changed but its analysis was postponed behind newer input, and must run once the queue drains |
| `hover_markdown` | `bool` | whether the client renders markdown hover content |
| `watch_dynamic` | `bool` | whether the client supports dynamic file-watch registration (`workspace/didChangeWatchedFiles`), advertised at initialize |
| `watch_state` | `u8` | whether that registration is pending, active or not used |
| `held` | `mach.lsp.parked.Queue` | requests waiting for a snapshot that has caught up |
| `holding` | `bool` | the message being handled was held rather than answered |
| `body` | `str` | the text of the message being handled, for holding it |
| `body_len` | `usize` | byte length of `body` |
| `refresh_tokens` | `bool` | the client re-requests semantic tokens when asked |
| `refresh_hints` | `bool` | the client re-requests inlay hints when asked |
| `served_stale` | `bool` | an answer came from a snapshot behind its buffer since the last swap, so the client is asked to refresh after the next |
| `refresh_seq` | `u64` | ids for the refresh requests the server sends |

## Functions

### init

```mach
pub fun init(srv: *Server, alloc: *Allocator) bool
```

build a server over the given allocator

| Parameter | |
| :--- | :--- |
| `srv` | server to initialize |
| `alloc` | allocator backing all server-owned memory. must outlive the server |
| **returns** | true on success, false when the compiler session fails to initialize |

### dnit

```mach
pub fun dnit(srv: *Server)
```

tear down the server's owned state

| Parameter | |
| :--- | :--- |
| `srv` | server to tear down |

### run

```mach
pub fun run(srv: *Server) i64
```

read framed messages until input ends, handing each to the analysis thread

This thread owns stdin and nothing else. Every message - parsing included -
is handled on the worker, so the compiler's state has exactly one owner and
needs no locking, and a cold analysis cannot stop the server from reading the
cancellation, edit, or shutdown that follows it.

The worker decides the exit code, so the read loop drains the queue before
reading it: an EOF arriving while `shutdown` is still queued must not be
mistaken for input closing before shutdown.

A message that cannot be queued ends the loop, and the process exits with
`supervisor.EXIT_WORKER_STARVED`.

| Parameter | |
| :--- | :--- |
| `srv` | the server to drive |
| **returns** | the process exit code |

