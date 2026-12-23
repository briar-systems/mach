[mach](../README.md) / [lsp](README.md) / **signature**

# mach.lsp.signature

parameter hints for the call being written

This is the one feature that runs almost exclusively over source that does not
parse. It fires the moment `(` is typed and again after every comma, when the
argument list is by definition incomplete, so the enclosing call cannot be
located by walking the Ast for a call node - there may not be one yet.

The call is found by walking the buffer's tokens back from the cursor to the
innermost unclosed `(` that follows a callee, so the text of a comment or a
literal never opens or closes anything. The callee resolves through the ordinary
symbol pivot, and commas at that nesting depth give the active parameter.

Source: [`src/lsp/signature.mach`](../../../src/lsp/signature.mach)

Uses types from [`mach.lsp.request`](request.md).

| Functions | |
| :--- | :--- |
| [`signature_help`](#signature_help) | answer textDocument/signatureHelp for the call surrounding the cursor |

---

## Functions

### signature_help

```mach
pub fun signature_help(r: *mach.lsp.request.Request)
```

answer textDocument/signatureHelp for the call surrounding the cursor

