[mach](../../README.md) / [front](../README.md) / [ast](README.md) / **expr**

# mach.front.ast.expr

the expression nodes of the syntax tree and the operators they carry

Source: [`src/front/ast/expr.mach`](../../../../src/front/ast/expr.mach)

Uses types from [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast.id`](id.md), [`mach.type.kind`](../../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`ExprKind`](#exprkind) | `def` |  |
| [`BinOp`](#binop) | `def` |  |
| [`UnOp`](#unop) | `def` |  |
| [`ByteRange`](#byterange) | `rec` | a run of bytes in the tree's literal byte table |
| [`ExprBinary`](#exprbinary) | `rec` | a binary operation, assignment included |
| [`ExprUnary`](#exprunary) | `rec` | a unary operation |
| [`ExprCall`](#exprcall) | `rec` | a call, or a generic instance `f[T]` with no argument list the parser keeps the reading of the bracket as an index beside its reading as generic arguments, and name resolution picks one (interpretation.get) |
| [`ExprIndex`](#exprindex) | `rec` | `x[i]` reads one element; `x[i, n]` is a range of `n` elements from `i`, and `count` is EXPR_NIL for the single element |
| [`ExprMember`](#exprmember) | `rec` | `name_id` is `name` as the parse interned it, STR_NIL for a member with no name |
| [`ExprProject`](#exprproject) | `rec` | a comptime field projection `x.[f]` |
| [`ExprSpread`](#exprspread) | `rec` | a pack spread `va...` |
| [`ExprCast`](#exprcast) | `rec` | a cast `x::T` or `x:~T` |
| [`ExprStrip`](#exprstrip) | `rec` | a secret downgrade `x:>T` |
| [`ExprArrayLit`](#exprarraylit) | `rec` | an array literal `[N]T{a, b}` |
| [`FieldInit`](#fieldinit) | `rec` | `name_id` is `name` as the parse interned it, STR_NIL for a positional element |
| [`ExprStructLit`](#exprstructlit) | `rec` | a typed literal `T{...}` with named or bare fields, or no fields |
| [`ExprVectorLit`](#exprvectorlit) | `rec` | a typed literal with only positional elements, `T{a, b}`: a vector's lanes as written, or a tag case's payload when name resolution finds the head names a case (interpretation.CASE_LITERAL) |
| [`ExprTypeRef`](#exprtyperef) | `rec` | a type written where an expression stands |
| [`ExprSel`](#exprsel) | `rec` | a `sel place.case` test of whether a tag place holds the named case |
| [`Expr`](#expr) | `rec` | `span` is the node's visual extent, grouping parentheses included |

| Functions | |
| :--- | :--- |
| [`bin_text`](#bin_text) | a binary operator as a program writes it, an empty string for none of the catalog |
| [`un_text`](#un_text) | a unary operator as a program writes it, an empty string for none of the catalog |
| [`is_range`](#is_range) | whether an index expression is a range `x[i, n]` |
| [`is_value_preserving_binop`](#is_value_preserving_binop) | the operators whose result coerces with their operands, false for every other operator |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `EXPR_KIND_IDENT` | `ExprKind` | `0` |  |
| `EXPR_KIND_LIT_INT` | `ExprKind` | `1` |  |
| `EXPR_KIND_LIT_FLOAT` | `ExprKind` | `2` |  |
| `EXPR_KIND_LIT_CHAR` | `ExprKind` | `3` |  |
| `EXPR_KIND_LIT_STR` | `ExprKind` | `4` |  |
| `EXPR_KIND_LIT_NIL` | `ExprKind` | `6` |  |
| `EXPR_KIND_BINARY` | `ExprKind` | `7` |  |
| `EXPR_KIND_UNARY` | `ExprKind` | `8` |  |
| `EXPR_KIND_CALL` | `ExprKind` | `9` |  |
| `EXPR_KIND_INDEX` | `ExprKind` | `10` |  |
| `EXPR_KIND_MEMBER` | `ExprKind` | `11` |  |
| `EXPR_KIND_CAST` | `ExprKind` | `12` |  |
| `EXPR_KIND_ARRAY_LIT` | `ExprKind` | `13` |  |
| `EXPR_KIND_STRUCT_LIT` | `ExprKind` | `14` |  |
| `EXPR_KIND_COMPTIME_IDENT` | `ExprKind` | `15` |  |
| `EXPR_KIND_PROJECT` | `ExprKind` | `16` |  |
| `EXPR_KIND_SPREAD` | `ExprKind` | `17` |  |
| `EXPR_KIND_STRIP` | `ExprKind` | `18` |  |
| `EXPR_KIND_VECTOR_LIT` | `ExprKind` | `19` |  |
| `EXPR_KIND_TYPE_REF` | `ExprKind` | `20` |  |
| `EXPR_KIND_GENERIC_INSTANCE` | `ExprKind` | `21` |  |
| `EXPR_KIND_SEL` | `ExprKind` | `23` |  |
| `EXPR_KIND_ERROR` | `ExprKind` | `255` |  |
| `BIN_ADD` | `BinOp` | `0` |  |
| `BIN_SUB` | `BinOp` | `1` |  |
| `BIN_MUL` | `BinOp` | `2` |  |
| `BIN_DIV` | `BinOp` | `3` |  |
| `BIN_MOD` | `BinOp` | `4` |  |
| `BIN_EQ` | `BinOp` | `5` |  |
| `BIN_NEQ` | `BinOp` | `6` |  |
| `BIN_LT` | `BinOp` | `7` |  |
| `BIN_LEQ` | `BinOp` | `8` |  |
| `BIN_GT` | `BinOp` | `9` |  |
| `BIN_GEQ` | `BinOp` | `10` |  |
| `BIN_AND` | `BinOp` | `11` |  |
| `BIN_OR` | `BinOp` | `12` |  |
| `BIN_BIT_AND` | `BinOp` | `13` |  |
| `BIN_BIT_OR` | `BinOp` | `14` |  |
| `BIN_BIT_XOR` | `BinOp` | `15` |  |
| `BIN_SHL` | `BinOp` | `16` |  |
| `BIN_SHR` | `BinOp` | `17` |  |
| `BIN_ASSIGN` | `BinOp` | `18` |  |
| `UN_NEG` | `UnOp` | `0` |  |
| `UN_NOT` | `UnOp` | `1` |  |
| `UN_BIT_NOT` | `UnOp` | `2` |  |
| `UN_ADDR` | `UnOp` | `3` |  |
| `UN_DEREF` | `UnOp` | `4` |  |
| `LIT_SUFFIX_NONE` | `mach.type.kind.TypeKind` | `0xFF` |  |
| `INIT_NAMED` | `u8` | `0` |  |
| `INIT_BARE` | `u8` | `1` |  |
| `INIT_POSITIONAL` | `u8` | `2` |  |

## Types

### ExprKind

```mach
pub def ExprKind: u8
```

### BinOp

```mach
pub def BinOp: u8
```

### UnOp

```mach
pub def UnOp: u8
```

### ByteRange

```mach
pub rec ByteRange {
    start: u32;
    len:   u32;
}
```

a run of bytes in the tree's literal byte table

### ExprBinary

```mach
pub rec ExprBinary {
    op:  BinOp;
    lhs: mach.front.ast.id.ExprId;
    rhs: mach.front.ast.id.ExprId;
}
```

a binary operation, assignment included

| Field | Type | |
| :--- | :--- | :--- |
| `op` | `BinOp` | the BIN_ operator |
| `lhs` | `mach.front.ast.id.ExprId` | the left operand |
| `rhs` | `mach.front.ast.id.ExprId` | the right operand |

### ExprUnary

```mach
pub rec ExprUnary {
    op:      UnOp;
    operand: mach.front.ast.id.ExprId;
}
```

a unary operation

| Field | Type | |
| :--- | :--- | :--- |
| `op` | `UnOp` | the UN_ operator |
| `operand` | `mach.front.ast.id.ExprId` | the operand |

### ExprCall

```mach
pub rec ExprCall {
    callee:          mach.front.ast.id.ExprId;
    args_start:      u32;
    args_len:        u32;
    type_args_start: u32;
    type_args_len:   u32;
    index_callee:    mach.front.ast.id.ExprId;
}
```

a call, or a generic instance `f[T]` with no argument list
the parser keeps the reading of the bracket as an index beside its reading as generic
arguments, and name resolution picks one (interpretation.get)

| Field | Type | |
| :--- | :--- | :--- |
| `callee` | `mach.front.ast.id.ExprId` | the called expression |
| `args_start` | `u32` | first argument in the expression id table |
| `args_len` | `u32` | how many arguments |
| `type_args_start` | `u32` | first generic argument in the type id table |
| `type_args_len` | `u32` | how many generic arguments |
| `index_callee` | `mach.front.ast.id.ExprId` | the bracket read as an index expression, EXPR_NIL when there is no bracket or it cannot be read as one |

### ExprIndex

```mach
pub rec ExprIndex {
    object: mach.front.ast.id.ExprId;
    index:  mach.front.ast.id.ExprId;
    count:  mach.front.ast.id.ExprId;
}
```

`x[i]` reads one element; `x[i, n]` is a range of `n` elements from `i`, and
`count` is EXPR_NIL for the single element

### ExprMember

```mach
pub rec ExprMember {
    object:  mach.front.ast.id.ExprId;
    name:    mach.base.source.Span;
    name_id: mach.base.intern.StrId;
}
```

`name_id` is `name` as the parse interned it, STR_NIL for a member with no name

### ExprProject

```mach
pub rec ExprProject {
    object: mach.front.ast.id.ExprId;
    field:  mach.front.ast.id.ExprId;
}
```

a comptime field projection `x.[f]`

| Field | Type | |
| :--- | :--- | :--- |
| `object` | `mach.front.ast.id.ExprId` | the projected value |
| `field` | `mach.front.ast.id.ExprId` | the comptime field descriptor |

### ExprSpread

```mach
pub rec ExprSpread {
    inner: mach.front.ast.id.ExprId;
}
```

a pack spread `va...`

| Field | Type | |
| :--- | :--- | :--- |
| `inner` | `mach.front.ast.id.ExprId` | the spread pack |

### ExprCast

```mach
pub rec ExprCast {
    value:       mach.front.ast.id.ExprId;
    ty:          mach.front.ast.id.TypeId;
    reinterpret: bool;
}
```

a cast `x::T` or `x:~T`

| Field | Type | |
| :--- | :--- | :--- |
| `value` | `mach.front.ast.id.ExprId` | the cast operand |
| `ty` | `mach.front.ast.id.TypeId` | the target type syntax |
| `reinterpret` | `bool` | true for a `:~` bit reinterpretation, false for a `::` value conversion |

### ExprStrip

```mach
pub rec ExprStrip {
    value: mach.front.ast.id.ExprId;
    ty:    mach.front.ast.id.TypeId;
}
```

a secret downgrade `x:>T`

| Field | Type | |
| :--- | :--- | :--- |
| `value` | `mach.front.ast.id.ExprId` | the operand |
| `ty` | `mach.front.ast.id.TypeId` | the public target type syntax |

### ExprArrayLit

```mach
pub rec ExprArrayLit {
    ty:          mach.front.ast.id.TypeId;
    elems_start: u32;
    elems_len:   u32;
}
```

an array literal `[N]T{a, b}`

| Field | Type | |
| :--- | :--- | :--- |
| `ty` | `mach.front.ast.id.TypeId` | the array type syntax |
| `elems_start` | `u32` | first element in the expression id table |
| `elems_len` | `u32` | how many elements |

### FieldInit

```mach
pub rec FieldInit {
    form:    u8;
    name:    mach.base.source.Span;
    name_id: mach.base.intern.StrId;
    value:   mach.front.ast.id.ExprId;
}
```

`name_id` is `name` as the parse interned it, STR_NIL for a positional element

### ExprStructLit

```mach
pub rec ExprStructLit {
    elems_start:  u32;
    elems_len:    u32;
    ty:           mach.front.ast.id.TypeId;
    fields_start: u32;
    fields_len:   u32;
}
```

a typed literal `T{...}` with named or bare fields, or no fields

| Field | Type | |
| :--- | :--- | :--- |
| `elems_start` | `u32` | first element value in the expression id table, one per field init in order |
| `elems_len` | `u32` | how many element values |
| `ty` | `mach.front.ast.id.TypeId` | the head type syntax |
| `fields_start` | `u32` | first field init in the field init table |
| `fields_len` | `u32` | how many field inits |

### ExprVectorLit

```mach
pub rec ExprVectorLit {
    ty:          mach.front.ast.id.TypeId;
    elems_start: u32;
    elems_len:   u32;
}
```

a typed literal with only positional elements, `T{a, b}`: a vector's lanes as written, or a tag
case's payload when name resolution finds the head names a case (interpretation.CASE_LITERAL)

### ExprTypeRef

```mach
pub rec ExprTypeRef {
    ty: mach.front.ast.id.TypeId;
}
```

a type written where an expression stands

| Field | Type | |
| :--- | :--- | :--- |
| `ty` | `mach.front.ast.id.TypeId` | the type syntax |

### ExprSel

```mach
pub rec ExprSel {
    place:     mach.front.ast.id.ExprId;
    case_name: mach.base.source.Span;
    case_id:   mach.base.intern.StrId;
    case_desc: mach.front.ast.id.ExprId;
}
```

a `sel place.case` test of whether a tag place holds the named case

| Field | Type | |
| :--- | :--- | :--- |
| `place` | `mach.front.ast.id.ExprId` | the tag place tested |
| `case_name` | `mach.base.source.Span` | the case as written, an empty span at the place for `sel place.[c]` |
| `case_id` | `mach.base.intern.StrId` | `case_name` as the parse interned it, STR_NIL for an unnamed case |
| `case_desc` | `mach.front.ast.id.ExprId` | `sel place.[c]`: the comptime case descriptor, EXPR_NIL when the case is named |

### Expr

```mach
pub rec Expr {
    span: mach.base.source.Span;
    kind: ExprKind;
    # built only from unsuffixed integer literals under value preserving operators, set by ast.add_expr
    untyped_int: bool;
    data:        uni {
        ident: ExprIdent;
        comptime_ident: ExprIdent;
        lit_int: ExprLitInt;
        lit_float: ExprLitFloat;
        lit_char: ExprLitChar;
        lit_str: ExprLitStr;
        lit_nil: ExprLitNil;
        binary: ExprBinary;
        unary: ExprUnary;
        call: ExprCall;
        index: ExprIndex;
        member: ExprMember;
        cast: ExprCast;
        strip: ExprStrip;
        array_lit: ExprArrayLit;
        struct_lit: ExprStructLit;
        vector_lit: ExprVectorLit;
        project: ExprProject;
        spread: ExprSpread;
        type_ref: ExprTypeRef;
        sel: ExprSel;
    };
}
```

`span` is the node's visual extent, grouping parentheses included. a token-backed node (a name
or a literal) keeps its token in its payload's `tok`, and its text is read through `tok`, never
through `span`

## Functions

### bin_text

```mach
pub fun bin_text(op: BinOp) str
```

a binary operator as a program writes it, an empty string for none of the catalog

### un_text

```mach
pub fun un_text(op: UnOp) str
```

a unary operator as a program writes it, an empty string for none of the catalog

### is_range

```mach
pub fun is_range(ix: *ExprIndex) bool
```

whether an index expression is a range `x[i, n]`

| Parameter | |
| :--- | :--- |
| `ix` | the index expression |
| **returns** | true when it carries a count |

### is_value_preserving_binop

```mach
pub fun is_value_preserving_binop(op: BinOp) bool
```

the operators whose result coerces with their operands, false for every other operator

