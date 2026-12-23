[mach](../README.md) / [lsp](README.md) / **features**

# mach.lsp.features

offset -> id -> symbol queries over the editor resolve tables

the shared core of the language features (hover, definition, references,
rename, documentSymbol, completion). each starts from an `editor` buffer's
parsed `ast.Ast` and resolved `rslv.ResolveResult`, pivots on a byte offset
through `ast.offset_to_{expr,type}`, and reads the parallel side tables
(`expr_resolved` / `type_resolved` / `decl_symbol`) to recover the
`rslv.Symbol` a position references. this module owns that pivot and the
symbol-shaped helpers the per-feature renderers build on. the JSON shaping
lives in `server`.

scope: resolution is single-file (the editor resolves a buffer in isolation
with an empty dep set), so a reference to a locally declared symbol binds
fully - its decl is in this same Ast - while a reference imported through a
`use` resolves to a symbol whose `decl` lives in a dependency Ast this server
never loaded. those are reported as cross-module: hover still renders the
name and kind, but definition / references that need the decl span are
confined to symbols whose `origin` is this buffer's module.

Source: [`src/lsp/features.mach`](../../../src/lsp/features.mach)

Uses types from [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](../front/ast.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.front.ast.expr`](../front/ast/expr.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.resolve`](../front/resolve.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.session.module`](../session/module.md), [`mach.type`](../type.md).

| Type | | |
| :--- | :--- | :--- |
| [`SymbolRef`](#symbolref) | `rec` | a symbol a position references, joined with the location of the name token that referenced it |
| [`Slots`](#slots) | `rec` | a run of entries in one of a tree's tables |
| [`FieldRef`](#fieldref) | `rec` | a record / union field a cursor position references, before the field is typed |
| [`FieldKey`](#fieldkey) | `rec` | the cross-module identity of a record / union field - the nominal declaration site of its record (`origin`, `decl`) paired with the field name as bytes in the declaring module's source |
| [`Host`](#host) | `def` | what the type of an expression a field is read from says about a keyed record |

| Functions | |
| :--- | :--- |
| [`expr_symbol`](#expr_symbol) | the symbol expression `eid` names under the build target |
| [`type_symbol`](#type_symbol) | the symbol type node `tid` names under the build target, as `expr_symbol` answers for an expression |
| [`ref_at`](#ref_at) | the symbol referenced at a byte offset, or none when no resolved expression or type name covers it |
| [`param_type_at`](#param_type_at) | the written type of the function parameter whose binding name holds `offset` in decl `did`, or TYPE_NIL |
| [`generics_of`](#generics_of) | the generic parameters of a declaration in its tree's generic name table, none for a declaration that takes none |
| [`binding_name_span`](#binding_name_span) | the binding name span of a SYM_PARAM / SYM_GENERIC symbol (looked up by its (decl, slot) in the owning decl), or none |
| [`symbol_is_local`](#symbol_is_local) | whether `sid`'s decl is owned by `own` (this buffer's module) and so addressable in this Ast |
| [`definition_kind_of`](#definition_kind_of) | the kind a symbol was declared as |
| [`symbol_denotes_fun`](#symbol_denotes_fun) | whether symbol `sid` in `rr` names the function declared at (`origin`, `decl`) as `canon` |
| [`module_scope`](#module_scope) | every declaration at the buffer's module scope in source order, those in every arm of a module-level `$if` among them, whichever arm the build takes, and the `$if` itself before its arms (`ast.module_scope`) |
| [`scope_decl_at`](#scope_decl_at) | the declaration of `scope` whose span holds `offset`, or DECL_NIL |
| [`symbol`](#symbol) | the Symbol for a SymbolId, or none when out of range |
| [`decl_span_of`](#decl_span_of) | the full declaration span of a local symbol's decl, or none when the decl id is absent / out of range |
| [`decl_name_span_of`](#decl_name_span_of) | the span of a local symbol's declared name identifier (the selection range for go-to-definition / documentSymbol), or none |
| [`definition_name_span`](#definition_name_span) | the span go-to-definition should land on for a local symbol - the binding name |
| [`decl_name_span`](#decl_name_span) | the name identifier span of a decl node, or none for a decl without a single name (use / fwd / comptime / error) |
| [`decl_name_of`](#decl_name_of) | the name token of a declaration, empty for one with no name of its own |
| [`signature_span`](#signature_span) | the byte span of a local symbol's declaration header - the text to render on hover |
| [`doc_span_of`](#doc_span_of) | the first-class doc-block span the parser attached to a local symbol's declaration (`Decl.doc`) - the `#`-comment run directly above the decl, or the comment trailing a decl, with its `#[...]` attribute lines excluded, or none |
| [`field_doc_desc`](#field_doc_desc) | the description span of the component in the record / union doc block `doc` whose component name matches the field name `field_name` - scanned through `front/doc.mach`'s component cursor, comparing each component's `name_span` bytes against the field-name bytes |
| [`component_desc_named`](#component_desc_named) | the description a doc block gives for one of a declaration's named parts |
| [`kind_label`](#kind_label) | a human-readable label for a symbol kind, for hover rendering |
| [`lsp_symbol_kind`](#lsp_symbol_kind) | the LSP SymbolKind number for a symbol kind (documentSymbol) |
| [`lsp_completion_kind`](#lsp_completion_kind) | the LSP CompletionItemKind number for a symbol kind |
| [`expr_ref_span`](#expr_ref_span) | the name span of expr `eid` when it resolves to `target`, or none |
| [`type_ref_span`](#type_ref_span) | the name span of type `tid` when it resolves to `target`, or none |
| [`completion_candidate`](#completion_candidate) | whether symbol `sid` should be offered as a top-level completion, i.e. a name a statement/expression position could reference |
| [`decl_ref_span`](#decl_ref_span) | the name span of decl `did` when its declared symbol is `target`, or none |
| [`import_leaf_span`](#import_leaf_span) | the byte span of the final dotted segment of import `path` (the leaf component that names the imported symbol), or the whole span for a single-segment path |
| [`import_ref_span`](#import_ref_span) | the leaf-name span of import decl `did` (a `use` or `fwd`) when it imports `target`, or none |
| [`span_text_equals`](#span_text_equals) | true when the bytes of `span` in `file` exactly equal the identifier `name` |
| [`name_span_of_expr`](#name_span_of_expr) | the span of the name an expression writes - the member name for a member access, the token for a name or literal, the whole expression otherwise |
| [`token_span_of_expr`](#token_span_of_expr) | the token of a token-backed expression (a name or a literal), or none |
| [`multiline_string`](#multiline_string) | the token of a multiline string, the run of lines led by `\\` that mach's lexer reads as one string literal, or none for any other expression |
| [`text_span_of_expr`](#text_span_of_expr) | the span an expression's own text occupies: its token for a name or a literal, its whole extent otherwise |
| [`field_ref_at`](#field_ref_at) | the record / union field a byte offset references through a member access or a struct-literal field name, or none |
| [`field_decl_span`](#field_decl_span) | the name span of the field declared in `decl_a` (its rec / uni field range `[fields_start, fields_start + fields_len)` in `decl_a.typed_names`) whose name bytes equal the referencing token `query` in `query_file`, or none when no field matches |
| [`field_decl_self_at`](#field_decl_self_at) | the name span of the rec / uni field whose own declaration name covers `offset`, or none |
| [`field_ref_span_at`](#field_ref_span_at) | the field-name span of expr `eid` in module (`a`, `sr`) when it references the keyed field, or none |
| [`host_of`](#host_of) | what expression `eid`'s type is to the keyed record |
| [`collect_field_sites`](#collect_field_sites) | list every use of the keyed field in module (`a`, `sr`): each member access or struct literal init whose host type peels to the keyed record |
| [`doc_component_name_span`](#doc_component_name_span) | the byte span to rewrite when a doc component's name is renamed - the component in doc block `doc` (within `source`) whose name matches the binding `query` (in `qf`), narrowed to the exact identifier token a rename replaces |
| [`span_bytes_equal`](#span_bytes_equal) | true when the bytes of `sa` in `fa` exactly equal the bytes of `sb` in `fb` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `HOST_UNKNOWN` | `Host` | `0` | it says nothing: the expression has no type here, or one only an instance gives it |
| `HOST_KEYED` | `Host` | `1` | it is the keyed record, by value or through a pointer |
| `HOST_OTHER` | `Host` | `2` | it is something else |

## Types

### SymbolRef

```mach
pub rec SymbolRef {
    sym_id:    mach.front.resolve.SymbolId;
    name_span: mach.base.source.Span;
    local:     bool;
}
```

a symbol a position references, joined with the location of the
name token that referenced it

| Field | Type | |
| :--- | :--- | :--- |
| `sym_id` | `mach.front.resolve.SymbolId` | SymbolId into the ResolveResult symbol table |
| `name_span` | `mach.base.source.Span` | byte span of the referencing name token (the IDENT / type name) |
| `local` | `bool` | true when the symbol's decl lives in this buffer's Ast (origin is this module), false for a cross-module `use`d / imported symbol |

### Slots

```mach
pub rec Slots {
    start: u32;
    len:   u32;
}
```

a run of entries in one of a tree's tables

| Field | Type | |
| :--- | :--- | :--- |
| `start` | `u32` | index of the first |
| `len` | `u32` | how many |

### FieldRef

```mach
pub rec FieldRef {
    host:      mach.front.ast.id.ExprId;
    name_span: mach.base.source.Span;
}
```

a record / union field a cursor position references, before the field
is typed. name resolution leaves a value-field access unbound (`expr_resolved`
is SYMBOL_NIL for a MEMBER node), so this is the type-driven parallel to
`SymbolRef`: the feature layer resolves it to a field declaration through a
TypeId rather than the symbol table. `host` is the expression whose semantic
type names the record / union the field belongs to - the receiver for a member
access `foo.bar`, the struct literal itself for `T{ bar: ... }` (whose inferred
type is the record). the caller types `host`, peels it to a record site, then
matches `name_span` against the site's fields

| Field | Type | |
| :--- | :--- | :--- |
| `host` | `mach.front.ast.id.ExprId` | expression id to type (member receiver, or the struct literal itself) |
| `name_span` | `mach.base.source.Span` | byte span of the referenced field-name token (`.bar` / `bar`) |

### FieldKey

```mach
pub rec FieldKey {
    origin:     mach.session.module.StableModuleId;
    decl:       mach.front.ast.id.DeclId;
    file:       mach.base.source.FileId;
    name:       mach.base.intern.StrId;
    decl_file:  *mach.base.source.SourceFile;
    field_name: mach.base.source.Span;
}
```

the cross-module identity of a record / union field - the nominal
declaration site of its record (`origin`, `decl`) paired with the field name as
bytes in the declaring module's source. the field-reference / field-rename walk
carries it across every loaded module: a member access or struct-literal init
names this field iff its host expression's type peels to the keyed record and the
referenced name bytes equal the keyed field name. the name is held as a file +
span (not interned) because a field has no Symbol and so no StrId

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.StableModuleId` | ModuleId of the module declaring the record / union |
| `decl` | `mach.front.ast.id.DeclId` | DeclId of the rec / uni declaration in `origin`'s Ast |
| `decl_file` | `*mach.base.source.SourceFile` | SourceFile backing the declaring module (the field-name bytes) |
| `field_name` | `mach.base.source.Span` | byte span of the field's declared name in `decl_file` |

### Host

```mach
pub def Host: u8
```

what the type of an expression a field is read from says about a keyed record

## Functions

### expr_symbol

```mach
pub fun expr_symbol(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, sr: *mach.front.sema.product.SemaResult, eid: mach.front.ast.id.ExprId) mach.front.resolve.SymbolId
```

the symbol expression `eid` names under the build target

| Parameter | |
| :--- | :--- |
| `a` | the module's Ast |
| `rr` | its resolution |
| `sr` | its typing, nil when it did not run |
| `eid` | the expression |
| **returns** | the symbol, SYMBOL_NIL when resolution bound none in the table |

### type_symbol

```mach
pub fun type_symbol(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, sr: *mach.front.sema.product.SemaResult, tid: mach.front.ast.id.TypeId) mach.front.resolve.SymbolId
```

the symbol type node `tid` names under the build target, as `expr_symbol` answers for an
expression

### ref_at

```mach
pub fun ref_at(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, sr: *mach.front.sema.product.SemaResult, own: mach.session.module.StableModuleId, file: *mach.base.source.SourceFile, offset: usize) opt[SymbolRef]
```

the symbol referenced at a byte offset, or none when no resolved
expression or type name covers it. prefers the tightest expression. falls
back to a type-name position (a type annotation, return type, field type)

| Parameter | |
| :--- | :--- |
| `a` | the buffer's parsed Ast |
| `rr` | the buffer's ResolveResult side tables |
| `sr` | the buffer's typing, nil when it did not run |
| `own` | this buffer's module id (Symbol.origin equals it for local symbols) |
| `offset` | byte offset into the buffer |
| **returns** | some(SymbolRef) for a resolved position, or none |

### param_type_at

```mach
pub fun param_type_at(a: *mach.front.ast.Ast, did: mach.front.ast.id.DeclId, offset: usize) mach.front.ast.id.TypeId
```

the written type of the function parameter whose binding name holds `offset`
in decl `did`, or TYPE_NIL. a parameter carries no Decl node, so neither the
decl nor the expr side tables can answer for a cursor on its name

### generics_of

```mach
pub fun generics_of(d: *mach.front.ast.decl.Decl) Slots
```

the generic parameters of a declaration in its tree's generic name table, none for a
declaration that takes none

### binding_name_span

```mach
pub fun binding_name_span(a: *mach.front.ast.Ast, sym: *mach.front.resolve.Symbol) opt[mach.base.source.Span]
```

the binding name span of a SYM_PARAM / SYM_GENERIC symbol
(looked up by its (decl, slot) in the owning decl), or none. lets the
references / rename walk include a param / generic's binding site, which the
expr / type / decl side tables never record. value parameters belong to a
function. generics may belong to a function, record, or union

| Parameter | |
| :--- | :--- |
| `a` | the Ast holding the declaration |
| `sym` | the param / generic symbol whose binding span is wanted |
| **returns** | some(name span) of the binding, or none |

### symbol_is_local

```mach
pub fun symbol_is_local(rr: *mach.front.resolve.ResolveResult, own: mach.session.module.StableModuleId, sid: mach.front.resolve.SymbolId) bool
```

whether `sid`'s decl is owned by `own` (this buffer's
module) and so addressable in this Ast. primitives and imported / used
symbols originate elsewhere

### definition_kind_of

```mach
pub fun definition_kind_of(sym: *mach.front.resolve.Symbol) mach.front.resolve.SymKind
```

the kind a symbol was declared as

A `use` binding's own kind is only SYM_IMPORTED. What it was imported as rides
`definition_kind`. Every discriminator on "what is this really" has to ask here.

| Parameter | |
| :--- | :--- |
| `sym` | the symbol |
| **returns** | the declaring kind |

### symbol_denotes_fun

```mach
pub fun symbol_denotes_fun(rr: *mach.front.resolve.ResolveResult, sid: mach.front.resolve.SymbolId, origin: mach.session.module.StableModuleId,
    decl: mach.front.ast.id.DeclId, canon: mach.base.intern.StrId) bool
```

whether symbol `sid` in `rr` names the function declared at (`origin`, `decl`) as `canon`

a DeclId alone is enough only for a module that can see the declaration. A `use`d symbol
carries its referent's origin but no DeclId of its own, so a decl-keyed test reports that
no module importing a function calls it, which is every caller outside its own file. The
interned canonical name is the identity those bindings do carry, and it is
comparable across a project because every module in a root shares one interner.

Kind is part of the test because a canonical name is not unique on its own: a
record and a function can share one.

| Parameter | |
| :--- | :--- |
| `rr` | the module's resolve side tables |
| `sid` | the symbol to test |
| `origin` | ModuleId declaring the target |
| `decl` | DeclId of the target in `origin`'s Ast |
| `canon` | the target's interned canonical name |
| **returns** | true when `sid` names that declaration |

### module_scope

```mach
pub fun module_scope(a: *mach.front.ast.Ast, alloc: *Allocator) res[Vector[mach.front.ast.id.DeclId], std.allocator.Error]
```

every declaration at the buffer's module scope in source order, those in every
arm of a module-level `$if` among them, whichever arm the build takes, and the
`$if` itself before its arms (`ast.module_scope`). a declaration in a body is
not one

| Parameter | |
| :--- | :--- |
| `a` | the buffer's parsed Ast |
| `alloc` | the allocator the list grows in |
| **returns** | the declarations, released with the list's own `dnit`, or the allocator's refusal |

### scope_decl_at

```mach
pub fun scope_decl_at(a: *mach.front.ast.Ast, scope: *Vector[mach.front.ast.id.DeclId], offset: usize) mach.front.ast.id.DeclId
```

the declaration of `scope` whose span holds `offset`, or DECL_NIL. module-scope
declarations do not nest but in a `$if`, which declares nothing of its own and
is never the answer

| Parameter | |
| :--- | :--- |
| `a` | the buffer's parsed Ast |
| `scope` | its module-scope declarations, from `module_scope` |
| `offset` | a byte offset in the buffer's analyzed text |
| **returns** | the DeclId, or DECL_NIL when no declaration covers the offset |

### symbol

```mach
pub fun symbol(rr: *mach.front.resolve.ResolveResult, sid: mach.front.resolve.SymbolId) opt[*mach.front.resolve.Symbol]
```

the Symbol for a SymbolId, or none when out of range

| Parameter | |
| :--- | :--- |
| `rr` | the ResolveResult holding the symbol table |
| `sid` | symbol id to look up |
| **returns** | some(*Symbol) into rr.symbols, or none |

### decl_span_of

```mach
pub fun decl_span_of(a: *mach.front.ast.Ast, sym: *mach.front.resolve.Symbol) opt[mach.base.source.Span]
```

the full declaration span of a local symbol's decl, or none
when the decl id is absent / out of range. drives go-to-definition

| Parameter | |
| :--- | :--- |
| `a` | the Ast owning the decl |
| `sym` | the symbol whose decl span is wanted |
| **returns** | some(span) of the decl, or none |

### decl_name_span_of

```mach
pub fun decl_name_span_of(a: *mach.front.ast.Ast, sym: *mach.front.resolve.Symbol) opt[mach.base.source.Span]
```

the span of a local symbol's declared name identifier (the
selection range for go-to-definition / documentSymbol), or none. for a decl
the resolver attached the symbol to, the symbol's name lives at a known span
within the decl node

| Parameter | |
| :--- | :--- |
| `a` | the Ast owning the decl |
| `sym` | the symbol whose name span is wanted |
| **returns** | some(span) of the name identifier, or none |

### definition_name_span

```mach
pub fun definition_name_span(a: *mach.front.ast.Ast, sym: *mach.front.resolve.Symbol) opt[mach.base.source.Span]
```

the span go-to-definition should land on for a local
symbol - the binding name. for a param / generic this is its binding site in
the function signature. for every other symbol it is the decl's name. none
when the symbol has no addressable binding in this Ast

| Parameter | |
| :--- | :--- |
| `a` | the Ast owning the symbol's declaration |
| `sym` | the symbol whose definition span is wanted |
| **returns** | some(span) of the binding name, or none |

### decl_name_span

```mach
pub fun decl_name_span(d: *mach.front.ast.decl.Decl) opt[mach.base.source.Span]
```

the name identifier span of a decl node, or none for a decl
without a single name (use / fwd / comptime / error)

### decl_name_of

```mach
pub fun decl_name_of(d: *mach.front.ast.decl.Decl) mach.base.source.Span
```

the name token of a declaration, empty for one with no name of its own

### signature_span

```mach
pub fun signature_span(a: *mach.front.ast.Ast, file: *mach.base.source.SourceFile, sym: *mach.front.resolve.Symbol) opt[mach.base.source.Span]
```

the byte span of a local symbol's declaration header - the
text to render on hover. for a function with a body it runs from the decl
start to the end of its signature, so the parameter list and return type
show without the body or the space before it. for every other decl it is the
whole decl span. none when the decl id is absent / out of range

| Parameter | |
| :--- | :--- |
| `a` | the Ast owning the decl |
| `sym` | the symbol whose signature span is wanted |
| **returns** | some(span) of the header text, or none |

### doc_span_of

```mach
pub fun doc_span_of(a: *mach.front.ast.Ast, sym: *mach.front.resolve.Symbol) opt[mach.base.source.Span]
```

the first-class doc-block span the parser attached to a local
symbol's declaration (`Decl.doc`) - the `#`-comment run directly above the
decl, or the comment trailing a decl, with its `#[...]` attribute lines excluded, or none. the attribute-aware
replacement for the old source line-scan: it carries no `#[attr]` bytes, so the
rendered doc never folds in attribute syntax. none for a param / generic (which
carry no Decl node), a decl with no docstring (empty `doc` span), or an absent /
out-of-range decl

| Parameter | |
| :--- | :--- |
| `a` | the Ast owning the decl |
| `sym` | the symbol whose doc block is wanted |
| **returns** | some(span) covering the doc block within the file text, or none |

### field_doc_desc

```mach
pub fun field_doc_desc(source: str, doc: mach.base.source.Span, field_name: mach.base.source.Span) opt[mach.base.source.Span]
```

the description span of the component in the record / union doc
block `doc` whose component name matches the field name `field_name` - scanned
through `front/doc.mach`'s component cursor, comparing each component's `name_span`
bytes against the field-name bytes. both spans index into the declaring module's
`source`, since the doc block and the field declaration share that file. none
when the doc block has no matching component, no component block at all, or an
empty matching description

| Parameter | |
| :--- | :--- |
| `source` | the declaring module's source text (both spans point into it) |
| `doc` | the record / union declaration's `Decl.doc` span |
| `field_name` | the field's declared-name span in `source` |
| **returns** | some(description span) for the matching component, or none |

### component_desc_named

```mach
pub fun component_desc_named(source: str, doc: mach.base.source.Span, name: str, is_generic: bool) opt[mach.base.source.Span]
```

the description a doc block gives for one of a declaration's named parts

`field_doc_desc` answers the same question for a field, whose name it already
holds as a span into the same source. A parameter or a generic is reached from
a resolved Symbol instead, where the name is an interned string rather than a
span, and where the component head may carry syntax the name does not: the
spec writes a generic as `[T]` and a comptime parameter as `$order`. Both are
stripped before comparing, so a doc block spelled the way the spec asks for is
still found by a lookup that only knows the binding's name.

| Parameter | |
| :--- | :--- |
| `source` | the declaring module's source text (the doc block points into it) |
| `doc` | the owning decl's `Decl.doc` span |
| `name` | the binding's name as resolution knows it |
| `is_generic` | true to read the bracket form `# [T]:` |
| **returns** | some(description span) for the matching component, or none |

### kind_label

```mach
pub fun kind_label(kind: mach.front.resolve.SymKind) str
```

a human-readable label for a symbol kind, for hover rendering

| Parameter | |
| :--- | :--- |
| `kind` | a rslv.SYM_* value |
| **returns** | a short lowercase keyword-like label |

### lsp_symbol_kind

```mach
pub fun lsp_symbol_kind(kind: mach.front.resolve.SymKind) i64
```

the LSP SymbolKind number for a symbol kind (documentSymbol).
12 = Function, 23 = Struct, 10 = Enum, 13 = Variable, 14 = Constant,
26 = TypeParameter, 5 = Method, 8 = Field, 2 = Module, 6 = Property

| Parameter | |
| :--- | :--- |
| `kind` | a rslv.SYM_* value |
| **returns** | the LSP SymbolKind code |

### lsp_completion_kind

```mach
pub fun lsp_completion_kind(kind: mach.front.resolve.SymKind) i64
```

the LSP CompletionItemKind number for a symbol kind.
3 = Function, 22 = Struct, 13 = Enum, 6 = Variable, 21 = Constant,
25 = TypeParameter, 9 = Module, 5 = Field

| Parameter | |
| :--- | :--- |
| `kind` | a rslv.SYM_* value |
| **returns** | the LSP CompletionItemKind code |

### expr_ref_span

```mach
pub fun expr_ref_span(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, eid: mach.front.ast.id.ExprId, target: mach.front.resolve.SymbolId) opt[mach.base.source.Span]
```

the name span of expr `eid` when it resolves to `target`, or
none. used to enumerate every reference to a symbol (references / rename):
the server walks all expr ids and collects the spans this returns

| Parameter | |
| :--- | :--- |
| `a` | the Ast holding the expr |
| `rr` | the ResolveResult side tables |
| `eid` | expr id to test |
| `target` | the symbol every reference must resolve to |
| **returns** | some(name span) when eid references target in some build of the code, or none |

### type_ref_span

```mach
pub fun type_ref_span(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, tid: mach.front.ast.id.TypeId, target: mach.front.resolve.SymbolId, file: *mach.base.source.SourceFile) opt[mach.base.source.Span]
```

the name span of type `tid` when it resolves to `target`, or
none. the type-position analogue of expr_ref_span

| Parameter | |
| :--- | :--- |
| `a` | the Ast holding the type |
| `rr` | the ResolveResult side tables |
| `tid` | type id to test |
| `target` | the symbol every reference must resolve to |
| `file` | the source file backing the type's path |
| **returns** | some(name span) when tid references target in some build of the code, or none |

### completion_candidate

```mach
pub fun completion_candidate(rr: *mach.front.resolve.ResolveResult, sid: mach.front.resolve.SymbolId) bool
```

whether symbol `sid` should be offered as a top-level
completion, i.e. a name a statement/expression position could reference. the
editor resolves a single file with no exposed scope chain, so completion
offers the file's module-level declarations, its `use` aliases and imports,
and the primitive type names - not lexically scoped locals, which need the
resolver's scope stack. duplicate-name symbols are deduped by the caller

| Parameter | |
| :--- | :--- |
| `rr` | the ResolveResult holding the symbol table |
| `sid` | symbol id to test |
| **returns** | true when the symbol is a top-level completion candidate |

### decl_ref_span

```mach
pub fun decl_ref_span(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, did: mach.front.ast.id.DeclId, target: mach.front.resolve.SymbolId) opt[mach.base.source.Span]
```

the name span of decl `did` when its declared symbol is
`target`, or none. lets the references / rename walk include the declaration
site itself, which the expr / type side tables never record (a decl binds its
name through `decl_symbol`, not `expr_resolved`)

| Parameter | |
| :--- | :--- |
| `a` | the Ast holding the decl |
| `rr` | the ResolveResult side tables |
| `did` | decl id to test |
| `target` | the symbol the decl must declare |
| **returns** | some(name span) when did declares target, or none |

### import_leaf_span

```mach
pub fun import_leaf_span(file: *mach.base.source.SourceFile, path: mach.base.source.Span) mach.base.source.Span
```

the byte span of the final dotted segment of import `path`
(the leaf component that names the imported symbol), or the whole span for a
single-segment path. mirrors the resolver's own leaf computation so a
cross-file rename can rewrite an imported name inside a `use` / `fwd` path
without touching its module prefix or an alias

| Parameter | |
| :--- | :--- |
| `file` | the source file backing the path span |
| `path` | byte span covering the dotted import path |
| **returns** | the leaf segment span |

### import_ref_span

```mach
pub fun import_ref_span(a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, did: mach.front.ast.id.DeclId, target: mach.front.resolve.SymbolId, file: *mach.base.source.SourceFile) opt[mach.base.source.Span]
```

the leaf-name span of import decl `did` (a `use` or `fwd`)
when it imports `target`, or none. the resolver binds a single-symbol import
under the path's leaf and records the imported symbol in `decl_symbol`, but
`decl_name_span` has no name for an import decl, so this recovers the leaf the
references / rename walk must include to keep an importer compiling

| Parameter | |
| :--- | :--- |
| `a` | the Ast holding the decl |
| `rr` | the ResolveResult side tables |
| `did` | decl id to test |
| `target` | the symbol the import must bind |
| `file` | the source file backing the import path |
| **returns** | some(leaf span) when did imports target, or none |

### span_text_equals

```mach
pub fun span_text_equals(file: *mach.base.source.SourceFile, span: mach.base.source.Span, name: str) bool
```

true when the bytes of `span` in `file` exactly equal the
identifier `name`

| Parameter | |
| :--- | :--- |
| `file` | the source file backing the span |
| `span` | byte span to compare |
| `name` | identifier text to match |
| **returns** | true on an exact byte match |

### name_span_of_expr

```mach
pub fun name_span_of_expr(e: *mach.front.ast.expr.Expr) mach.base.source.Span
```

the span of the name an expression writes - the member name for a
member access, the token for a name or literal, the whole expression
otherwise. what a client should highlight for a reference, and the only name
an unresolved expression has

| Parameter | |
| :--- | :--- |
| `e` | the expression |
| **returns** | its name span |

### token_span_of_expr

```mach
pub fun token_span_of_expr(e: *mach.front.ast.expr.Expr) opt[mach.base.source.Span]
```

the token of a token-backed expression (a name or a literal), or none

An expression's `span` is its visual extent, grouping parentheses included,
so `(x)` spans three bytes while its name is one. The token is what the
expression's text is read through.

| Parameter | |
| :--- | :--- |
| `e` | the expression |
| **returns** | some(its token) for the seven token-backed kinds, none for any other |

### multiline_string

```mach
pub fun multiline_string(a: *mach.front.ast.Ast, text: str, eid: mach.front.ast.id.ExprId) opt[mach.base.source.Span]
```

the token of a multiline string, the run of lines led by `\\` that mach's lexer
reads as one string literal, or none for any other expression

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `text` | the source the tree's spans index |
| `eid` | the expression |

### text_span_of_expr

```mach
pub fun text_span_of_expr(e: *mach.front.ast.expr.Expr) mach.base.source.Span
```

the span an expression's own text occupies: its token for a name or a
literal, its whole extent otherwise

| Parameter | |
| :--- | :--- |
| `e` | the expression |
| **returns** | the token when there is one, else the expression's span |

### field_ref_at

```mach
pub fun field_ref_at(a: *mach.front.ast.Ast, offset: usize) opt[FieldRef]
```

the record / union field a byte offset references through a member
access or a struct-literal field name, or none. the type-driven pivot for
go-to-definition on fields: `expr_resolved` never binds a value-field access, so
this recovers the field name and the expression whose type names the field's
record directly from the syntax. it is consulted only when the symbol-table
pivot (`ref_at`) finds nothing, so an ordinary symbol still wins. pure over the
Ast - the actual field-decl lookup needs types and runs in the caller via
`field_decl_span`

| Parameter | |
| :--- | :--- |
| `a` | the buffer's parsed Ast |
| `offset` | byte offset into the buffer |
| **returns** | some(FieldRef) on a field-name position, or none |

### field_decl_span

```mach
pub fun field_decl_span(decl_a: *mach.front.ast.Ast, decl_file: *mach.base.source.SourceFile, fields_start: u32, fields_len: u32, query_file: *mach.base.source.SourceFile, query: mach.base.source.Span) opt[mach.base.source.Span]
```

the name span of the field declared in `decl_a` (its rec / uni
field range `[fields_start, fields_start + fields_len)` in `decl_a.typed_names`)
whose name bytes equal the referencing token `query` in `query_file`, or none
when no field matches. pure and session-free - the field-decl locator the
go-to-definition path drives once a value's type has been resolved to its record
site. comparing bytes across the two files lets the receiver and the declaration
live in different modules

| Parameter | |
| :--- | :--- |
| `decl_a` | the declaring module's Ast (its typed_names hold the fields) |
| `decl_file` | the SourceFile backing `decl_a` (field-name bytes) |
| `fields_start` | start index of the field range in `decl_a.typed_names` |
| `fields_len` | number of fields |
| `query_file` | the SourceFile backing the referencing token |
| `query` | byte span of the referenced field name |
| **returns** | some(field name span in `decl_a`), or none |

### field_decl_self_at

```mach
pub fun field_decl_self_at(decl_a: *mach.front.ast.Ast, fields_start: u32, fields_len: u32, offset: usize) opt[mach.base.source.Span]
```

the name span of the rec / uni field whose own declaration
name covers `offset`, or none. resolves the field's declaration
site to itself (go-to-definition on a field where it is declared). scans the
field range `[fields_start, fields_start + fields_len)` in `decl_a.typed_names`

| Parameter | |
| :--- | :--- |
| `decl_a` | the Ast holding the field declarations |
| `fields_start` | start index of the field range in `decl_a.typed_names` |
| `fields_len` | number of fields |
| `offset` | byte offset into the declaring module's source |
| **returns** | some(field name span) when the offset is on a field name, or none |

### field_ref_span_at

```mach
pub fun field_ref_span_at(a: *mach.front.ast.Ast, sr: *mach.front.sema.product.SemaResult, ti: *mach.type.TypeInterner, eid: mach.front.ast.id.ExprId, qf: *mach.base.source.SourceFile, key: FieldKey) opt[mach.base.source.Span]
```

the field-name span of expr `eid` in module (`a`, `sr`) when
it references the keyed field, or none. the field analogue of `expr_ref_span`:
resolution never binds a value-field access, so a field reference is recovered
by typing the host expression and peeling it to its record's nominal site rather
than reading a Symbol. two expression shapes name a field:
  - a member access `obj.field`: types the receiver `member.object` and, when
    that peels to the keyed record and the member name bytes equal the field
    name, yields the member name span.
  - a struct literal `T{ field: ... }`: types the literal itself and, when that
    peels to the keyed record, yields the matching init-name span.
the host type is read from `sr` (the module's SemaResult) and peeled through the
session type interner `ti`, so a field reached through `*T` or a generic instance
of the record matches the same key. pure over (`a`, `sr`, `ti`) - the caller
walks `[0, a.exprs.len)` feeding the spans this returns to a sink

| Parameter | |
| :--- | :--- |
| `a` | the module's parsed Ast |
| `sr` | the module's SemaResult (per-expr typing) |
| `ti` | the session type interner (for nominal peeling) |
| `eid` | the expr id to test |
| `qf` | the SourceFile backing `a` (the referenced name bytes) |
| `key` | the field identity to match |
| **returns** | some(name span) when `eid` references the keyed field, or none |

### host_of

```mach
pub fun host_of(sr: *mach.front.sema.product.SemaResult, ti: *mach.type.TypeInterner, eid: mach.front.ast.id.ExprId, key: FieldKey) Host
```

what expression `eid`'s type is to the keyed record. an instance of a generic record is that
record, and a pointer is read through once (`nominal_of`)

### collect_field_sites

```mach
pub fun collect_field_sites(a: *mach.front.ast.Ast, sr: *mach.front.sema.product.SemaResult, ti: *mach.type.TypeInterner, qf: *mach.base.source.SourceFile, key: FieldKey, out: *Vector[mach.base.source.Span]) bool
```

list every use of the keyed field in module (`a`, `sr`): each member access or struct literal
init whose host type peels to the keyed record. the field's own declaration is not one

| Parameter | |
| :--- | :--- |
| `a` | the module's Ast |
| `sr` | the module's SemaResult |
| `ti` | the session type interner |
| `qf` | the SourceFile backing `a` |
| `key` | the field identity |
| `out` | receives the name tokens |
| **returns** | false when memory ran out |

### doc_component_name_span

```mach
pub fun doc_component_name_span(source: str, doc: mach.base.source.Span, qf: *mach.base.source.SourceFile, query: mach.base.source.Span, is_generic: bool) opt[mach.base.source.Span]
```

the byte span to rewrite when a doc component's name is
renamed - the component in doc block `doc` (within `source`) whose name matches
the binding `query` (in `qf`), narrowed to the exact identifier token a rename
replaces. for a field or value parameter the component head is `# <name>:` and
the whole component `name_span` is the identifier, so it is returned as-is. for a
generic the component head keeps its syntactic `# [T]:` bracket form (see
`mach.front.doc`), so the returned span is the inner `T` only - the brackets
are preserved. none when no component matches, or (for a generic) the matched
component carries no bracketed identifier. matching compares the inner identifier
against `query` so a `# [T]:` head matches the generic named `T`

| Parameter | |
| :--- | :--- |
| `source` | the declaring module's source text (the doc block points into it) |
| `doc` | the owning decl's `Decl.doc` span |
| `qf` | the SourceFile backing `query` |
| `query` | byte span of the field / param / generic binding name |
| `is_generic` | true to match / rewrite the bracket form `# [T]:` |
| **returns** | some(span to rewrite) for the matching component, or none |

### span_bytes_equal

```mach
pub fun span_bytes_equal(fa: *mach.base.source.SourceFile, sa: mach.base.source.Span, fb: *mach.base.source.SourceFile, sb: mach.base.source.Span) bool
```

true when the bytes of `sa` in `fa` exactly equal the bytes of
`sb` in `fb`. the cross-file identifier compare the field-decl locator matches a
field name against the referencing token with - the two may sit in different
source files (a field declared in a dependency, referenced in the buffer)

| Parameter | |
| :--- | :--- |
| `fa` | source file backing span `sa` |
| `sa` | byte span in `fa` |
| `fb` | source file backing span `sb` |
| `sb` | byte span in `fb` |
| **returns** | true on an exact byte-for-byte match |

