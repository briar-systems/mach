[mach](../README.md) / [lsp](README.md) / **documents**

# mach.lsp.documents

the open-document registry bridging LSP URIs to editor buffers

the LSP identifies documents by URI while compiler overlays are keyed by
canonical filesystem paths. this module owns the live document text, path,
and revision. the editor FileId is only the single-file fallback.

the editor session is borrowed from the server and reused across documents -
it owns the per-buffer analysis and the underlying session owns the source
text, so this registry stores only the URI/FileId association.

what a document is to the server is decided here too, by `kind_of`. the
registry holds mach source only: a manifest is read by a project load and is
never a buffer of this store.

Source: [`src/lsp/documents.mach`](../../../src/lsp/documents.mach)

Uses types from [`mach.base.source`](../base/source.md), [`mach.editor`](../editor.md).

| Type | | |
| :--- | :--- | :--- |
| [`Kind`](#kind) | `def` | what a document is to the server |
| [`Document`](#document) | `rec` | one tracked open document |
| [`Store`](#store) | `rec` | the registry of tracked documents over a borrowed editor session |

| Functions | |
| :--- | :--- |
| [`kind_of`](#kind_of) | what the document at `uri` is, decided by its file name alone |
| [`init`](#init) | construct an empty document store over an editor session |
| [`dnit`](#dnit) | release every owned URI and the entry array |
| [`open`](#open) | register a document's text as an editor buffer, returning its entry |
| [`change`](#change) | replace the text of an already-open document |
| [`live_file`](#live_file) | the source file holding `d`'s current text, with its line index |
| [`close`](#close) | retire a tracked document, freeing what it owns and closing its editor buffer unless another document of the same file still reads it |
| [`stamp`](#stamp) | the next input revision |
| [`closing`](#closing) | stamp a close in the store's monotonic mutation domain while the document's path is still available for compiler-overlay removal |
| [`slot_count`](#slot_count) | the number of Document slots in the store |
| [`at`](#at) | the Document in slot `idx`, or nil when out of range |
| [`find`](#find) | the tracked Document for `uri`, or nil when not open |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `KIND_SOURCE` | `Kind` | `0` | mach source: parsed, analyzed and published on as its buffer changes |
| `KIND_MANIFEST` | `Kind` | `1` | a project's manifest: read by a load of its project, never as source |

## Types

### Kind

```mach
pub def Kind: u8
```

what a document is to the server

### Document

```mach
pub rec Document {
    uri:      str;
    path:     str;
    text:     str;
    file_id:  mach.base.source.FileId;
    revision: u64;
    version:  i64;
    in_use:   bool;
}
```

one tracked open document

| Field | Type | |
| :--- | :--- | :--- |
| `uri` | `str` | owned document URI |
| `path` | `str` | owned canonical filesystem path |
| `text` | `str` | owned current buffer text |
| `file_id` | `mach.base.source.FileId` | editor FileId used only for the single-file fallback |
| `revision` | `u64` | server-assigned monotonic input revision |
| `version` | `i64` | latest client document version, or -1 when omitted |
| `in_use` | `bool` | whether this slot holds a live document |

### Store

```mach
pub rec Store {
    es:       *mach.editor.EditorSession;
    alloc:    *Allocator;
    docs:     *Document;
    len:      usize;
    revision: u64;
}
```

the registry of tracked documents over a borrowed editor session

| Field | Type | |
| :--- | :--- | :--- |
| `es` | `*mach.editor.EditorSession` | borrowed editor session that owns buffer analysis |
| `alloc` | `*Allocator` | allocator for the entry array and owned URIs |
| `docs` | `*Document` | contiguous array of Document slots |
| `len` | `usize` | number of slots in `docs` |
| `revision` | `u64` | the newest input revision handed out, by `stamp` |

## Functions

### kind_of

```mach
pub fun kind_of(alloc: *Allocator, uri: str) Kind
```

what the document at `uri` is, decided by its file name alone

Clients disagree on the `languageId` they send for a manifest, and a
supervisor's replay must class a document as its first open did, so the name
is the one thing asked. A document named for the manifest is one wherever it
lies, a dependency's included. Every other document is source, whatever it is
named, because the client chose to send it to a mach server.

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for the decoded path, released before returning |
| `uri` | the document's URI, or nil |
| **returns** | the document's kind |

### init

```mach
pub fun init(es: *mach.editor.EditorSession, alloc: *Allocator) Store
```

construct an empty document store over an editor session

| Parameter | |
| :--- | :--- |
| `es` | editor session the store registers buffers with |
| `alloc` | allocator for the store's own storage |
| **returns** | an empty Store |

### dnit

```mach
pub fun dnit(st: *Store)
```

release every owned URI and the entry array. the borrowed editor
session is left untouched

| Parameter | |
| :--- | :--- |
| `st` | the store to tear down. all owned fields are zeroed |

### open

```mach
pub fun open(st: *Store, uri: str, path: str, text: str, version: i64) res[*Document, str]
```

register a document's text as an editor buffer, returning its entry.
a re-open of an already-tracked URI replaces the buffer text in place

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `uri` | document URI |
| `path` | canonical filesystem path |
| `text` | full document text |
| `version` | client document version, or -1 |
| **returns** | the tracked Document, or an error string |

### change

```mach
pub fun change(st: *Store, uri: str, text: str, version: i64) res[*Document, str]
```

replace the text of an already-open document

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `uri` | document URI. must already be open |
| `text` | replacement text |
| `version` | client document version, or -1 |
| **returns** | the tracked Document, or an error string |

### live_file

```mach
pub fun live_file(st: *Store, d: *Document) *mach.base.source.SourceFile
```

the source file holding `d`'s current text, with its line index

The editor buffer is updated with every open and change, so this is exactly
the text the client's positions index. nil when the buffer is missing.

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `d` | a tracked document |
| **returns** | the buffer's source file, or nil |

### close

```mach
pub fun close(st: *Store, uri: str) err[str]
```

retire a tracked document, freeing what it owns and closing its editor buffer
unless another document of the same file still reads it. a no-op for an
untracked URI

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `uri` | document URI to close |
| **returns** | ok, or why the editor kept the buffer, the document being retired either way |

### stamp

```mach
pub fun stamp(st: *Store) u64
```

the next input revision. every change to what a project build would read, an
open buffer's or a file's on disk, is numbered from this one counter, so a
build knows which changes it covered

| Parameter | |
| :--- | :--- |
| `st` | the store |
| **returns** | a revision newer than every one handed out before |

### closing

```mach
pub fun closing(st: *Store, uri: str) *Document
```

stamp a close in the store's monotonic mutation domain while the document's
path is still available for compiler-overlay removal

| Parameter | |
| :--- | :--- |
| `st` | document store |
| `uri` | closing document URI |
| **returns** | live document stamped with the close revision, or nil |

### slot_count

```mach
pub fun slot_count(st: *Store) usize
```

the number of Document slots in the store. paired with `at` to
walk every live document - the re-publish-after-load sweep iterates
[0, slot_count) and skips slots whose `in_use` is false

| Parameter | |
| :--- | :--- |
| `st` | the store |
| **returns** | the slot-array length |

### at

```mach
pub fun at(st: *Store, idx: usize) *Document
```

the Document in slot `idx`, or nil when out of range. the slot may be
retired (`in_use` false) - callers check that. for the open-document sweep
that re-publishes diagnostics once a project finishes loading

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `idx` | slot index in [0, slot_count) |
| **returns** | the slot's Document, or nil |

### find

```mach
pub fun find(st: *Store, uri: str) *Document
```

the tracked Document for `uri`, or nil when not open

| Parameter | |
| :--- | :--- |
| `st` | the store |
| `uri` | document URI to look up |
| **returns** | the tracked Document, or nil |

