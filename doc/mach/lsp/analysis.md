[mach](../README.md) / [lsp](README.md) / **analysis**

# mach.lsp.analysis

resolving a positional request to the document view that answers it

Every feature that pivots on a cursor needs the same two things first: the
compiler-owned analysis of the document the request names, and the byte offset
its (line, character) position denotes. Both are shared here so a new feature
binds to one contract rather than reaching into another feature's internals.

A document inside a project resolves through its root's retained snapshot, and one
outside any project falls back to the single-buffer editor API, where cross
module references are unresolved by construction. Callers that need project
scope test `root` for nil rather than assuming it.

Source: [`src/lsp/analysis.mach`](../../../src/lsp/analysis.mach)

Uses types from [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.compile`](../compile.md), [`mach.editor`](../editor.md), [`mach.front.ast`](../front/ast.md), [`mach.front.resolve`](../front/resolve.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.positions`](positions.md), [`mach.lsp.project`](project.md), [`mach.session.module`](../session/module.md).

| Type | | |
| :--- | :--- | :--- |
| [`Analyzed`](#analyzed) | `rec` | one document's analysis, as a request sees it |
| [`Cursor`](#cursor) | `tag` | what a request that needs a current snapshot found at its cursor |

| Functions | |
| :--- | :--- |
| [`analyze`](#analyze) | resolve `uri` to its current analysis |
| [`analyze_uri`](#analyze_uri) | resolve `uri` to its current analysis whether or not the document is open |
| [`standalone`](#standalone) | run the standalone frontend on one open buffer up to `phase` |
| [`syntax_tree`](#syntax_tree) | the parsed tree for an open document, or nil when it cannot be parsed |
| [`syntax_of`](#syntax_of) | the syntax-only view of an open document: its parse and its text, nothing semantic |
| [`locate`](#locate) | analyze the requested document and convert its cursor position to a byte offset, or none when the document is unknown, unanalyzable, or the position falls outside it |
| [`locate_current`](#locate_current) | as `locate`, for a request that must not answer from a root that is behind its buffers: a reference list or a rename is wrong, not merely approximate, when built from earlier text |
| [`offset_of`](#offset_of) | the byte offset denoted by a request's `position`, or none when it is absent or outside the file |
| [`request_range`](#request_range) | the byte offsets denoted by a request's `range`, a filter over the document rather than a cursor: a bound inside an edit window widens to the window's edge (`positions.bound_at`), so a visible range that spans an edit still covers what the analysis can say on either side of it |

---

## Types

### Analyzed

```mach
pub rec Analyzed {
    interner: *mach.base.intern.Interner;
    text:     mach.lsp.positions.Text;
    sr:       *mach.front.sema.product.SemaResult;
    a:        *mach.front.ast.Ast;
    rr:       *mach.front.resolve.ResolveResult;
    own:      mach.session.module.StableModuleId;
    own_fid:  mach.base.source.FileId;
    root:     *mach.lsp.project.Root;
    stale:    bool;
    current:  bool;
}
```

one document's analysis, as a request sees it

| Field | Type | |
| :--- | :--- | :--- |
| `interner` | `*mach.base.intern.Interner` | interner the symbol names resolve against |
| `text` | `mach.lsp.positions.Text` | source file backing every span, paired with its length |
| `sr` | `*mach.front.sema.product.SemaResult` | semantic result, or nil when the document has none |
| `a` | `*mach.front.ast.Ast` | parsed Ast |
| `rr` | `*mach.front.resolve.ResolveResult` | resolve side tables |
| `own` | `mach.session.module.StableModuleId` | the identity the document's own symbols carry as their origin |
| `own_fid` | `mach.base.source.FileId` | the document's own source file id |
| `root` | `*mach.lsp.project.Root` | the project root that governs it, or nil for a standalone buffer |
| `stale` | `bool` | the snapshot predates this document's text, and `text` maps between them |
| `current` | `bool` | the root's snapshot covers every buffer it mirrors, or there is no root |

### Cursor

```mach
pub tag Cursor: u8 {
    nothing;
    refused: str;
    at:      usize;
}
```

what a request that needs a current snapshot found at its cursor

| Case | Payload | |
| :--- | :--- | :--- |
| `nothing` |  | no place in an analyzed document, so its answer is the empty one |
| `refused` | `str` | there is no current snapshot to answer from and none is on its way. the payload says why, borrowed from the workspace until the next message |
| `at` | `usize` | the cursor's byte offset |

## Functions

### analyze

```mach
pub fun analyze(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, docs: *mach.lsp.documents.Store, uri: str, out: *Analyzed) bool
```

resolve `uri` to its current analysis

Prefers the project snapshot, which is what makes cross-module references
resolvable, and falls back to the isolated editor analysis only for a document
that belongs to no project, never as a way to paper over a failed load. A
snapshot behind the document's text is still the answer, read through the
mapping `project.document_view` attaches. A caller that cannot answer
from earlier semantics uses `locate_current`.

| Parameter | |
| :--- | :--- |
| `ws` | the workspace |
| `es` | the standalone editor session |
| `docs` | the open-document registry |
| `uri` | the requested document |
| `out` | receives the analysis on success |
| **returns** | true when the document could be analyzed |

### analyze_uri

```mach
pub fun analyze_uri(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, docs: *mach.lsp.documents.Store, uri: str, out: *Analyzed) bool
```

resolve `uri` to its current analysis whether or not the document is open

Every positional request names a buffer the editor has open, so `analyze` is
written against the document store. A call-hierarchy item is not positional: it
names a declaration the server itself reported, and that declaration usually
lives in a module the editor has never opened. Resolving such an item through
the store would stop the hierarchy at the first unopened file - which is the
common case one step out from the cursor.

An open document still wins, because its buffer carries unsaved edits that the
project's module snapshot does not. A uri outside any loaded root has no
analysis here. There is no standalone fallback, because an item is only ever
minted from a project in the first place.

| Parameter | |
| :--- | :--- |
| `ws` | the workspace |
| `es` | the standalone editor session |
| `docs` | the open-document registry |
| `uri` | the document to analyze |
| `out` | receives the analysis on success |
| **returns** | true when the document could be analyzed |

### standalone

```mach
pub fun standalone(es: *mach.editor.EditorSession, fid: mach.base.source.FileId, phase: mach.compile.FrontendPhase, out: *Analyzed) bool
```

run the standalone frontend on one open buffer up to `phase`

The envelope `editor.analyze` returns owns copies of the diagnostics and
sources. The raw products it exposes are the buffer's own and stay valid until
the next editor operation. A request never interleaves one, so the envelope is
released here and the products are borrowed for the rest of the request.

| Parameter | |
| :--- | :--- |
| `es` | the standalone editor session |
| `fid` | the open buffer |
| `phase` | compile.FRONTEND_PARSE, compile.FRONTEND_RESOLVE or compile.FRONTEND_SEMA |
| `out` | receives `a`, `rr` and `sr`, a product the phase did not reach nil, and `own`, nil for a parse |
| **returns** | true when the frontend ran, though the products may still be nil on a rejected phase |

### syntax_tree

```mach
pub fun syntax_tree(es: *mach.editor.EditorSession, doc: *mach.lsp.documents.Document) *mach.front.ast.Ast
```

the parsed tree for an open document, or nil when it cannot be parsed

| Parameter | |
| :--- | :--- |
| `es` | the standalone editor session |
| `doc` | the open document |

### syntax_of

```mach
pub fun syntax_of(es: *mach.editor.EditorSession, doc: *mach.lsp.documents.Document, out: *Analyzed) bool
```

the syntax-only view of an open document: its parse and its text, nothing
semantic

A feature that needs only the shape of the buffer (documentSymbol, folding)
answers from the buffer's own parse and never waits on, or pays for, a
project snapshot. That is what makes it answer while a project's manifest
cannot load, and in milliseconds while the snapshot is behind. `rr` and `sr`
are nil by construction, and `text` is the buffer itself, so nothing maps.

| Parameter | |
| :--- | :--- |
| `es` | the standalone editor session |
| `doc` | the open document |
| `out` | receives the view on success |
| **returns** | true when the document parsed |

### locate

```mach
pub fun locate(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, docs: *mach.lsp.documents.Store,
    params: *json.value.Value, uri: str, out: *Analyzed) opt[usize]
```

analyze the requested document and convert its cursor position to a byte
offset, or none when the document is unknown, unanalyzable, or the position
falls outside it

| Parameter | |
| :--- | :--- |
| `ws` | the workspace |
| `es` | the standalone editor session |
| `docs` | the open-document registry |
| `params` | the request's params object, holding `position` |
| `uri` | the requested document |
| `out` | receives the analysis on success |
| **returns** | the cursor's byte offset, or none |

### locate_current

```mach
pub fun locate_current(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, docs: *mach.lsp.documents.Store,
    params: *json.value.Value, uri: str, out: *Analyzed) Cursor
```

as `locate`, for a request that must not answer from a root that is behind
its buffers: a reference list or a rename is wrong, not merely approximate,
when built from earlier text. the server holds such a request while a rebuild
is on its way, so reaching here behind means no rebuild will arrive, and an
empty answer would read as one that found nothing

### offset_of

```mach
pub fun offset_of(params: *json.value.Value, t: mach.lsp.positions.Text) opt[usize]
```

the byte offset denoted by a request's `position`, or none when it is absent
or outside the file

| Parameter | |
| :--- | :--- |
| `params` | the request's params object |
| `t` | the file the position indexes, paired with its length |
| **returns** | the byte offset, or none |

### request_range

```mach
pub fun request_range(params: *json.value.Value, t: mach.lsp.positions.Text, lo: *usize, hi: *usize) bool
```

the byte offsets denoted by a request's `range`, a filter over the document
rather than a cursor: a bound inside an edit window widens to the window's
edge (`positions.bound_at`), so a visible range that spans an edit still
covers what the analysis can say on either side of it. `lo` and `hi` are
left as the caller set them when the range is absent or does not map

| Parameter | |
| :--- | :--- |
| `params` | the request's params object |
| `t` | the file the range indexes, paired with its length |
| `lo` | receives the start offset |
| `hi` | receives the end offset, never below `lo` |
| **returns** | whether a range was read |

