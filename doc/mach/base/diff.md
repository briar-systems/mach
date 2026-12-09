[mach](../README.md) / [base](README.md) / **diff**

# mach.base.diff

line diffs: the lines two texts differ in, as the hunks of a unified diff with no context

Source: [`src/base/diff.mach`](../../../src/base/diff.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Heading`](#heading) | `def` | the offset of the line that heads a hunk whose first line is at the offset `at` of a text, such as the table a manifest line stands in, which a diff names beside the hunk |

| Functions | |
| :--- | :--- |
| [`write`](#write) | write the lines `before` and `after` differ in, as few as a line diff finds |
| [`text`](#text) | the diff `write` writes, as a text of its own |

---

## Types

### Heading

```mach
pub def Heading: fun(str, usize) usize
```

the offset of the line that heads a hunk whose first line is at the offset `at` of a text, such
as the table a manifest line stands in, which a diff names beside the hunk. `at` is the first
line the hunk drops, or, for a hunk that only adds, the first line it adds and `text` the text
after, so a line that heads its own hunk is in view. the text's length where no line heads it,
as where the hunk's first line is a heading itself

## Functions

### write

```mach
pub fun write(a: *std.allocator.Allocator, out: *std.io.writer.Writer, before: str, after: str, heading: Heading) err[std.allocator.Error]
```

write the lines `before` and `after` differ in, as few as a line diff finds. each change is a
hunk of a unified diff with no context lines, its header naming where it stands in both texts
and the line `heading` finds above it

| Parameter | |
| :--- | :--- |
| `a` | holds the diff's working state, released before it returns |
| `out` | receives the hunks |
| `before` | the text as it was |
| `after` | the text as it is to be |
| `heading` | finds the line that heads a change, nil for none |
| **returns** | ok, or the allocator's refusal |

### text

```mach
pub fun text(a: *std.allocator.Allocator, before: str, after: str, heading: Heading) res[str, std.allocator.Error]
```

the diff `write` writes, as a text of its own

| Parameter | |
| :--- | :--- |
| `a` | owns the text |
| `before` | the text as it was |
| `after` | the text as it is to be |
| `heading` | finds the line that heads a change, nil for none |
| **returns** | the hunks, empty where the texts are the same, or the allocator's refusal |

