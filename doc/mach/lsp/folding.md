[mach](../README.md) / [lsp](README.md) / **folding**

# mach.lsp.folding

folding ranges: the regions of a buffer an editor may collapse

Syntax-only, like documentSymbol: the buffer's own parse says where every
declaration body, doc comment block and run of imports begins and ends, and
nothing semantic is consulted. That is what lets it answer while the project's
manifest cannot load, and in the time a parse of one file takes while the
project snapshot is behind (#221).

A brace body folds from the line that opens it to the closing brace, with
`endCharacter` at the brace itself so a client that folds by character keeps
the brace in view. A doc comment folds as a `comment` and a run of `use` and
`fwd` lines as `imports`, so a client's fold-all-comments and fold-all-imports
commands find them. A multiline string folds as one region, wherever it sits.
A range that would hide no line is not reported.

Source: [`src/lsp/folding.mach`](../../../src/lsp/folding.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md).

| Functions | |
| :--- | :--- |
| [`folding_range`](#folding_range) | answer textDocument/foldingRange for an open document |

---

## Functions

### folding_range

```mach
pub fun folding_range(es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/foldingRange for an open document

| Parameter | |
| :--- | :--- |
| `es` | the standalone editor session |
| `alloc` | request allocator |
| `docs` | the open-document registry |
| `id` | the request id |
| `params` | the request params, holding `textDocument` |
| `uri` | the requested document |

