[mach](../README.md) / [compile](README.md) / **surface**

# mach.compile.surface

what of a module's source a reader of it depends on: its tokens but those of the spans a walk of its syntax omits, so
a comment, a blank line or the layout of a line is part of no digest. an importer's object holds none of the module's
plain function bodies: its code calls them, and an instance's code it holds is held to it by its record, under the
instance's key, so an importer reads the source without any function or test body. an instance reads its declaring
module's template source: the source without the bodies of tests and of functions that are not templates (generic,
comptime-parameter or pack, growth.fun_is_template), since the instance is that body typed. the bodies a module offers
its importers' inliners come of its whole source but its test declarations, which only its test object compiles

Source: [`src/compile/surface.mach`](../../../src/compile/surface.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](../front/ast.md), [`mach.front.lexer`](../front/lexer.md).

| Type | | |
| :--- | :--- | :--- |
| [`Placing`](#placing) | `def` | which tokens a digest places by their line and column |

| Functions | |
| :--- | :--- |
| [`bodies`](#bodies) | every function and test body of a module, what its importers do not read |
| [`plain_bodies`](#plain_bodies) | the bodies of a module's tests and of its functions that are not templates, what an instance of one of its templates does not read |
| [`tests`](#tests) | the test declarations of a module, whole, what its normal object does not compile |
| [`digest`](#digest) | the digest of a module's source without `spans` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `PLACES_NONE` | `Placing` | `0` | no token |
| `PLACES_LINES` | `Placing` | `1` | each path that reads its own line, whose value moves with it |
| `PLACES_ALL` | `Placing` | `2` | every token, whose place debug information names |

## Types

### Placing

```mach
pub def Placing: u8
```

which tokens a digest places by their line and column

## Functions

### bodies

```mach
pub fun bodies(a: *mach.front.ast.Ast, text: str, out: *Vector[mach.base.source.Span]) err[mach.base.fail.Fail]
```

every function and test body of a module, what its importers do not read

| Parameter | |
| :--- | :--- |
| `a` | the module's syntax |
| `text` | its source |
| `out` | receives each body's span, in source order |
| **returns** | ok, or a declaration that nests too deeply to walk |

### plain_bodies

```mach
pub fun plain_bodies(a: *mach.front.ast.Ast, text: str, out: *Vector[mach.base.source.Span]) err[mach.base.fail.Fail]
```

the bodies of a module's tests and of its functions that are not templates, what an instance of one of its templates
does not read

| Parameter | |
| :--- | :--- |
| `a` | the module's syntax |
| `text` | its source |
| `out` | receives each body's span, in source order |
| **returns** | ok, or a declaration that nests too deeply to walk |

### tests

```mach
pub fun tests(a: *mach.front.ast.Ast, text: str, out: *Vector[mach.base.source.Span]) err[mach.base.fail.Fail]
```

the test declarations of a module, whole, what its normal object does not compile

| Parameter | |
| :--- | :--- |
| `a` | the module's syntax |
| `text` | its source |
| `out` | receives each declaration's span, in source order |
| **returns** | ok, or a declaration that nests too deeply to walk |

### digest

```mach
pub fun digest(stream: *mach.front.lexer.TokenStream, spans: *Vector[mach.base.source.Span], placing: Placing, out: *[32]u8)
```

the digest of a module's source without `spans`

| Parameter | |
| :--- | :--- |
| `stream` | the source's tokens |
| `spans` | the spans omitted, in source order and apart, each hashed as an omission alone |
| `placing` | which tokens the digest places, so it moves whenever one of them does |
| `out` | receives the digest |

