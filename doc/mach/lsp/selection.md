[mach](../README.md) / [lsp](README.md) / **selection**

# mach.lsp.selection

selection ranges: expanding a cursor outward through the syntax around it

Syntax-only, like documentSymbol and foldingRange: the chain a cursor expands
through is a fact about the buffer's parse alone (#222). The parse is a tree,
so every node span that holds the cursor is nested in every longer one, and
the chain is those spans ordered from the longest down. Nothing has to walk
parent links: the node tables are scanned once each for spans holding the
cursor, the hits are sorted by length, and equal spans (a statement made of
one expression) collapse to one step. The chain is then held to strict
nesting on the way out, so a client never sees a step that does not contain
the one before it.

The steps are the names first (an identifier, a member or field name, a
declared name), then expressions and types, statements, and the declaration.
A cursor at the end of a word still selects the word: containment here is
inclusive of a span's end, where the cursor sits after the last character.

Source: [`src/lsp/selection.mach`](../../../src/lsp/selection.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md).

| Functions | |
| :--- | :--- |
| [`selection_range`](#selection_range) | answer textDocument/selectionRange: one chain per requested position, in the order the positions were given |

---

## Functions

### selection_range

```mach
pub fun selection_range(es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/selectionRange: one chain per requested position, in
the order the positions were given

| Parameter | |
| :--- | :--- |
| `es` | the standalone editor session |
| `alloc` | request allocator |
| `docs` | the open-document registry |
| `id` | the request id |
| `params` | the request params, holding `textDocument` and `positions` |
| `uri` | the requested document |

