[mach](../README.md) / [front](README.md) / **expect**

# mach.front.expect

`#[expect("<key>", ...)]`: a declaration's acknowledgement of named warnings

type checking validates each `#[expect]` where it stands. this module reads the
keys back out of a parsed module into the expectations a diagnostic store
matches warnings against, so a warning replayed from the cache is matched
exactly as a fresh one is

Source: [`src/front/expect.mach`](../../../src/front/expect.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](ast.md), [`mach.front.ast.id`](ast/id.md), [`mach.front.comptime.scope`](comptime/scope.md), [`mach.session.stores`](../session/stores.md).

| Type | | |
| :--- | :--- | :--- |
| [`Index`](#index) | `rec` | where a module's `#[expect]` declarations stand in its syntax, read once per parse so a refresh of the diagnostics walks none of the module's declarations |

| Functions | |
| :--- | :--- |
| [`key_of`](#key_of) | the key an argument evaluates to, none when the argument is not a constant string |
| [`arg_span`](#arg_span) | the span an argument occupies, where a refused or unfulfilled key is reported |
| [`index_dnit`](#index_dnit) | free the index's site and step lists and mark it unread |
| [`site_count`](#site_count) | how many declarations in the module the index holds carry `#[expect]` |
| [`index`](#index-1) | bring the index up to the parsed module `a`, reading its sites when it was read from another parse |
| [`collect`](#collect) | every `#[expect]` key at the sites the index read from `a`, one expectation each |

---

## Types

### Index

```mach
pub rec Index {
    syntax:      *mach.front.ast.Ast;
    incarnation: u64;
    sites:       Vector[Site];
    steps:       Vector[Step];
}
```

where a module's `#[expect]` declarations stand in its syntax, read once per parse so a
refresh of the diagnostics walks none of the module's declarations

| Field | Type | |
| :--- | :--- | :--- |
| `syntax` | `*mach.front.ast.Ast` | the parsed module the sites were read from, nil before the first read |
| `incarnation` | `u64` | that parse's incarnation |
| `sites` | `Vector[Site]` | each declaration that carries `#[expect]`, in source order |
| `steps` | `Vector[Step]` | the `$if` arms each site stands in, outermost first, as the sites' ranges name them |

## Functions

### key_of

```mach
pub fun key_of(s: *mach.session.stores.Stores, ctx: *mach.front.comptime.scope.ComptimeCtx, eid: mach.front.ast.id.ExprId) opt[str]
```

the key an argument evaluates to, none when the argument is not a constant string

| Parameter | |
| :--- | :--- |
| `s` | the stores, whose interner holds the key |
| `ctx` | the scope the load recorded the argument's string in |
| `eid` | the argument |
| **returns** | the key, or none |

### arg_span

```mach
pub fun arg_span(a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId, fallback: mach.base.source.Span) mach.base.source.Span
```

the span an argument occupies, where a refused or unfulfilled key is reported

| Parameter | |
| :--- | :--- |
| `a` | the syntax |
| `eid` | the argument |
| `fallback` | the span of one the syntax does not hold |
| **returns** | the span |

### index_dnit

```mach
pub fun index_dnit(idx: *Index)
```

free the index's site and step lists and mark it unread

| Parameter | |
| :--- | :--- |
| `idx` | index to release |

### site_count

```mach
pub fun site_count(idx: *Index) usize
```

how many declarations in the module the index holds carry `#[expect]`

| Parameter | |
| :--- | :--- |
| `idx` | the index |
| **returns** | the count |

### index

```mach
pub fun index(s: *mach.session.stores.Stores, diags: *mach.base.diagnostic.DiagnosticStore, a: *mach.front.ast.Ast, idx: *Index) err[mach.base.fail.Fail]
```

bring the index up to the parsed module `a`, reading its sites when it was read from another
parse. a failed read leaves it unread, so the next one walks the module again. a module nested
too deeply to walk is reported to `diags`

| Parameter | |
| :--- | :--- |
| `s` | the stores, whose allocator the index uses |
| `diags` | where a module nested too deeply is reported |
| `a` | the parsed module |
| `idx` | the module's index |
| **returns** | ok, or the failure |

### collect

```mach
pub fun collect(s: *mach.session.stores.Stores, a: *mach.front.ast.Ast, idx: *Index, ctx: *mach.front.comptime.scope.ComptimeCtx, checked: bool,
    out: *Vector[mach.base.diagnostic.Expectation]) err[mach.base.fail.Fail]
```

every `#[expect]` key at the sites the index read from `a`, one expectation each

| Parameter | |
| :--- | :--- |
| `s` | the stores whose interner holds its keys |
| `a` | the parsed module the index was brought up to |
| `idx` | the module's index |
| `ctx` | the comptime scope whose gate decisions say which `$if` branch is taken, over the load's bindings that hold its keys |
| `checked` | the module was type checked this build, or its warnings replayed |
| `out` | the list the expectations are appended to |
| **returns** | ok, or the failure |

