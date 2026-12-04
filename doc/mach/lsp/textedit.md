[mach](../README.md) / [lsp](README.md) / **textedit**

# mach.lsp.textedit

applying an LSP change list to a document's text

The server advertises incremental sync, so a `didChange` carries spans rather
than whole documents and the current text is only ever the result of applying
every change in order. That reconstruction is needed in two places now: the
worker maintains the buffer it analyses, and the supervisor maintains the copy
it replays into a replacement worker after a crash. Two implementations of the
same splice would be two chances to disagree about what the buffer contains,
and the disagreement would be silent - the worker would answer confidently
against text the supervisor could no longer reproduce.

Nothing here touches the compiler or a document registry; a change list plus a
base string is all the input there is.

Source: [`src/lsp/textedit.mach`](../../../src/lsp/textedit.mach)

| Functions | |
| :--- | :--- |
| [`apply_changes`](#apply_changes) | `base` with every change in `changes` applied, as owned text |
| [`splice`](#splice) | `from` with the bytes covered by `range` replaced by `piece`, as owned text |

---

## Functions

### apply_changes

```mach
pub fun apply_changes(alloc: *Allocator, base: str, changes: *json.value.Value, n: usize) str
```

`base` with every change in `changes` applied, as owned text

A client may send either form and may mix them. A change carrying a `range`
replaces just that span; one without carries the whole document. Ranges are
applied in order, each against the result of the previous, because that is how
the client computed them - applying them against the original text would place
every edit after the first at the wrong offset.

A range that does not resolve is refused rather than skipped: the buffer is the
input to every other feature, so a silently mis-patched document would produce
confidently wrong answers everywhere downstream.

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for the returned text and its intermediates |
| `base` | the document's text before these changes |
| `changes` | the `contentChanges` array |
| `n` | its length |
| **returns** | owned new text, or nil when a change could not be applied |

### splice

```mach
pub fun splice(alloc: *Allocator, from: str, range: *json.value.Value, piece: str) str
```

`from` with the bytes covered by `range` replaced by `piece`, as owned text

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for the returned text |
| `from` | the text being patched |
| `range` | an LSP Range object |
| `piece` | the replacement text |
| **returns** | owned patched text, or nil when the range does not resolve |

