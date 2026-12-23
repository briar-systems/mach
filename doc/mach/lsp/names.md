[mach](../README.md) / [lsp](README.md) / **names**

# mach.lsp.names

whether a rename's new name keeps each file it touches meaning the same

A rename changes the spelling of some identifiers and nothing else. Two things
can make that untrue, and each is checked on its own terms:

  - the new name is not one identifier, or is a word the grammar reads as
    something else where it now stands (`foo(1);` renamed to `ret` is a
    return). Mach's keywords are contextual, so no list of reserved words
    answers this. Each edited file is parsed again instead, and must produce
    the same tree, node for node, as before;
  - the new name is already bound where the renamed symbol is declared or
    used. That is a question for the resolver's symbol tables, which the
    caller answers (`language`).

Source: [`src/lsp/names.mach`](../../../src/lsp/names.mach)

Uses types from [`mach.base.source`](../base/source.md).

| Type | | |
| :--- | :--- | :--- |
| [`Spans`](#spans) | `rec` | the spans one file's rename rewrites, in the order they were found |

| Functions | |
| :--- | :--- |
| [`spans_init`](#spans_init) | an empty list of spans |
| [`spans_dnit`](#spans_dnit) | release the list |
| [`spans_clear`](#spans_clear) | forget the spans, keeping the storage |
| [`spans_push`](#spans_push) | ret: false when memory ran out |
| [`identifier`](#identifier) | whether `name` is exactly one identifier token |
| [`apply`](#apply) | `text` with every span replaced by `name`, owned, or nil when memory ran out |
| [`applied_free`](#applied_free) | release a string from `apply` |
| [`shape`](#shape) | whether `after` parses to the same tree as `before`, node for node, with no more errors |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `SHAPE_SAME` | `u8` | `0` | what re-parsing an edited file found |
| `SHAPE_CHANGED` | `u8` | `1` |  |
| `SHAPE_UNCHECKED` | `u8` | `2` |  |

## Types

### Spans

```mach
pub rec Spans {
    alloc: *Allocator;
    items: *mach.base.source.Span;
    len:   usize;
    cap:   usize;
}
```

the spans one file's rename rewrites, in the order they were found

## Functions

### spans_init

```mach
pub fun spans_init(alloc: *Allocator) Spans
```

an empty list of spans

| Parameter | |
| :--- | :--- |
| `alloc` | what the list allocates from |
| **returns** | the list, released with `spans_dnit` |

### spans_dnit

```mach
pub fun spans_dnit(s: *Spans)
```

release the list

| Parameter | |
| :--- | :--- |
| `s` | the list, not usable after |

### spans_clear

```mach
pub fun spans_clear(s: *Spans)
```

forget the spans, keeping the storage

### spans_push

```mach
pub fun spans_push(s: *Spans, span: mach.base.source.Span) bool
```

ret: false when memory ran out

### identifier

```mach
pub fun identifier(alloc: *Allocator, name: str) bool
```

whether `name` is exactly one identifier token

### apply

```mach
pub fun apply(alloc: *Allocator, text: str, spans: *Spans, name: str) str
```

`text` with every span replaced by `name`, owned, or nil when memory ran out.
the spans are sorted and a repeated span is applied once. release with
`applied_free`

### applied_free

```mach
pub fun applied_free(alloc: *Allocator, text: str)
```

release a string from `apply`

### shape

```mach
pub fun shape(alloc: *Allocator, before: str, after: str) u8
```

whether `after` parses to the same tree as `before`, node for node, with no
more errors. a file whose parse is not accepted before cannot be checked

