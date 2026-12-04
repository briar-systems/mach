[mach](../README.md) / [lsp](README.md) / **hints**

# mach.lsp.hints

inlay hints: naming the arguments at a call site

The usual first use of inlay hints - showing the inferred type of a binding
that does not state one - does not apply to Mach: a binding REQUIRES an
explicit type annotation, so `val x = f();` is a parse error, not an inference
site. There is no inferred binding type to reveal.

What is genuinely opaque here is a call's arguments. `take(b, 3, true)` says
nothing about what those three values mean, and the parameter names that would
say it live in the callee's declaration. So the hints are parameter names,
rendered before each argument.

A literal argument is the case worth labelling. An argument that is already a
plain identifier usually names itself - `send(buf, count)` against parameters
`buf, count` is noise - so a hint whose name matches the argument's own
spelling is suppressed.

Hints are requested on every scroll, so this reads the snapshot and never
drives a rebuild.

Source: [`src/lsp/hints.mach`](../../../src/lsp/hints.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`inlay_hints`](#inlay_hints) | answer textDocument/inlayHint for the requested range |

---

## Functions

### inlay_hints

```mach
pub fun inlay_hints(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator,
    docs: *mach.lsp.documents.Store, req_id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/inlayHint for the requested range

