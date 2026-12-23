[mach](../README.md) / [lsp](README.md) / **uris**

# mach.lsp.uris

`file://` URIs and the filesystem paths they name

Every URI this server emits is built here and every one it receives is decoded
here, so a document reached by two routes is one document.

Source: [`src/lsp/uris.mach`](../../../src/lsp/uris.mach)

| Functions | |
| :--- | :--- |
| [`to_path`](#to_path) | the percent-decoded filesystem path of a `file://` URI, as an owned string, or nil for a non-file URI / malformed escape |
| [`path_of`](#path_of) | the decoded, lexically normalized filesystem path of a `file://` URI |
| [`normalize`](#normalize) | a lexically normalized owned copy of an absolute `path`, collapsing `.` segments and `seg/..` pairs (clamped at the root) |
| [`of_path`](#of_path) | a `file://` URI for a SourceFile's `path`, owned by the caller, or nil on allocation failure |
| [`of_norm`](#of_norm) | the `file://` URI of a normalized path |
| [`is_under`](#is_under) | whether `file` equals `dir` or is a path beneath it |

---

## Functions

### to_path

```mach
pub fun to_path(alloc: *Allocator, uri: str) str
```

the percent-decoded filesystem path of a `file://` URI, as an
owned string, or nil for a non-file URI / malformed escape

### path_of

```mach
pub fun path_of(alloc: *Allocator, uri: str) str
```

the decoded, lexically normalized filesystem path of a `file://` URI

| Parameter | |
| :--- | :--- |
| **returns** | an owned path, or nil for a non-file URI, a malformed escape or an allocation failure |

### normalize

```mach
pub fun normalize(alloc: *Allocator, path: str) str
```

a lexically normalized owned copy of an absolute `path`,
collapsing `.` segments and `seg/..` pairs (clamped at the root). dependency
file paths carry literal `..` from the manifest's dir_dep joins. clients
cannot correlate such locations with open buffers, so every emitted URI is
normalized here on the LSP side (the vendored driver is not ours to change)

### of_path

```mach
pub fun of_path(alloc: *Allocator, path: str) str
```

a `file://` URI for a SourceFile's `path`, owned by the caller, or
nil on allocation failure.

| Parameter | |
| :--- | :--- |
| `alloc` | allocator backing the returned URI |
| `path` | a SourceFile path |
| **returns** | an owned URI, or nil |

### of_norm

```mach
pub fun of_norm(alloc: *Allocator, norm: str) str
```

the `file://` URI of a normalized path

| Parameter | |
| :--- | :--- |
| `alloc` | owns the returned text |
| `norm` | the path, as `normalize` leaves it |
| **returns** | the URI, nil for a nil path or a refused allocation |

### is_under

```mach
pub fun is_under(file: str, dir: str) bool
```

whether `file` equals `dir` or is a path beneath it

Both are normalized, so `dir` ends in a separator only when it is a root.

