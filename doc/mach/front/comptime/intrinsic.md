[mach](../../README.md) / [front](../README.md) / [comptime](README.md) / **intrinsic**

# mach.front.comptime.intrinsic

the comptime intrinsic registry: one row per `$name(...)` the compiler answers,
which every phase reads by id

each phase decodes a comptime call's `$name` to the id it spells and decides by
the id and its row, never by the name. a new intrinsic is a row here and the
consumers that answer it

Source: [`src/front/comptime/intrinsic.mach`](../../../../src/front/comptime/intrinsic.mach)

Uses types from [`mach.base.source`](../../base/source.md), [`mach.base.textbuild`](../../base/textbuild.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.expr`](../ast/expr.md), [`mach.front.ast.id`](../ast/id.md).

| Type | | |
| :--- | :--- | :--- |
| [`Id`](#id) | `def` |  |
| [`Class`](#class) | `def` | what an intrinsic answers |
| [`Row`](#row) | `rec` | one intrinsic |

| Functions | |
| :--- | :--- |
| [`row`](#row-1) | the row of `id`; nil for NONE and any id no row declares |
| [`id_of`](#id_of) | the intrinsic the name at `name` in `source` spells, without its `$`; NONE when it spells none |
| [`in_class`](#in_class) | whether `id` answers within `class` |
| [`constructor_refusal`](#constructor_refusal) | the refusal of a `$` in a type that names no type constructor, listing the ones there are |
| [`call_intrinsic`](#call_intrinsic) | the intrinsic a comptime call `$name(...)` names; NONE for any other expression |
| [`ident_intrinsic`](#ident_intrinsic) | the intrinsic a `$name` token spells |
| [`first_call_arg`](#first_call_arg) | the first argument of a call |
| [`intrinsic_takes_type_operand`](#intrinsic_takes_type_operand) | whether the intrinsic a `$name` token spells takes a type as its first argument |
| [`is_type_of_call`](#is_type_of_call) | whether an expression is a `$type_of(...)` call |
| [`type_of_arg`](#type_of_arg) | the argument of a `$type_of(...)` call |
| [`is_fields_call`](#is_fields_call) | whether an expression is a `$fields(...)` call |
| [`is_cases_call`](#is_cases_call) | whether an expression is a `$cases(...)` call |
| [`is_layout_intrinsic_call`](#is_layout_intrinsic_call) | whether an expression is a call of a layout intrinsic |
| [`is_type_id_call`](#is_type_id_call) | whether an expression is a `$type_id(...)` call |
| [`is_length_of_call`](#is_length_of_call) | whether an expression is a `$length_of(...)` call |
| [`is_offset_of_call`](#is_offset_of_call) | whether an expression is a `$offset_of(...)` call |
| [`is_size_of_call`](#is_size_of_call) | whether an expression is a `$size_of(...)` call |
| [`is_align_of_call`](#is_align_of_call) | whether an expression is a `$align_of(...)` call |
| [`layout_intrinsic_type_arg`](#layout_intrinsic_type_arg) | the type argument of a layout intrinsic call |
| [`fields_type_arg`](#fields_type_arg) | the type argument of a `$fields(...)` call |
| [`is_error_call`](#is_error_call) | whether an expression is a `$error(...)` call |
| [`type_operand_value`](#type_operand_value) | the expression a type operand names a type through: the argument of `$type_of(x)`, else itself |
| [`is_type_comparison`](#is_type_comparison) | whether a binary expression compares a `$type_of(...)` call on either side |
| [`is_type_comparison_binary`](#is_type_comparison_binary) | whether an `==` or `!=` compares types: a `$type_of(...)` call or a field descriptor's type on either side |
| [`is_field_type_member`](#is_field_type_member) | whether an expression is a `.type` member access |
| [`is_field_descriptor_member`](#is_field_descriptor_member) | whether an expression reads a field descriptor member: `.name`, `.type`, `.offset`, `.has_payload` or `.code` |
| [`is_type_query_call`](#is_type_query_call) | whether an expression is a call of a type query intrinsic |
| [`is_type_question_call`](#is_type_question_call) | a call that asks about a type: its layout, its identity, or a predicate over it |
| [`is_path_call`](#is_path_call) | a call whose callee is a rooted comptime path: `$mach.build.ct_mul(low, 64)` |
| [`is_comptime_value`](#is_comptime_value) | a rooted comptime path, or a call on one: both fold to a constant |
| [`is_comptime_path`](#is_comptime_path) | whether an expression is a rooted comptime path: a `$name`, or members of one |
| [`comptime_ident_name`](#comptime_ident_name) | the name of a `$name` token without its `$` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NONE` | `Id` | `0` |  |
| `SIZE_OF` | `Id` | `1` |  |
| `ALIGN_OF` | `Id` | `2` |  |
| `OFFSET_OF` | `Id` | `3` |  |
| `LENGTH_OF` | `Id` | `4` |  |
| `TYPE_ID` | `Id` | `5` |  |
| `TYPE_NAME` | `Id` | `6` |  |
| `IS_RECORD` | `Id` | `7` |  |
| `IS_UNION` | `Id` | `8` |  |
| `IS_TAG` | `Id` | `9` |  |
| `IS_POINTER` | `Id` | `10` |  |
| `IS_SECRET` | `Id` | `11` |  |
| `HOLDS_SECRET` | `Id` | `12` |  |
| `IS_INTEGER` | `Id` | `13` |  |
| `IS_FLOAT` | `Id` | `14` |  |
| `TYPE_OF` | `Id` | `15` |  |
| `POINTEE_OF` | `Id` | `16` |  |
| `DISCRIMINANT_OF` | `Id` | `17` |  |
| `ZEROIZE` | `Id` | `21` |  |
| `CLASS_LAYOUT` | `Class` | `0` |  |
| `CLASS_QUERY` | `Class` | `1` |  |

## Types

### Id

```mach
pub def Id: u8
```

### Class

```mach
pub def Class: u8
```

what an intrinsic answers

| Field | Type | |
| :--- | :--- | :--- |
| `CLASS_LAYOUT` |  | a constant measured from a type's layout or identity |
| `CLASS_QUERY` |  | a predicate over a type, or its spelling |
| `CLASS_GATE` |  | a type compared inside a `$if` gate, never a value |
| `CLASS_CONSTRUCTOR` |  | a type built from a type, written where a type is expected |
| `CLASS_ITERATION` |  | the members a `$each` walks |
| `CLASS_DIRECTIVE` |  | a compile-time refusal |
| `CLASS_EFFECT` |  | a run-time operation only the compiler can state |

### Row

```mach
pub rec Row {
    id:           Id;
    name:         str;
    class:        Class;
    args:         u32;
    type_operand: bool;
}
```

one intrinsic

| Field | Type | |
| :--- | :--- | :--- |
| `args` | `u32` | the argument count it takes |
| `type_operand` | `bool` | its first argument is a type, written in the full type grammar |

## Functions

### row

```mach
pub fun row(id: Id) *Row
```

the row of `id`; nil for NONE and any id no row declares

### id_of

```mach
pub fun id_of(source: str, name: mach.base.source.Span) Id
```

the intrinsic the name at `name` in `source` spells, without its `$`; NONE when it spells none

### in_class

```mach
pub fun in_class(id: Id, class: Class) bool
```

whether `id` answers within `class`

### constructor_refusal

```mach
pub fun constructor_refusal(a: *std.allocator.Allocator) res[str, mach.base.textbuild.Error]
```

the refusal of a `$` in a type that names no type constructor, listing the ones there are

### call_intrinsic

```mach
pub fun call_intrinsic(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) Id
```

the intrinsic a comptime call `$name(...)` names; NONE for any other expression

### ident_intrinsic

```mach
pub fun ident_intrinsic(source: str, full: mach.base.source.Span) Id
```

the intrinsic a `$name` token spells

### first_call_arg

```mach
pub fun first_call_arg(a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) mach.front.ast.id.ExprId
```

the first argument of a call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `eid` | the call |
| **returns** | the argument, EXPR_NIL when the expression is no call or takes no argument |

### intrinsic_takes_type_operand

```mach
pub fun intrinsic_takes_type_operand(source: str, full: mach.base.source.Span) bool
```

whether the intrinsic a `$name` token spells takes a type as its first argument

| Parameter | |
| :--- | :--- |
| `source` | the tree's source text |
| `full` | the token, `$` included |
| **returns** | true when it does, false for a name that spells no intrinsic |

### is_type_of_call

```mach
pub fun is_type_of_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$type_of(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### type_of_arg

```mach
pub fun type_of_arg(a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) mach.front.ast.id.ExprId
```

the argument of a `$type_of(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `eid` | the call |
| **returns** | the argument, EXPR_NIL when the expression is no call or takes no argument |

### is_fields_call

```mach
pub fun is_fields_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$fields(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_cases_call

```mach
pub fun is_cases_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$cases(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_layout_intrinsic_call

```mach
pub fun is_layout_intrinsic_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a call of a layout intrinsic

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_type_id_call

```mach
pub fun is_type_id_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$type_id(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_length_of_call

```mach
pub fun is_length_of_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$length_of(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_offset_of_call

```mach
pub fun is_offset_of_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$offset_of(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_size_of_call

```mach
pub fun is_size_of_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$size_of(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_align_of_call

```mach
pub fun is_align_of_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$align_of(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### layout_intrinsic_type_arg

```mach
pub fun layout_intrinsic_type_arg(a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) mach.front.ast.id.ExprId
```

the type argument of a layout intrinsic call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `eid` | the call |
| **returns** | the argument, EXPR_NIL when the expression is no call or takes no argument |

### fields_type_arg

```mach
pub fun fields_type_arg(a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) mach.front.ast.id.ExprId
```

the type argument of a `$fields(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `eid` | the call |
| **returns** | the argument, EXPR_NIL when the expression is no call or takes no argument |

### is_error_call

```mach
pub fun is_error_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `$error(...)` call

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### type_operand_value

```mach
pub fun type_operand_value(a: *mach.front.ast.Ast, source: str, operand: mach.front.ast.id.ExprId) mach.front.ast.id.ExprId
```

the expression a type operand names a type through: the argument of `$type_of(x)`, else itself

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `operand` | the type operand |
| **returns** | the expression to type |

### is_type_comparison

```mach
pub fun is_type_comparison(a: *mach.front.ast.Ast, source: str, bin: *mach.front.ast.expr.ExprBinary) bool
```

whether a binary expression compares a `$type_of(...)` call on either side

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `bin` | the binary expression |
| **returns** | true when either operand is a `$type_of(...)` call |

### is_type_comparison_binary

```mach
pub fun is_type_comparison_binary(a: *mach.front.ast.Ast, source: str, bin: *mach.front.ast.expr.ExprBinary,
    lhs_is_field_type: bool, rhs_is_field_type: bool) bool
```

whether an `==` or `!=` compares types: a `$type_of(...)` call or a field descriptor's type on
either side

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `bin` | the binary expression |
| `lhs_is_field_type` | whether the caller found the left operand a field descriptor's type |
| `rhs_is_field_type` | whether the caller found the right operand a field descriptor's type |
| **returns** | true when the operator compares and some side is a type |

### is_field_type_member

```mach
pub fun is_field_type_member(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a `.type` member access

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true for a member named `type`, false otherwise or for EXPR_NIL |

### is_field_descriptor_member

```mach
pub fun is_field_descriptor_member(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression reads a field descriptor member: `.name`, `.type`, `.offset`,
`.has_payload` or `.code`

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true for a member of one of those names, whatever its object, false otherwise |

### is_type_query_call

```mach
pub fun is_type_query_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

whether an expression is a call of a type query intrinsic

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the expression |
| **returns** | true when it is, false for any other expression or EXPR_NIL |

### is_type_question_call

```mach
pub fun is_type_question_call(a: *mach.front.ast.Ast, source: str, eid: mach.front.ast.id.ExprId) bool
```

a call that asks about a type: its layout, its identity, or a predicate over it

### is_path_call

```mach
pub fun is_path_call(a: *mach.front.ast.Ast, e: mach.front.ast.id.ExprId) bool
```

a call whose callee is a rooted comptime path: `$mach.build.ct_mul(low, 64)`

### is_comptime_value

```mach
pub fun is_comptime_value(a: *mach.front.ast.Ast, e: mach.front.ast.id.ExprId) bool
```

a rooted comptime path, or a call on one: both fold to a constant

### is_comptime_path

```mach
pub fun is_comptime_path(a: *mach.front.ast.Ast, e: mach.front.ast.id.ExprId) bool
```

whether an expression is a rooted comptime path: a `$name`, or members of one

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `e` | the expression |
| **returns** | true when the chain of member objects ends in a comptime identifier |

### comptime_ident_name

```mach
pub fun comptime_ident_name(full: mach.base.source.Span) mach.base.source.Span
```

the name of a `$name` token without its `$`

| Parameter | |
| :--- | :--- |
| `full` | the token's span, `$` included |
| **returns** | the span after the `$`, empty for an empty token |

