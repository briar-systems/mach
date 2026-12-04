[mach](../README.md) / [lsp](README.md) / **callhierarchy**

# mach.lsp.callhierarchy

call hierarchy: who calls this function, and what does it call

The three requests share one contract, and the whole feature turns on it: how a
CallHierarchyItem is addressed. `prepareCallHierarchy` is positional, but the
two follow-ups are not - they hand back an item the server itself minted, and
the server has to recover what it stood for. Two designs are available. One
keeps a server-side handle table keyed by an opaque `data` token, which then has
to be invalidated on every rebuild and leaks if a client abandons a tree. The
other re-derives the item from what the protocol already carries: `uri` plus
`selectionRange.start` is a position, and a position is exactly what the
ordinary cursor pivot consumes. This module takes the second. Nothing is
retained between requests, a moved declaration simply stops resolving, and the
hierarchy costs no lifetime rules.

That only works because an item's uri is usually a module the editor never
opened - one step out from the cursor is already someone else's file - so item
resolution goes through `analysis.analyze_uri`, which reaches the project's
module snapshot rather than the open-document store.

Calls through a `fun` value are the part worth stating plainly, because the
target is not statically known and the honest answers are not "omit". Outgoing
calls report every call expression in the body, in one of three shapes:

  - the callee resolves to a `fun` declaration: an item for that function.
  - the callee resolves to a binding of function type - a `val` / `var` / a
    parameter, possibly imported: an item for that binding's declaration,
    SymbolKind.Variable, carrying `detail` that says the target is not
    statically known. The call is reported; what it reaches is not claimed.
  - the callee resolves to no symbol at all - a `fun` held in a record field, an
    entry in a table of handlers, an immediately-called expression: an item
    anchored on the callee expression itself, in the caller's own file, with the
    same `detail`. Navigating it lands on the call, which is the only site that
    exists; drilling further finds nothing, which is the true answer.

What the callee is and where it is declared are decided separately. A buffer
analyzed outside a project resolves an imported name to a symbol whose module
was never loaded: the kind is known, the site is not, so the item keeps the
function kind and falls back to the call-site anchor rather than claiming the
target is unknown.

Incoming calls are the mirror and are deliberately narrower: they report call
sites whose callee resolves to this exact declaration. A call made through a
`fun` value that happens to hold this function is not attributed to it, because
which function a value holds is a runtime fact. Taking a function's address
(`indirect(helper, ...)`) is a reference, not a call, and `references` already
answers that question.

Source: [`src/lsp/callhierarchy.mach`](../../../src/lsp/callhierarchy.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`prepare`](#prepare) | answer textDocument/prepareCallHierarchy with the function under the cursor |
| [`incoming`](#incoming) | answer callHierarchy/incomingCalls with every call site naming the item's function, across every loaded module |
| [`outgoing`](#outgoing) | answer callHierarchy/outgoingCalls with every call the item's function makes |

---

## Functions

### prepare

```mach
pub fun prepare(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, req: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/prepareCallHierarchy with the function under the cursor

Only a `fun` declaration anchors a hierarchy. A cursor on a binding that holds a
function is not a function: its incoming calls would be calls to whatever it
currently holds, which is not a static fact, so it answers null rather than
minting an item that cannot be honoured.

### incoming

```mach
pub fun incoming(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, req: *json.value.Value, params: *json.value.Value)
```

answer callHierarchy/incomingCalls with every call site naming the item's
function, across every loaded module

The module walk is the one `references` makes, for the same reason: a caller in
another module resolves the callee to its own SymbolId, and only the canonical
(origin, decl) pair is shared across modules.

### outgoing

```mach
pub fun outgoing(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, req: *json.value.Value, params: *json.value.Value)
```

answer callHierarchy/outgoingCalls with every call the item's function makes

One module only: the body is where the calls are. Each call is reported whether
or not its target is statically known - see the module header for what the three
shapes mean.

