[mach](../README.md) / [compile](README.md) / **view**

# mach.compile.view

the texts of a unit a build writes beside its object when `--emit` names them: mirl's text of
the module mach lowered, mirl's text of it after mirl's pass schedule, and masc's listing of the
object. each is a row of VIEWS, which every layer reads, so a new view is one row, and a new case
of Source where mirl writes it from a stream of its own

Source: [`src/compile/view.mach`](../../../src/compile/view.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Source`](#source) | `tag` | where a view's text is taken from |
| [`View`](#view) | `rec` | one view of a unit |
| [`Set`](#set) | `def` | a set of views, bit `i` for the view at VIEWS[i] |
| [`Streams`](#streams) | `rec` | the texts mirl writes as it compiles a unit, each where a view of it asks: the module after the pass schedule and masc's listing of the object |

| Functions | |
| :--- | :--- |
| [`unwritten`](#unwritten) | a path for each view, none of them written |
| [`named`](#named) | the view `name` names, none for none |
| [`only`](#only) | the set holding the view at VIEWS[i] alone |
| [`has`](#has) | whether `s` holds the view at VIEWS[i] |
| [`written`](#written) | whether a build writes the view at VIEWS[i] for a target whose back end family `lists` masc's listing of its objects or does not: a listing comes only from a family that has one |
| [`streamed`](#streamed) | whether mirl writes the view at VIEWS[i] as it compiles, rather than mach before it |
| [`streams`](#streams-1) | the texts `writers` name, one a view in the order of VIEWS, as mirl's options take them |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NONE` | `Set` | `0` | the empty set |
| `COUNT` | `usize` | `3` | the views a build can write |
| `VIEWS` | `[COUNT]View` | `[COUNT]View{ View{name: "ir", tree: layout.IR, ext: "mirl", source: Source.lowered{}}, View{name: "ir-opt", tree: layout.IR_OPT, ext: "mirl", source: Source.scheduled{}}, View{name: "asm", tree: layout.ASM, ext: "masc", source: Source.listing{}}, }` | every view, in the order `--emit` lists them |
| `UNSTREAMED` | `Streams` | `Streams{scheduled: opt[*io_writer.Writer].none{}, listing: opt[*io_writer.Writer].none{}}` | no text written as mirl compiles |

## Types

### Source

```mach
pub tag Source: u8 {
    lowered;
    scheduled;
    listing;
}
```

where a view's text is taken from

| Case | Payload | |
| :--- | :--- | :--- |
| `lowered` |  | the module mach hands mirl, which mach prints before mirl compiles it |
| `scheduled` |  | the module as mirl's pass schedule left it, which mirl prints before its back end |
| `listing` |  | masc's listing of the object, which mirl writes as its back end makes it |

### View

```mach
pub rec View {
    name:   str;
    tree:   str;
    ext:    str;
    source: Source;
}
```

one view of a unit

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | the value `--emit` takes |
| `tree` | `str` | the tree of the work directory its files are written in, one a module, by the module's path |
| `ext` | `str` | the extension of each file |
| `source` | `Source` | where its text is taken from |

### Set

```mach
pub def Set: u8
```

a set of views, bit `i` for the view at VIEWS[i]

### Streams

```mach
pub rec Streams {
    scheduled: opt[*std.io.writer.Writer];
    listing:   opt[*std.io.writer.Writer];
}
```

the texts mirl writes as it compiles a unit, each where a view of it asks: the module after the
pass schedule and masc's listing of the object

## Functions

### unwritten

```mach
pub fun unwritten() [COUNT]str
```

a path for each view, none of them written

### named

```mach
pub fun named(name: str) opt[usize]
```

the view `name` names, none for none

### only

```mach
pub fun only(i: usize) Set
```

the set holding the view at VIEWS[i] alone

### has

```mach
pub fun has(s: Set, i: usize) bool
```

whether `s` holds the view at VIEWS[i]

### written

```mach
pub fun written(i: usize, lists: bool) bool
```

whether a build writes the view at VIEWS[i] for a target whose back end family `lists` masc's
listing of its objects or does not: a listing comes only from a family that has one

### streamed

```mach
pub fun streamed(i: usize) bool
```

whether mirl writes the view at VIEWS[i] as it compiles, rather than mach before it

### streams

```mach
pub fun streams(writers: [COUNT]opt[*std.io.writer.Writer]) Streams
```

the texts `writers` name, one a view in the order of VIEWS, as mirl's options take them

