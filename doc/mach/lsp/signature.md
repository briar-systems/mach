[mach](../README.md) / [lsp](README.md) / **signature**

# mach.lsp.signature

parameter hints for the call being written

This is the one feature that runs almost exclusively over source that does not
parse. It fires the moment `(` is typed and again after every comma, when the
argument list is by definition incomplete, so the enclosing call cannot be
located by walking the Ast for a call node - there may not be one yet.

The call is found by scanning the text backwards from the cursor for the
innermost unclosed `(`, tracking nesting and skipping string and character
literals so a paren inside `"f("` does not open a call. The identifier before
that paren is the callee, and it resolves through the ordinary symbol pivot;
commas at that same nesting depth give the active parameter.

Source: [`src/lsp/signature.mach`](../../../src/lsp/signature.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`signature_help`](#signature_help) | answer textDocument/signatureHelp for the call surrounding the cursor |

---

## Functions

### signature_help

```mach
pub fun signature_help(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator,
    docs: *mach.lsp.documents.Store, req_id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/signatureHelp for the call surrounding the cursor

