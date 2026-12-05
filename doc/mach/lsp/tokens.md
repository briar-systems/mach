[mach](../README.md) / [lsp](README.md) / **tokens**

# mach.lsp.tokens

semantic tokens: classifying from meaning rather than spelling

Mach is a language whose meaning is not visible in its syntax. An identifier
may be a type, a function, a module alias, a parameter, a field, or a comptime
value, and nothing about how it is written says which. A regex highlighter
cannot tell them apart; the resolved side tables can, and that is the whole
reason this feature is worth more here than in a language where `Foo` is
obviously a type because it is capitalised.

The wire format is a flat array of five-integer groups, each relative to the
previous token, which makes two properties load-bearing: the tokens must be
sorted by position, and they must not overlap. Both are enforced here after
collection rather than assumed of the walks, because the walks visit decls,
expressions, types, and import paths independently and in no particular order.

A `full` answer is kept per open document so the next request can be a
`full/delta`: the same array is computed again and only the span that changed
is sent (#359). The retained state is released when the document closes, when
a fresh `full` replaces it, or when an answer carries no result id.

Source: [`src/lsp/tokens.mach`](../../../src/lsp/tokens.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Type | | |
| :--- | :--- | :--- |
| [`Memo`](#memo) | `rec` | every retained prior answer, at most one per open document |

| On `Memo` | |
| :--- | :--- |
| [`memo_init`](#memo_init) | an empty memo over `alloc` |
| [`memo_dnit`](#memo_dnit) | release every retained answer and the slot array |
| [`forget`](#forget) | drop the retained answer for `uri`, if any |
| [`semantic_tokens`](#semantic_tokens) | answer textDocument/semanticTokens/full, and remember the answer under the result id it carries |
| [`semantic_tokens_delta`](#semantic_tokens_delta) | answer textDocument/semanticTokens/full/delta: the edits that turn the answer `previousResultId` names into the current one, or a full answer when that id is not the one held for the document |

| Functions | |
| :--- | :--- |
| [`semantic_tokens_range`](#semantic_tokens_range) | answer textDocument/semanticTokens/range: the tokens of `full` that touch the requested range, and no others |

| Constants | |
| :--- | :--- |
| [`TOKEN_TYPES`](#constants) | the legend, in the order the client is told about it at initialize |
| [`TOKEN_MODIFIERS`](#constants) | |

---

## Memo

```mach
pub rec Memo {
    alloc:   *Allocator;
    entries: *Prior;
    len:     usize;
    next_id: usize;
}
```

every retained prior answer, at most one per open document

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*Allocator` | allocator for the slot array, URIs and integer arrays |
| `entries` | `*Prior` | slot array |
| `len` | `usize` | slots in `entries` |
| `next_id` | `usize` | the next result id to hand out; ids are never reused in a session, so a client holding an old one is told so by a full answer |

### memo_init

```mach
pub fun memo_init(alloc: *Allocator) Memo
```

an empty memo over `alloc`

### memo_dnit

```mach
pub fun memo_dnit(m: *Memo)
```

release every retained answer and the slot array

### forget

```mach
pub fun forget(m: *Memo, uri: str)
```

drop the retained answer for `uri`, if any. called when the document closes

### semantic_tokens

```mach
pub fun semantic_tokens(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator,
    docs: *mach.lsp.documents.Store, memo: *Memo, req_id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/semanticTokens/full, and remember the answer under the
result id it carries

### semantic_tokens_delta

```mach
pub fun semantic_tokens_delta(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator,
    docs: *mach.lsp.documents.Store, memo: *Memo, req_id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/semanticTokens/full/delta: the edits that turn the answer
`previousResultId` names into the current one, or a full answer when that id
is not the one held for the document

## Functions

### semantic_tokens_range

```mach
pub fun semantic_tokens_range(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator,
    docs: *mach.lsp.documents.Store, req_id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/semanticTokens/range: the tokens of `full` that touch the
requested range, and no others. a range answer is never remembered

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TOKEN_TYPES` | `str` | `"\"namespace\",\"type\",\"function\",\"variable\",\"parameter\",\"property\",\"typeParameter\",\"string\""` | the legend, in the order the client is told about it at initialize |
| `TOKEN_MODIFIERS` | `str` | `"\"declaration\",\"readonly\",\"defaultLibrary\""` |  |

