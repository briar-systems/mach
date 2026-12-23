[mach](../../README.md) / [base](../README.md) / [source](README.md) / **text**

# mach.base.source.text

the text of a source file, read whole and held as the nul-terminated string the front end walks

a nul byte ends such a string, so a file that holds one is cut there and says so, and no reader
takes the part before the byte for the whole file.

Source: [`src/base/source/text.mach`](../../../../src/base/source/text.mach)

Uses types from [`mach.base.fail`](../fail.md), [`mach.base.source`](../source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Text`](#text) | `rec` | a source file's text, freed with `str_free` |

| Functions | |
| :--- | :--- |
| [`read`](#read) | the text of the file at `path`, allocated from `a` |
| [`of_bytes`](#of_bytes) | the text the `n` bytes at `data` hold, copied into `a` |
| [`nul_refused`](#nul_refused) | the refusal of a source cut at a nul byte, pointing at the byte |

---

## Types

### Text

```mach
pub rec Text {
    data: str;
    cut:  bool;
}
```

a source file's text, freed with `str_free`

| Field | Type | |
| :--- | :--- | :--- |
| `data` | `str` | the text, up to the file's first nul byte where it holds one |
| `cut` | `bool` | the file holds a nul byte, at the end of `data`, so `data` is not all of it |

## Functions

### read

```mach
pub fun read(a: *std.allocator.Allocator, path: str) res[Text, std.filesystem.FsError]
```

the text of the file at `path`, allocated from `a`

### of_bytes

```mach
pub fun of_bytes(a: *std.allocator.Allocator, data: *u8, n: usize) res[Text, std.allocator.Error]
```

the text the `n` bytes at `data` hold, copied into `a`

### nul_refused

```mach
pub fun nul_refused(file: mach.base.source.FileId, text: str) mach.base.fail.Fail
```

the refusal of a source cut at a nul byte, pointing at the byte

| Parameter | |
| :--- | :--- |
| `file` | the source in the map, holding `text` |
| `text` | the source's text up to the byte |
| **returns** | the user's failure |

