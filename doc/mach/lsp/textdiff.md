[mach](../README.md) / [lsp](README.md) / **textdiff**

# mach.lsp.textdiff

where two versions of a buffer differ, as an ordered list of windows

A snapshot built before the client's latest edits is still worth answering
from (#251), through a map of where its text and the client's disagree. One
window from the common prefix to the common suffix is the cheap version of that
map, and it fails exactly where editing is ordinary: add an import at the top
and use it forty lines down, and the window spans everything between, so half
the file answers nothing. Measured over this repository, that one pattern
blinds a median of 54% of a file's identifiers to a single window.

So the map is a list. The texts are compared line by line with Myers'
difference algorithm, whose cost grows with the number of differing lines
rather than the size of the file - a handful, while a rebuild is running - and
each differing run of lines is narrowed to the bytes that actually changed.
Past `MAX_EDITS` differing lines the comparison stops and the whole differing
middle becomes one window: coarser, never wrong.

Source: [`src/lsp/textdiff.mach`](../../../src/lsp/textdiff.mach)

Uses types from [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Window`](#window) | `rec` | one region where the old and new texts differ: `[old_start, old_end)` in the old text became `[new_start, new_end)` in the new one |
| [`Windows`](#windows) | `rec` | an owned, ordered list of windows |

| Functions | |
| :--- | :--- |
| [`empty`](#empty), [`dnit`](#dnit) | |
| [`compute`](#compute) | replace `out` with the windows where `old` became `new` |

---

## Types

### Window

```mach
pub rec Window {
    old_start: usize;
    old_end:   usize;
    new_start: usize;
    new_end:   usize;
}
```

one region where the old and new texts differ: `[old_start, old_end)` in the
old text became `[new_start, new_end)` in the new one. windows are ordered and
never touch, so the bytes between two windows are equal in both texts

### Windows

```mach
pub rec Windows {
    items: *Window;
    len:   usize;
    cap:   usize;
}
```

an owned, ordered list of windows

## Functions

### empty

```mach
pub fun empty() Windows
```

### dnit

```mach
pub fun dnit(alloc: *Allocator, w: *Windows)
```

### compute

```mach
pub fun compute(alloc: *Allocator, old: *mach.base.source.SourceFile, old_len: usize, new: *mach.base.source.SourceFile, new_len: usize, out: *Windows) bool
```

replace `out` with the windows where `old` became `new`

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for `out` and for scratch |
| `old` | the earlier text, with its line index |
| `old_len` | its byte length |
| `new` | the later text, with its line index |
| `new_len` | its byte length |
| `out` | receives the windows; its previous items are released |
| **returns** | false when memory ran out; `out` is then empty |

