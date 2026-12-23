[mach](../README.md) / [lsp](README.md) / **naming**

# mach.lsp.naming

what every name a project writes refers to, under every target at once

A rename rewrites tokens, so it has to know, for each token that spells the name, what gave the
name there. Resolution's tables cannot say. They hold one target's answer, with nothing about an
`$if` arm that target does not take or a module it does not reach, and they map a name straight
to the declaration behind it, past the alias that is written.

So a name is read here from the syntax alone, by the scoping rules resolution applies, and the
answer is its origins: what may have introduced it, as a local binding, a name of a module's
scope or a module itself. There is more than one when `$if` arms introduce the name in different
places. An import with no alias introduces nothing. It hands on the name of what it imports,
through as many `fwd`s as it takes.

A `Book` is one request's view of the project: every module any declared target loads, each with
its tree. It borrows the snapshot, so it is good until the request ends.

Source: [`src/lsp/naming.mach`](../../../src/lsp/naming.mach)

Uses types from [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](../front/ast.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.front.ast.expr`](../front/ast/expr.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.resolve`](../front/resolve.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.lsp.analysis`](analysis.md), [`mach.lsp.positions`](positions.md), [`mach.lsp.project`](project.md), [`mach.session.module`](../session/module.md).

| Type | | |
| :--- | :--- | :--- |
| [`Node`](#node) | `def` | where in the tree a name is written, which says what `at` and `slot` of a Name index |
| [`Name`](#name) | `rec` | one name as written |
| [`Reading`](#reading) | `rec` | one module of a book |
| [`Book`](#book) | `rec` | the modules one request reads names in |
| [`OriginKind`](#originkind) | `def` | what kind of thing introduced a name |
| [`Origin`](#origin) | `rec` | one thing that may have introduced a name |
| [`Use`](#use) | `rec` | one written name of a book |
| [`Gap`](#gap) | `rec` | a place that keeps a search from being complete |
| [`Clash`](#clash) | `def` | why uses cannot take a name |

| Functions | |
| :--- | :--- |
| [`open`](#open) | the book of the project a request's document belongs to, or of the buffer alone |
| [`close`](#close) | release what the book owns |
| [`uri_of`](#uri_of) | the URI of module `m`, or nil when it has none |
| [`module_named`](#module_named) | the index of the module named `fqn`, or none when the project did not load one |
| [`spelling`](#spelling) | `span` of module `m` as text the book keeps, or nil when memory ran out |
| [`copy_text`](#copy_text) | a copy of `text` the book keeps, or nil when memory ran out |
| [`names_in`](#names_in) | every name module `m` writes, or only those spelled `want`, in no particular order |
| [`name_at`](#name_at) | the name of module `m` whose token holds `offset`, or none |
| [`is_offset_of`](#is_offset_of) | whether expression `e` of module `m` is a `$offset_of` naming a field |
| [`is_offset_word`](#is_offset_word) | whether expression `eid` of module `m` is the field a `$offset_of` names |
| [`modules_named`](#modules_named) | the modules expression `eid` of module `m` names, none when it is a value |
| [`expr_origins`](#expr_origins) | the origins of the name expression `eid` of module `m` writes, none for any other expression |
| [`origins_of`](#origins_of) | what may have introduced the name `n` of module `m` |
| [`uses_to_rename`](#uses_to_rename) | every use of the names of `origins`, all spelled `name`, that must change with them |
| [`definition_of`](#definition_of) | the declaration that defines scope name `o`, the first when `$if` arms hold several, or none when it is only an alias |
| [`uses_of_meaning`](#uses_of_meaning) | the uses that answer a list of references to the name `n` of module `m`, which `origins` introduced: every use of what they mean, under any name, in every module of the book |
| [`clash_in`](#clash_in) | what keeps the uses of module `m` in `uses` from being spelled `name` |
| [`gap`](#gap-1) | a place that may hold a use of `name` this book cannot show, or none |
| [`has_arms`](#has_arms) | whether any module of the user's project has an `$if` arm, so that its targets may read it apart |
| [`type_origins`](#type_origins) | the origins of the type expression `eid` of module `m` writes: a type operand of an intrinsic, or the head of a literal |
| [`is_fieldless`](#is_fieldless) | whether expression `eid` of module `m` is written as something that has no fields: a comptime path, a module, a type, a function, a pack, or the descriptor a `$each` over an intrinsic binds |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NODE_DECL` | `Node` | `0` | a declaration's own name |
| `NODE_GENERIC` | `Node` | `1` | generic parameter `slot` of declaration `at` |
| `NODE_PARAM` | `Node` | `2` | value parameter `slot` of function `at` |
| `NODE_PARAM_ATTRIBUTE` | `Node` | `3` | the name in a `#[param("n", ...)]` of function `at` |
| `NODE_ALIAS` | `Node` | `4` | the alias import `at` writes |
| `NODE_PATH` | `Node` | `5` | segment `slot` of the path of import `at` |
| `NODE_EXPR` | `Node` | `6` | an identifier or the member of a member access, expression `at` |
| `NODE_TYPE` | `Node` | `7` | segment `slot` of the path of type `at`, or the variable of an `f.type` |
| `NODE_ASM` | `Node` | `8` | a `{name}` in the body of asm statement `at` |
| `NODE_EACH` | `Node` | `9` | the loop variable of `$each` statement `at` |
| `ORIGIN_LOCAL` | `OriginKind` | `0` | a parameter, a generic, a loop variable or a `val` or `var` in a body |
| `ORIGIN_SCOPE` | `OriginKind` | `1` | the scope of `module` |
| `ORIGIN_FILE` | `OriginKind` | `2` | `module` itself, whose name is its file's |
| `CLASH_NONE` | `Clash` | `0` | nothing in the way |
| `CLASH_BUILTIN` | `Clash` | `1` | it spells a built-in type |
| `CLASH_SCOPE` | `Clash` | `2` | the module's scope holds it, in some `$if` arm at least |
| `CLASH_LOCAL` | `Clash` | `3` | a signature or a body holds it, in a module-scope declaration that also holds a use |

## Types

### Node

```mach
pub def Node: u8
```

where in the tree a name is written, which says what `at` and `slot` of a Name index

### Name

```mach
pub rec Name {
    span: mach.base.source.Span;
    node: Node;
    at:   u32;
    slot: u32;
}
```

one name as written

| Field | Type | |
| :--- | :--- | :--- |
| `span` | `mach.base.source.Span` | its token |
| `node` | `Node` | where in the tree it stands |
| `at` | `u32` | index of the node in its table |
| `slot` | `u32` | index within the node, 0 where a node has one name |

### Reading

```mach
pub rec Reading {
    mid:      mach.session.module.StableModuleId;
    fqn:      str;
    a:        *mach.front.ast.Ast;
    rr:       *mach.front.resolve.ResolveResult;
    sr:       *mach.front.sema.product.SemaResult;
    text:     mach.lsp.positions.Text;
    uri:      str;
    owned:    bool;
    project:  bool;
    parsed:   bool;
    surveyed: bool;
    scope:    Vector[Intro];
    arms:     Vector[Arm];
    top:      Vector[bool];
}
```

one module of a book

| Field | Type | |
| :--- | :--- | :--- |
| `mid` | `mach.session.module.StableModuleId` | its identity in the snapshot |
| `fqn` | `str` | its dotted name, borrowed, nil for a standalone buffer |
| `a` | `*mach.front.ast.Ast` | its tree, nil when there is none |
| `rr` | `*mach.front.resolve.ResolveResult` | what resolution bound, nil when the snapshot's target does not reach the module |
| `sr` | `*mach.front.sema.product.SemaResult` | its types, nil likewise |
| `text` | `mach.lsp.positions.Text` | its source, paired with the client's buffer |
| `uri` | `str` | its document, nil until asked for |
| `owned` | `bool` | `uri` is this book's to release |
| `project` | `bool` | the user's own project holds it, so a rename may edit it |
| `parsed` | `bool` | its parse was accepted |
| `surveyed` | `bool` | `scope`, `arms` and `top` are filled |
| `scope` | `Vector[Intro]` | the names of the module's scope |
| `arms` | `Vector[Arm]` | its `$if` arms |
| `top` | `Vector[bool]` | per declaration, whether it stands at module scope |

### Book

```mach
pub rec Book {
    alloc:    *Allocator;
    ws:       *mach.lsp.project.Workspace;
    root:     *mach.lsp.project.Root;
    interner: *mach.base.intern.Interner;
    readings: *Reading;
    len:      u32;
    own:      u32;
    texts:    Vector[str];
    failed:   bool;
}
```

the modules one request reads names in

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*Allocator` | request allocator |
| `ws` | `*mach.lsp.project.Workspace` | the workspace |
| `root` | `*mach.lsp.project.Root` | the snapshot's root, nil for a standalone buffer |
| `interner` | `*mach.base.intern.Interner` | holds the names resolution bound |
| `readings` | `*Reading` | the modules, `len` of them, in snapshot order |
| `own` | `u32` | index of the request's own document |
| `texts` | `Vector[str]` | names copied out of sources, released with the book |
| `failed` | `bool` | memory ran out, so nothing the book answered can be relied on |

### OriginKind

```mach
pub def OriginKind: u8
```

what kind of thing introduced a name

### Origin

```mach
pub rec Origin {
    kind:   OriginKind;
    module: u32;
    name:   mach.base.source.Span;
}
```

one thing that may have introduced a name

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `OriginKind` | what introduced it |
| `module` | `u32` | index of the module that did |
| `name` | `mach.base.source.Span` | the introducing token, empty for ORIGIN_FILE |

### Use

```mach
pub rec Use {
    module: u32;
    name:   Name;
}
```

one written name of a book

| Field | Type | |
| :--- | :--- | :--- |
| `module` | `u32` | index of the module it is written in |
| `name` | `Name` | the name |

### Gap

```mach
pub rec Gap {
    module: u32;
    span:   mach.base.source.Span;
    path:   str;
}
```

a place that keeps a search from being complete

| Field | Type | |
| :--- | :--- | :--- |
| `module` | `u32` | index of the module it is in |
| `span` | `mach.base.source.Span` | the place |
| `path` | `str` | the imported path nothing loaded, borrowed from the book, nil when the module itself does not parse |

### Clash

```mach
pub def Clash: u8
```

why uses cannot take a name

## Functions

### open

```mach
pub fun open(ws: *mach.lsp.project.Workspace, alloc: *Allocator, an: *mach.lsp.analysis.Analyzed, uri: str) Book
```

the book of the project a request's document belongs to, or of the buffer alone

| Parameter | |
| :--- | :--- |
| `ws` | the workspace |
| `alloc` | request allocator |
| `an` | the document's analysis |
| `uri` | the document, borrowed |
| **returns** | the book, released with `close` |

### close

```mach
pub fun close(b: *Book)
```

release what the book owns

### uri_of

```mach
pub fun uri_of(b: *Book, m: u32) str
```

the URI of module `m`, or nil when it has none. borrowed from the book

### module_named

```mach
pub fun module_named(b: *Book, fqn: str) opt[u32]
```

the index of the module named `fqn`, or none when the project did not load one

### spelling

```mach
pub fun spelling(b: *Book, m: u32, span: mach.base.source.Span) str
```

`span` of module `m` as text the book keeps, or nil when memory ran out

### copy_text

```mach
pub fun copy_text(b: *Book, text: str) str
```

a copy of `text` the book keeps, or nil when memory ran out

### names_in

```mach
pub fun names_in(b: *Book, m: u32, want: str, out: *Vector[Name])
```

every name module `m` writes, or only those spelled `want`, in no particular order

The parse keeps both readings of `f[T](x)`, so one token can be listed as an expression and as
a type. Both read it by the same scope, so both have the same origins.

A field's name is not one of these: neither the member of a value, whose origins are none, nor
the operand of `$offset_of`, which is left out.

| Parameter | |
| :--- | :--- |
| `b` | the book |
| `m` | the module |
| `want` | the only spelling to list, nil for all |
| `out` | receives the names |

### name_at

```mach
pub fun name_at(b: *Book, m: u32, offset: usize) opt[Name]
```

the name of module `m` whose token holds `offset`, or none. of the readings of one token, one
with an origin is preferred

### is_offset_of

```mach
pub fun is_offset_of(b: *Book, m: u32, e: *mach.front.ast.expr.Expr) bool
```

whether expression `e` of module `m` is a `$offset_of` naming a field

### is_offset_word

```mach
pub fun is_offset_word(b: *Book, m: u32, eid: mach.front.ast.id.ExprId) bool
```

whether expression `eid` of module `m` is the field a `$offset_of` names

### modules_named

```mach
pub fun modules_named(b: *Book, m: u32, eid: mach.front.ast.id.ExprId, out: *Vector[u32])
```

the modules expression `eid` of module `m` names, none when it is a value

### expr_origins

```mach
pub fun expr_origins(b: *Book, m: u32, eid: mach.front.ast.id.ExprId, out: *Vector[Origin])
```

the origins of the name expression `eid` of module `m` writes, none for any other expression

### origins_of

```mach
pub fun origins_of(b: *Book, m: u32, n: Name, out: *Vector[Origin])
```

what may have introduced the name `n` of module `m`. none for a field, a tag case, a built-in
type, the project and directories an import's path goes through, and a name nothing introduces

| Parameter | |
| :--- | :--- |
| `b` | the book |
| `m` | the module `n` is written in |
| `n` | the name |
| `out` | receives the origins, each once |

### uses_to_rename

```mach
pub fun uses_to_rename(b: *Book, name: str, origins: *Vector[Origin], out: *Vector[Use])
```

every use of the names of `origins`, all spelled `name`, that must change with them

Where `$if` arms take a name from different places, a use after them has all those places as its
origins, and renaming one of them alone would leave the use without a name in some build. So the
origins of every use found join `origins`, until none is new.

| Parameter | |
| :--- | :--- |
| `b` | the book |
| `name` | the name being replaced |
| `origins` | what is renamed, extended in place |
| `out` | receives the uses, each token once |

### definition_of

```mach
pub fun definition_of(b: *Book, o: Origin) opt[*mach.front.ast.decl.Decl]
```

the declaration that defines scope name `o`, the first when `$if` arms hold several, or none
when it is only an alias

### uses_of_meaning

```mach
pub fun uses_of_meaning(b: *Book, m: u32, n: Name, origins: *Vector[Origin], out: *Vector[Use])
```

the uses that answer a list of references to the name `n` of module `m`, which `origins`
introduced: every use of what they mean, under any name, in every module of the book

An alias token is left out: the path beside it is the reference, and the alias is a name of the
importing file's own. A name for a module is that alone, so its uses are the ones of its file.

| Parameter | |
| :--- | :--- |
| `b` | the book |
| `m` | the module `n` is written in |
| `n` | the name asked about |
| `origins` | its origins |
| `out` | receives the uses, each token once |

### clash_in

```mach
pub fun clash_in(b: *Book, m: u32, uses: *Vector[Use], name: str) Clash
```

what keeps the uses of module `m` in `uses` from being spelled `name`

The rule for a local is wider than the scopes involved, and so refuses a few names that would
work. It never accepts one that would not.

### gap

```mach
pub fun gap(b: *Book, origins: *Vector[Origin], name: str) opt[Gap]
```

a place that may hold a use of `name` this book cannot show, or none

A module that does not parse has no tree to read all of. A module of the project that no
declared target reaches is not loaded at all, and an import that names one is where it shows.
Only a file that spells the name is a gap.

| Parameter | |
| :--- | :--- |
| `b` | the book |
| `origins` | what the name comes from |
| `name` | its spelling |

### has_arms

```mach
pub fun has_arms(b: *Book) bool
```

whether any module of the user's project has an `$if` arm, so that its targets may read it apart

### type_origins

```mach
pub fun type_origins(b: *Book, m: u32, eid: mach.front.ast.id.ExprId, out: *Vector[Origin])
```

the origins of the type expression `eid` of module `m` writes: a type operand of an intrinsic, or
the head of a literal. for a head that names a case too, the origins of its type

### is_fieldless

```mach
pub fun is_fieldless(b: *Book, m: u32, eid: mach.front.ast.id.ExprId) bool
```

whether expression `eid` of module `m` is written as something that has no fields: a comptime
path, a module, a type, a function, a pack, or the descriptor a `$each` over an intrinsic binds

