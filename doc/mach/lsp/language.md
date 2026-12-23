[mach](../README.md) / [lsp](README.md) / **language**

# mach.lsp.language

the rich language-feature request handlers

hover, definition, type definition, documentHighlight, documentSymbol and
completion, with the field a cursor stands on, which
`uses` shares. semantic requests read the document's exact compiler-owned
ModuleEntry from a retained project snapshot, pivot the cursor position to a
byte offset, join it against the resolve side tables through `features`, and
shape the LSP result with `json`. documentSymbol stays on the syntax-only
editor parse path. references and rename live in `uses`, and lifecycle and
dispatch stay in `server`.

cross-module scope: the buffer is resolved with a populated dependency set, so
a symbol imported through a `use` binds to its declaration in a dependency Ast.
definition / hover resolve that declaration through `project`'s symbol -> Ast /
SourceFile / URI mapping, pointing at the defining module's file on disk
(`project.site_of`). completion offers the file's module-level names, `use`
aliases, and the primitive types (see `features.completion_candidate`).

Source: [`src/lsp/language.mach`](../../../src/lsp/language.mach)

Uses types from [`mach.base.source`](../base/source.md), [`mach.lsp.analysis`](analysis.md), [`mach.lsp.features`](features.md), [`mach.lsp.project`](project.md), [`mach.lsp.request`](request.md).

