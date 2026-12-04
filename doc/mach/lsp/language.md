[mach](../README.md) / [lsp](README.md) / **language**

# mach.lsp.language

the rich language-feature request handlers

hover, definition, references, rename, prepareRename, documentSymbol, and
completion. semantic requests read the document's exact compiler-owned
ModuleEntry from a retained project snapshot, pivot the cursor position to a
byte offset, join it against the resolve side tables through `features`, and
shape the LSP result with `json`. documentSymbol stays on the syntax-only
editor parse path. lifecycle and dispatch stay in `server`.

cross-module scope: the buffer is resolved with a populated dependency set, so
a symbol imported through a `use` binds to its declaration in a dependency Ast.
definition / hover resolve that declaration through `project`'s symbol -> Ast /
SourceFile / URI mapping, pointing at the defining module's file on disk
(`project.site_of`). references and rename walk the whole loaded project graph
through a shared use-site index (`build_refs` over `project.module_view`):
references reports every use-site across all modules; rename rewrites the
declaration plus every importer (body references and `use` path leaves), but
only for symbols declared in the user's own project - a dependency's
declaration is not the editor's to rewrite. completion offers the file's
module-level names, `use` aliases, and the primitive types (see
`features.completion_candidate`).

Source: [`src/lsp/language.mach`](../../../src/lsp/language.mach)

Uses types from [`mach.editor`](../editor.md), [`mach.lsp.documents`](documents.md), [`mach.lsp.project`](project.md).

| Functions | |
| :--- | :--- |
| [`hover`](#hover) | answer textDocument/hover with the type / declaration of the symbol at the cursor, or null when the position is not on a resolved symbol |
| [`definition`](#definition) | answer textDocument/definition with the Location of the resolved symbol's declaration |
| [`type_definition`](#type_definition) | answer textDocument/typeDefinition with the declaring site of the *type* of the thing under the cursor |
| [`references`](#references) | answer textDocument/references with every Location resolving to the symbol at the cursor - its declaration plus every use-site across the loaded project graph (the requesting buffer and every other module that references the symbol) |
| [`document_highlight`](#document_highlight) | answer textDocument/documentHighlight with every occurrence of the symbol at the cursor within this document, classified read or write |
| [`rename`](#rename) | answer textDocument/rename with a WorkspaceEdit replacing every reference to the symbol at the cursor with the requested new name, across the whole project graph - the declaring file plus every module that imports or uses it (including each importer's `use` path leaf) |
| [`prepare_rename`](#prepare_rename) | answer textDocument/prepareRename with the range of the name token at the cursor when it is a renameable symbol (a buffer-local symbol, or a project-owned cross-module one) or a field of a known, project-owned record, or null when it is not the editor's to rename (an unresolved position, a dependency symbol, or a field of a vendored record) |
| [`document_symbol`](#document_symbol) | answer textDocument/documentSymbol with a flat list of the file's top-level declarations as DocumentSymbol nodes (name, kind, range, selectionRange) |
| [`completion`](#completion) | answer completion from the analysis the buffer has |

---

## Functions

### hover

```mach
pub fun hover(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str, markdown: bool)
```

answer textDocument/hover with the type / declaration of the symbol at
the cursor, or null when the position is not on a resolved symbol

### definition

```mach
pub fun definition(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/definition with the Location of the resolved
symbol's declaration. lands in the buffer for a local symbol and in the
defining dependency module's on-disk file for a cross-module one; null when
the position is not on a resolved symbol or its declaration cannot be located

### type_definition

```mach
pub fun type_definition(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, req: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/typeDefinition with the declaring site of the *type* of the
thing under the cursor

Go-to-definition answers where a name was declared; this answers where its type
was declared. The pivot is `type_site_at`, which maps the cursor to the rec /
uni / tag that names its type.

A type with no nominal declaration - a primitive, an array, a function type -
answers null, the protocol's "nothing to go to". So does a document outside any
project: the nominal back-link is a read against the session's type interner,
which only a loaded root owns, and the single-buffer editor session has none.

### references

```mach
pub fun references(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/references with every Location resolving to
the symbol at the cursor - its declaration plus every use-site across the
loaded project graph (the requesting buffer and every other module that
references the symbol). empty when the position is not on a resolved symbol

### document_highlight

```mach
pub fun document_highlight(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/documentHighlight with every occurrence of the symbol at
the cursor within this document, classified read or write

The same query `references` answers, scoped to one file and with an access
kind. Clients fire it on every cursor move, so it never leaves the buffer's
own analysis: no other module is walked and no rebuild is triggered.

### rename

```mach
pub fun rename(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/rename with a WorkspaceEdit replacing every
reference to the symbol at the cursor with the requested new name, across the
whole project graph - the declaring file plus every module that imports or
uses it (including each importer's `use` path leaf). confined to symbols
declared in the user's own project: a dependency's declaration is not the
editor's to rewrite (whether referenced cross-module or opened as the buffer
itself), so those yield an empty edit. an empty edit is also returned when a
module-scope symbol resolves to a dependency owned by the user

### prepare_rename

```mach
pub fun prepare_rename(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/prepareRename with the range of the name
token at the cursor when it is a renameable symbol (a buffer-local symbol, or a
project-owned cross-module one) or a field of a known, project-owned record, or
null when it is not the editor's to rename (an unresolved position, a dependency
symbol, or a field of a vendored record)

### document_symbol

```mach
pub fun document_symbol(es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer textDocument/documentSymbol with a flat list of the
file's top-level declarations as DocumentSymbol nodes (name, kind, range,
selectionRange)

### completion

```mach
pub fun completion(ws: *mach.lsp.project.Workspace, es: *mach.editor.EditorSession, alloc: *Allocator, docs: *mach.lsp.documents.Store, id: *json.value.Value, params: *json.value.Value, uri: str)
```

answer completion from the analysis the buffer has

One analysis answers every project-governed request: the root's snapshot,
read against the client's buffer through the #251 mapping when the buffer has
moved past it. Completion is no exception. Caught up, the snapshot is the
buffer; behind, it is what the buffer was before the edit in flight, and the
live text contributes only bytes to it: the receiver chain, the prefix typed
so far, and, for a name the snapshot has not seen, the parse of the buffer.
That answer is marked incomplete so the client asks again once the rebuild
lands. Snapshot and buffer identities are never joined: offsets cross only
through the mapping, and every Ast node, symbol, type and site in one answer
comes from one owner. A document outside any project answers from the
standalone editor analysis of its own buffer, the one thing that session is
for (#235).

