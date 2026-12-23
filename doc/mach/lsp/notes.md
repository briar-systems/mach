[mach](../README.md) / [lsp](README.md) / **notes**

# mach.lsp.notes

what a project says about itself rather than about one of its files

A load records some diagnostics against no source file, such as a warning
the manifest raises. A load can also be refused outright, as when the root
states no compiler range or the compiler is outside a range the closure
states. Neither belongs to a document the client has open, so the
per-document publish never carries them. The server shows them on the root's
`mach.toml` instead, at the start of the file unless mach placed them. A
refusal mach placed is shown where it points, with its code, which can be a
dependency's manifest rather than the root's. Each file's list is published
again whenever it changes, including to empty, so a fixed manifest never keeps
an old complaint.

Source: [`src/lsp/notes.mach`](../../../src/lsp/notes.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.diagnostic.annotation`](../base/diagnostic/annotation.md), [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md), [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.editor`](../editor.md), [`mach.lsp.json`](json.md), [`mach.lsp.positions`](positions.md).

| Type | | |
| :--- | :--- | :--- |
| [`Note`](#note) | `rec` | one note: an LSP severity, the compiler's diagnostic kind, owned text, and the owned uri of the file it is shown on with its range there |
| [`Notes`](#notes) | `rec` | a root's notes, owned |

| Functions | |
| :--- | :--- |
| [`lsp_severity`](#lsp_severity) | the diagnostic's level, its kind's, on the LSP scale |
| [`lsp_tag`](#lsp_tag) | the LSP tag a diagnostic kind carries, or 0 for none |
| [`push_kind`](#push_kind) | append `,"code":"<key>"` and the kind's tags for a diagnostic of kind `k`, nothing for a diagnostic that names no kind |
| [`empty`](#empty) | no notes, owning nothing |
| [`file_start`](#file_start) | the empty range at the start of a file |
| [`capture`](#capture) | what a snapshot says about the project rather than one of its modules: each diagnostic held against no file, on the root's manifest, and in a loaded project each one placed in a file no loaded module reads, such as a manifest, where it points |
| [`refusal`](#refusal) | one error: the reason a load was refused, with the failure's code and notes, at the place the failure points when it points at one and on the root's manifest otherwise |
| [`push_children`](#push_children) | append a `note` or `help` line for each child of a diagnostic or failure, in its order, as the terminal shows them under the message |
| [`push_tagged`](#push_tagged) | one trailing line: the tag, a space, the text |
| [`equal`](#equal) | whether two note lists say the same thing in the same order |
| [`dnit`](#dnit) | release what the notes own |
| [`publish`](#publish) | publish `now` over `was`: every file `now` names gets its list, and a file only `was` named gets an empty one, which is what takes its complaint away |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LSP_ERROR` | `i64` | `1` | the LSP severities a compiler diagnostic maps to; its kind is an error or a warning |
| `LSP_WARNING` | `i64` | `2` |  |
| `LSP_TAG_UNNECESSARY` | `i64` | `1` | the LSP diagnostic tags |
| `LSP_TAG_DEPRECATED` | `i64` | `2` |  |

## Types

### Note

```mach
pub rec Note {
    severity: i64;
    kind:     mach.base.diagnostic.kind.Kind;
    text:     str;
    uri:      str;
    range:    mach.lsp.positions.LspRange;
}
```

one note: an LSP severity, the compiler's diagnostic kind, owned text, and the
owned uri of the file it is shown on with its range there

### Notes

```mach
pub rec Notes {
    items: *Note;
    len:   usize;
}
```

a root's notes, owned

| Field | Type | |
| :--- | :--- | :--- |
| `items` | `*Note` | MAX_NOTES slots, or nil when empty |
| `len` | `usize` | live entries in items |

## Functions

### lsp_severity

```mach
pub fun lsp_severity(d: *mach.base.diagnostic.Diagnostic) i64
```

the diagnostic's level, its kind's, on the LSP scale

### lsp_tag

```mach
pub fun lsp_tag(k: mach.base.diagnostic.kind.Kind) i64
```

the LSP tag a diagnostic kind carries, or 0 for none. an unused import
(`import.unused`) is code the editor may fade, a deprecated use
(`decl.deprecated`) is code it may strike through

### push_kind

```mach
pub fun push_kind(b: *mach.lsp.json.Buf, k: mach.base.diagnostic.kind.Kind)
```

append `,"code":"<key>"` and the kind's tags for a diagnostic of kind `k`,
nothing for a diagnostic that names no kind. the code is the dotted key a
profile's `allow` and a declaration's `#[expect]` select the kind by

### empty

```mach
pub fun empty() Notes
```

no notes, owning nothing

### file_start

```mach
pub fun file_start() mach.lsp.positions.LspRange
```

the empty range at the start of a file

### capture

```mach
pub fun capture(alloc: *Allocator, snap: *mach.editor.ProjectSnapshot, sources: *mach.base.source.SourceMap, manifest: str) Notes
```

what a snapshot says about the project rather than one of its modules: each
diagnostic held against no file, on the root's manifest, and in a loaded
project each one placed in a file no loaded module reads, such as a manifest,
where it points. a module's own go out with its document

| Parameter | |
| :--- | :--- |
| `snap` | the snapshot whose diagnostics are read |
| `sources` | the source map its diagnostics' places index |
| `manifest` | the uri of the root's manifest |

### refusal

```mach
pub fun refusal(alloc: *Allocator, f: mach.base.fail.Fail, sources: *mach.base.source.SourceMap, text: str, manifest: str) Notes
```

one error: the reason a load was refused, with the failure's code and notes, at
the place the failure points when it points at one and on the root's manifest
otherwise

| Parameter | |
| :--- | :--- |
| `f` | the failure, read only for its kind, place and notes |
| `sources` | the source map the failure's place indexes |
| `text` | the reason |
| `manifest` | the uri of the root's manifest |

### push_children

```mach
pub fun push_children(m: *mach.lsp.json.Buf, children: Vector[mach.base.diagnostic.annotation.Child])
```

append a `note` or `help` line for each child of a diagnostic or failure, in
its order, as the terminal shows them under the message

### push_tagged

```mach
pub fun push_tagged(m: *mach.lsp.json.Buf, tag: str, text: str)
```

one trailing line: the tag, a space, the text

### equal

```mach
pub fun equal(a: *Notes, b: *Notes) bool
```

whether two note lists say the same thing in the same order

### dnit

```mach
pub fun dnit(alloc: *Allocator, n: *Notes)
```

release what the notes own

| Parameter | |
| :--- | :--- |
| `alloc` | what they were allocated from |
| `n` | the notes, left empty |

### publish

```mach
pub fun publish(alloc: *Allocator, was: *Notes, now: *Notes)
```

publish `now` over `was`: every file `now` names gets its list, and a file only
`was` named gets an empty one, which is what takes its complaint away