| Type | | |
| :--- | :--- | :--- |
| [`FieldSelf`](#fieldself) | `rec` | a field declaration the cursor sits on at its own definition site - the field name span resolves to itself for go-to-definition |
| [`FieldTarget`](#fieldtarget) | `rec` | a record / union field resolved from a cursor, the type-driven twin of a SymbolRef for the field references / rename / prepareRename paths |

| Functions | |
| :--- | :--- |
| [`hover`](#hover) | answer textDocument/hover with the type / declaration of the symbol at the cursor, or null when the position is not on a resolved symbol |
| [`definition`](#definition) | answer textDocument/definition with the Location of the resolved symbol's declaration |
| [`type_definition`](#type_definition) | answer textDocument/typeDefinition with the declaring site of the *type* of the thing under the cursor |
| [`field_self_at`](#field_self_at) | the rec / uni field whose own declaration name covers `offset` in the buffer, or none |
| [`field_target_at`](#field_target_at) | the record / union field a cursor references, resolved to its cross-module identity and declaring site, or none |
| [`document_highlight`](#document_highlight) | answer textDocument/documentHighlight with every occurrence of the symbol at the cursor within this document, classified read or write |
| [`document_symbol`](#document_symbol) | answer textDocument/documentSymbol with a flat list of the file's top-level declarations as DocumentSymbol nodes (name, kind, range, selectionRange) |
| [`completion`](#completion) | answer completion from the analysis the buffer has |

---

## Types

### FieldSelf

```mach
pub rec FieldSelf {
    name: mach.base.source.Span;
}
```

a field declaration the cursor sits on at its own definition site -
the field name span resolves to itself for go-to-definition

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.source.Span` | byte span of the field name in the buffer |

### FieldTarget

```mach
pub rec FieldTarget {
    key:            mach.lsp.features.FieldKey;
    rs:             mach.lsp.project.RecordSite;
    decl_in_buffer: bool;
}
```

a record / union field resolved from a cursor, the type-driven twin
of a SymbolRef for the field references / rename / prepareRename paths. carries
the field's cross-module identity (`key`), the record's declaring site (`rs`,
for the field-declaration span and its doc block), and whether that site is the
active buffer (so the declaring module's edits - the field decl name and the doc
component - are placed in the buffer's URI rather than a loaded module's)

| Field | Type | |
| :--- | :--- | :--- |
| `key` | `mach.lsp.features.FieldKey` | the field's cross-module identity |
| `rs` | `mach.lsp.project.RecordSite` | the record's declaring site (field range, Ast, file, doc) |
| `decl_in_buffer` | `bool` | true when the record is declared in the active buffer |

## Functions

### hover

```mach
pub fun hover(r: *mach.lsp.request.Request)
```

answer textDocument/hover with the type / declaration of the symbol at
the cursor, or null when the position is not on a resolved symbol

### definition

```mach
pub fun definition(r: *mach.lsp.request.Request)
```

answer textDocument/definition with the Location of the resolved
symbol's declaration. lands in the buffer for a local symbol and in the
defining dependency module's on-disk file for a cross-module one. null when
the position is not on a resolved symbol or its declaration cannot be located

### type_definition

```mach
pub fun type_definition(r: *mach.lsp.request.Request)
```

answer textDocument/typeDefinition with the declaring site of the *type* of the
thing under the cursor

Go-to-definition answers where a name was declared. This answers where its type
was declared. The pivot is `type_site_at`, which maps the cursor to the rec /
uni / tag that names its type.

A type with no nominal declaration - a primitive, an array, a function type -
answers null, the protocol's "nothing to go to". So does a document outside any
project: the nominal back-link is a read against the session's type interner,
which only a loaded root owns, and the single-buffer editor session has none.

### field_self_at

```mach
pub fun field_self_at(an: *mach.lsp.analysis.Analyzed, offset: usize) opt[FieldSelf]
```

the rec / uni field whose own declaration name covers `offset` in
the buffer, or none. enumerates the buffer's record / union declarations and
their fields so a cursor on a field's binding name resolves to itself

| Parameter | |
| :--- | :--- |
| `an` | the analyzed request document |
| `offset` | cursor byte offset into the buffer |
| **returns** | some(FieldSelf) on a field declaration name, or none |

### field_target_at

```mach
pub fun field_target_at(ws: *mach.lsp.project.Workspace, an: *mach.lsp.analysis.Analyzed, offset: usize) opt[FieldTarget]
```

the record / union field a cursor references, resolved to its
cross-module identity and declaring site, or none. drives the field references /
rename / prepareRename paths: pivots the offset through `field_ref_at` (a member
access or struct-literal field name) or `field_self_at` (a field's own decl
name), types the host expression, peels it to a `RecordSite`, and matches the
field name to recover its declaring span. none when the position is not on a
field, the host cannot be typed, or no field matches. requires a loaded project
root for typing

| Parameter | |
| :--- | :--- |
| `ws` | the workspace |
| `an` | the analyzed request document |
| `offset` | cursor byte offset into the buffer |
| **returns** | some(FieldTarget) on a field position, or none |

### document_highlight

```mach
pub fun document_highlight(r: *mach.lsp.request.Request)
```

answer textDocument/documentHighlight with every occurrence of the symbol at
the cursor within this document, classified read or write

The same query `references` answers, scoped to one file and with an access
kind. Clients fire it on every cursor move, so it never leaves the buffer's
own analysis: no other module is walked and no rebuild is triggered.

### document_symbol

```mach
pub fun document_symbol(r: *mach.lsp.request.Request)
```

answer textDocument/documentSymbol with a flat list of the
file's top-level declarations as DocumentSymbol nodes (name, kind, range,
selectionRange)

### completion

```mach
pub fun completion(r: *mach.lsp.request.Request)
```

answer completion from the analysis the buffer has

One analysis answers every project-governed request: the root's snapshot,
read against the client's buffer through its text mapping when the buffer has
moved past it. Completion is no exception. Caught up, the snapshot is the
buffer. Behind, it is what the buffer was before the edit in flight, and the
live text contributes only bytes to it: the receiver chain, the prefix typed
so far, and, for a name the snapshot has not seen, the parse of the buffer.
That answer is marked incomplete so the client asks again once the rebuild
lands. Snapshot and buffer identities are never joined: offsets cross only
through the mapping, and every Ast node, symbol, type and site in one answer
comes from one owner. A document outside any project answers from the
standalone editor analysis of its own buffer, the one thing that session is
for.

