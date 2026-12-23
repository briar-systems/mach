[mach](../README.md) / [lsp](README.md) / **diagnostics**

# mach.lsp.diagnostics

run the editor diagnostics slice and publish LSP diagnostics

the diagnostics vertical slice end-to-end: read a document's analysis from its
project's snapshot, or from `editor.analyze` for the buffer alone, translate every
reported `diagnostic.Diagnostic` into an LSP `Diagnostic` - mapping its byte `span`
through `positions.range_of` to a 0-based UTF-16 range and its severity
to the LSP scale - and emit a `textDocument/publishDiagnostics` notification.
clearing is the same notification with an empty array.

Source: [`src/lsp/diagnostics.mach`](../../../src/lsp/diagnostics.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`publish`](#publish) | publish compiler-owned diagnostics for a document's exact snapshot, falling back to the editor's analysis of the file alone outside a project; a document under a manifest that failed to load shows the refusal and its own parse, never a fallback analysis that knows nothing of the project |
| [`clear`](#clear) | publish an unversioned empty diagnostics array for `uri` on close; omitting a version prevents the client from rejecting the final clear as an older snapshot |

---

## Functions

### publish

```mach
pub fun publish(w: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, d: *mach.lsp.documents.Document)
```

publish compiler-owned diagnostics for a document's exact snapshot, falling
back to the editor's analysis of the file alone outside a project; a document under a
manifest that failed to load shows the refusal and its own parse, never a
fallback analysis that knows nothing of the project

The analysis is DRIVEN here rather than merely read. Publishing whatever
snapshot a previous request left behind would open a file with a type error
clean until some unrelated hover or definition request built the project, and
go quiet again when that snapshot was invalidated. Diagnostics are the one output that must not depend
on what the user asked for, so they own the pipeline: `document_view` loads
or refreshes the root, and the result is parse, resolve, and sema at the same
fidelity `mach build` reports.

While the root rebuilds, the snapshot describes earlier text. What the
buffer can say about itself - its parse - is current and always wins: a buffer
with syntax errors shows exactly those. A buffer that parses cleanly keeps the
snapshot's semantic diagnostics, carried into its current text, when the
snapshot parsed this module cleanly too, so everything it reports for the file
came from resolve and sema; one that touches the edited window is dropped,
since the edit may be what fixed it. When the snapshot could not parse the
module, its diagnostics describe text that is gone, and nothing is shown until
the rebuild lands.

`project.refresh_inputs` makes this a revision check once the snapshot is
current, so republishing every open document after a change costs one
comparison per document rather than one analysis.

| Parameter | |
| :--- | :--- |
| `w` | project workspace |
| `es` | standalone editor fallback |
| `alloc` | message allocator |
| `d` | live document and version |

### clear

```mach
pub fun clear(alloc: *Allocator, uri: str)
```

publish an unversioned empty diagnostics array for `uri` on close; omitting a
version prevents the client from rejecting the final clear as an older snapshot

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for the message buffer |
| `uri` | document URI to clear |

