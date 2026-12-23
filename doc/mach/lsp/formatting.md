[mach](../README.md) / [lsp](README.md) / **formatting**

# mach.lsp.formatting

document formatting: an open buffer in mach's one canonical layout

Syntax-only, like foldingRange: the buffer is formatted by the same
`fe.format.format_source` that `mach fmt` runs, so the editor and the command
never disagree on a layout. The answer is one edit replacing the whole buffer,
or none when the buffer is already canonical. A buffer that does not parse is
left as it is with no edits, since its parse diagnostics already say why.

Source: [`src/lsp/formatting.mach`](../../../src/lsp/formatting.mach)

Uses types from [`mach.lsp.request`](request.md).

| Functions | |
| :--- | :--- |
| [`formatting`](#formatting) | answer textDocument/formatting for an open document |

---

## Functions

### formatting

```mach
pub fun formatting(r: *mach.lsp.request.Request)
```

answer textDocument/formatting for an open document

| Parameter | |
| :--- | :--- |
| `r` | the request |

