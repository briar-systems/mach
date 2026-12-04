[mach](../README.md) / [lsp](README.md) / **types**

# mach.lsp.types

pure helpers over sema's typing output

the feature layer reads per-expression types and the nominal back-link from a
record TypeId to its declaring module here, so the resolution rules live in one
place - and, being free of any session / project state, are unit-testable in
isolation. `project.mach` re-exports these through its own narrowed accessors so
no feature signature carries a `*sess.Session`.

Source: [`src/lsp/types.mach`](../../../src/lsp/types.mach)

Uses types from [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](../front/ast.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.lsp.positions`](positions.md), [`mach.type`](../type.md), [`mach.type.kind`](../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`Nominal`](#nominal) | `rec` | the declaration site a record / union / tag TypeId nominally refers to - the back-link a field feature follows from a value's type to the declaration whose fields it must walk |

| On `Nominal` | |
| :--- | :--- |
| [`nominal_of`](#nominal_of) | the declaration site a record / union TypeId nominally refers to, or none when `tid` is not a nominal type (a primitive, pointer, array, function, generic parameter, or a sentinel) |
| [`nominal_decl`](#nominal_decl) | the module-scope declaration in `a` that `n` names, or none when the Ast declares no rec / uni / tag of that name |

| Functions | |
| :--- | :--- |
| [`type_of`](#type_of) | the semantic type of expression `eid` in `sr`, or TYPE_NIL when `sr` is nil or `eid` is out of range |
| [`decl_type_of`](#decl_type_of) | the declared (or inferred) type of decl `did` in `sr`, or TYPE_NIL when `sr` is nil or `did` is out of range |
| [`type_ref_of`](#type_ref_of) | the semantic type an Ast type node denotes, or TYPE_NIL when `sr` is nil or `tid` is out of range |

---

## Nominal

```mach
pub rec Nominal {
    file: mach.base.source.FileId;
    name: mach.base.intern.StrId;
    kind: mach.type.kind.TypeKind;
}
```

the declaration site a record / union / tag TypeId nominally refers to -
the back-link a field feature follows from a value's type to the declaration
whose fields it must walk. the type table names a nominal by its declaring
file and its interned name; `nominal_decl` turns that into a DeclId against
the file's Ast. a generic instance resolves to its template

| Field | Type | |
| :--- | :--- | :--- |
| `file` | `mach.base.source.FileId` | FileId of the declaring source file |
| `name` | `mach.base.intern.StrId` | interned declaration name |
| `kind` | `mach.type.kind.TypeKind` | the resolved type kind (TYPE_REC, TYPE_UNI, TYPE_TAG, or TYPE_INSTANCE) |

### nominal_of

```mach
pub fun nominal_of(ti: *mach.type.TypeInterner, tid: mach.type.kind.TypeId) opt[Nominal]
```

the declaration site a record / union TypeId nominally refers to,
or none when `tid` is not a nominal type (a primitive, pointer, array, function,
generic parameter, or a sentinel). a pointer to a record is peeled to the record
first, so `*T` and `T` resolve to the same declaration - a field access through a
pointer reaches the same `rec` decl. a generic instance resolves to its template
declaration. this is the nominal back-link a field go-to-def / rename follows

| Parameter | |
| :--- | :--- |
| `ti` | the session's type interner |
| `tid` | the TypeId to resolve |
| **returns** | some(Nominal) for a nominal / instance type, none otherwise |

### nominal_decl

```mach
pub fun nominal_decl(a: *mach.front.ast.Ast, text: mach.lsp.positions.Text, itn: *mach.base.intern.Interner, n: Nominal) opt[mach.front.ast.id.DeclId]
```

the module-scope declaration in `a` that `n` names, or none when the Ast
declares no rec / uni / tag of that name. `a` and `text` must be the Ast and
text of `n.file`; the caller chooses them, since only it knows whether the
file is a loaded project module or the live buffer

| Parameter | |
| :--- | :--- |
| `a` | the declaring file's Ast |
| `text` | the declaring file's text |
| `itn` | the interner `n.name` was interned in |
| `n` | the nominal to find |
| **returns** | the DeclId, or none |

## Functions

### type_of

```mach
pub fun type_of(sr: *mach.front.sema.product.SemaResult, eid: mach.front.ast.id.ExprId) mach.type.kind.TypeId
```

the semantic type of expression `eid` in `sr`, or TYPE_NIL when `sr`
is nil or `eid` is out of range. the one read the feature layer makes against a
buffer's / module's SemaResult to learn an expression's type

| Parameter | |
| :--- | :--- |
| `sr` | the module's / buffer's SemaResult, or nil |
| `eid` | the expression id to type |
| **returns** | the expression's TypeId, or TYPE_NIL when unavailable |

### decl_type_of

```mach
pub fun decl_type_of(sr: *mach.front.sema.product.SemaResult, did: mach.front.ast.id.DeclId) mach.type.kind.TypeId
```

the declared (or inferred) type of decl `did` in `sr`, or
TYPE_NIL when `sr` is nil or `did` is out of range. the decl-keyed twin of
`type_of`, for typing a binding from its declaration rather than a use

| Parameter | |
| :--- | :--- |
| `sr` | the module's / buffer's SemaResult, or nil |
| `did` | the declaration id to type |
| **returns** | the declaration's TypeId, or TYPE_NIL when unavailable |

### type_ref_of

```mach
pub fun type_ref_of(sr: *mach.front.sema.product.SemaResult, tid: mach.front.ast.id.TypeId) mach.type.kind.TypeId
```

the semantic type an Ast type node denotes, or TYPE_NIL when `sr`
is nil or `tid` is out of range. the type-position twin of `type_of`: a cursor
on a written type (`var b: Box[i32];`, a field's declared type, a return type)
is neither an expression nor a declaration, and this is the only table that
carries what it resolved to

| Parameter | |
| :--- | :--- |
| `sr` | the module's / buffer's SemaResult, or nil |
| `tid` | the Ast type id to resolve |
| **returns** | the written type's TypeId, or TYPE_NIL when unavailable |

