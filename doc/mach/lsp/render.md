[mach](../README.md) / [lsp](README.md) / **render**

# mach.lsp.render

the LSP value emit layer: one spelling per protocol value

Every feature answers with the same handful of LSP shapes - a Range, a
Location, a TextEdit, a response envelope - and each one used to be spelled
wherever it was needed. That produced two problems worth naming.

The first is duplication: a Location was rendered by `location_json` for
definition, again inside `loc_len` to measure a references entry, and a third
time inside `put_loc` to write it. The second is the pattern that duplication
forced. A payload whose shape is data-dependent cannot be sized by summing
constants, so the emitters ran the whole traversal twice - once with the
output pointer nil to total lengths, once pointed at an exact allocation to
fill it - and the two passes had to agree exactly. When they did not, the
buffer was under-filled, `str_len` truncated the frame at the resulting NUL,
and the client saw a valid Content-Length over a body that stopped mid-token.
Silent, and shaped like a transport fault rather than a rendering one.

`json.Buf` removes the sizing pass, so these are all single-traversal
appenders. A failed allocation latches on the buffer and `json.buf_str`
answers nil, so a response is either complete or absent - never truncated.

Source: [`src/lsp/render.mach`](../../../src/lsp/render.mach)

Uses types from [`mach.base.source`](../base/source.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.lsp.json`](json.md), [`mach.lsp.positions`](positions.md).

| Functions | |
| :--- | :--- |
| [`symbol_kind`](#symbol_kind) | the LSP SymbolKind a declaration kind is reported as |
| [`range`](#range) | append an LSP Range |
| [`span_range`](#span_range) | append an LSP Range for a span of `t` |
| [`span_range_around`](#span_range_around) | as `span_range`, for a range that surrounds what it describes; see `positions.maps_around` |
| [`location`](#location) | append an LSP Location: a document URI and a range within it |
| [`text_edit`](#text_edit) | append an LSP TextEdit replacing `span` with `new_text` |
| [`result_begin`](#result_begin) | begin a successful JSON-RPC response, leaving `result` open for the caller |
| [`responses`](#responses) | how many responses have been emitted |
| [`note_response`](#note_response) | record that a response was emitted by a path that does not go through `send` |
| [`send`](#send) | close a response, frame and send it, then release the buffer and the id |
| [`reply_literal`](#reply_literal) | reply with a bare `result` value already spelled as JSON text |
| [`reply_null`](#reply_null) | reply `null`, the LSP "nothing here" answer for a positional request |
| [`reply_empty_array`](#reply_empty_array) | reply with an empty array |
| [`reply_error`](#reply_error) | reply with a JSON-RPC error |
| [`reply_empty_edit`](#reply_empty_edit) | reply with a WorkspaceEdit that changes nothing |

| Constants | |
| :--- | :--- |
| [`CONTENT_MODIFIED`](#constants) | LSP ContentModified: the document changed in a way that invalidates the result, and the client should ask again |
| [`REQUEST_FAILED`](#constants) | LSP RequestFailed: the request was valid, but what it asks cannot be done |

---

## Functions

### symbol_kind

```mach
pub fun symbol_kind(kind: mach.front.ast.decl.DeclKind) i64
```

the LSP SymbolKind a declaration kind is reported as

documentSymbol, workspace/symbol and the call hierarchy all name the same
declarations, and each had - or was about to have - its own copy of this table.
One spelling, so two features cannot disagree about what a `tag` is.

A `test` block is SymbolKind.Function: it is a callable body, and the call
hierarchy reports calls made from one.

| Parameter | |
| :--- | :--- |
| `kind` | the declaration kind |
| **returns** | the LSP SymbolKind |

### range

```mach
pub fun range(b: *mach.lsp.json.Buf, r: mach.lsp.positions.LspRange)
```

append an LSP Range

| Parameter | |
| :--- | :--- |
| `b` | output buffer |
| `r` | the range to emit |

### span_range

```mach
pub fun span_range(b: *mach.lsp.json.Buf, t: mach.lsp.positions.Text, span: mach.base.source.Span) bool
```

append an LSP Range for a span of `t`

Nothing is written when the span cannot be carried into the client's buffer
(#251), and the caller learns so. A caller that frames the range - a comma, an
enclosing object - asks `positions.maps` before writing the frame, so an
unmapped span never leaves half an element behind.

| Parameter | |
| :--- | :--- |
| `b` | output buffer |
| `t` | the text the span indexes |
| `span` | byte span to convert |
| **returns** | whether a range was written |

### span_range_around

```mach
pub fun span_range_around(b: *mach.lsp.json.Buf, t: mach.lsp.positions.Text, span: mach.base.source.Span) bool
```

as `span_range`, for a range that surrounds what it describes; see
`positions.maps_around`

### location

```mach
pub fun location(b: *mach.lsp.json.Buf, t: mach.lsp.positions.Text, uri: str, span: mach.base.source.Span) bool
```

append an LSP Location: a document URI and a range within it

| Parameter | |
| :--- | :--- |
| `b` | output buffer |
| `t` | the text backing the span |
| `uri` | document URI of `t` |
| `span` | byte span to report |
| **returns** | whether a location was written; nothing is when the span does not map |

### text_edit

```mach
pub fun text_edit(b: *mach.lsp.json.Buf, t: mach.lsp.positions.Text, span: mach.base.source.Span, new_text: str) bool
```

append an LSP TextEdit replacing `span` with `new_text`

| Parameter | |
| :--- | :--- |
| `b` | output buffer |
| `t` | the text backing the span |
| `span` | byte span to replace |
| `new_text` | replacement text, quoted and escaped here |
| **returns** | whether an edit was written; nothing is when the span does not map |

### result_begin

```mach
pub fun result_begin(b: *mach.lsp.json.Buf, id_raw: str)
```

begin a successful JSON-RPC response, leaving `result` open for the caller

`id_raw` is the request's id token, already spelled with its wire type.

| Parameter | |
| :--- | :--- |
| `b` | output buffer |
| `id_raw` | the request id token |

### responses

```mach
pub fun responses() u64
```

how many responses have been emitted

### note_response

```mach
pub fun note_response()
```

record that a response was emitted by a path that does not go through `send`

### send

```mach
pub fun send(b: *mach.lsp.json.Buf, alloc: *Allocator, id_raw: str)
```

close a response, frame and send it, then release the buffer and the id

A buffer that latched an allocation failure sends nothing rather than a
partial frame. The request is then unanswered, which the dispatcher detects
and backstops rather than leaving the client waiting.

| Parameter | |
| :--- | :--- |
| `b` | the buffer holding a complete response |
| `alloc` | allocator backing the buffer and the id |
| `id_raw` | the request id token, released here |

### reply_literal

```mach
pub fun reply_literal(alloc: *Allocator, id_raw: str, value: str)
```

reply with a bare `result` value already spelled as JSON text

| Parameter | |
| :--- | :--- |
| `alloc` | request allocator |
| `id_raw` | the request id token, consumed |
| `value` | the literal result text, e.g. `null` or `[]` |

### reply_null

```mach
pub fun reply_null(alloc: *Allocator, id_raw: str)
```

reply `null`, the LSP "nothing here" answer for a positional request

### reply_empty_array

```mach
pub fun reply_empty_array(alloc: *Allocator, id_raw: str)
```

reply with an empty array

### reply_error

```mach
pub fun reply_error(alloc: *Allocator, id_raw: str, code: i64, message: str)
```

reply with a JSON-RPC error

| Parameter | |
| :--- | :--- |
| `alloc` | request allocator |
| `id_raw` | the request id token, consumed |
| `code` | the error code |
| `message` | human-readable text, quoted here |

### reply_empty_edit

```mach
pub fun reply_empty_edit(alloc: *Allocator, id_raw: str)
```

reply with a WorkspaceEdit that changes nothing

An empty `changes` map rather than null: a rename that finds nothing to
rewrite has succeeded at renaming nothing, and null would read as an error.

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `CONTENT_MODIFIED` | `i64` | `-32801` | LSP ContentModified: the document changed in a way that invalidates the result, and the client should ask again |
| `REQUEST_FAILED` | `i64` | `-32803` | LSP RequestFailed: the request was valid, but what it asks cannot be done |

