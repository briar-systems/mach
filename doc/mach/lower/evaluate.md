[mach](../README.md) / [lower](README.md) / **evaluate**

# mach.lower.evaluate

what comptime evaluation asks of a lowering: the capabilities a context is given, which read the
module in scope and lay types out as the object being built does

Source: [`src/lower/evaluate.mach`](../../../src/lower/evaluate.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.front.ast`](../front/ast.md), [`mach.front.ast.expr`](../front/ast/expr.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.ast.type`](../front/ast/type.md), [`mach.front.comptime.capability`](../front/comptime/capability.md), [`mach.front.comptime.deep`](../front/comptime/deep.md), [`mach.front.comptime.failure`](../front/comptime/failure.md), [`mach.front.comptime.value`](../front/comptime/value.md), [`mach.lower.context`](context.md), [`mach.type`](../type.md), [`mach.type.kind`](../type/kind.md).

| Functions | |
| :--- | :--- |
| [`constant_store`](#constant_store) | the store of constant values the module with stable id `module_index` publishes in its interface, or the store of the instance being lowered |
| [`constant_store_capability`](#constant_store_capability) | `constant_store` as comptime evaluation asks it, the context's zeros for the scratch module |
| [`zero_capability`](#zero_capability) | the zero of the type `ty`, which layouts lowering reads are always ready for |
| [`overlay_capability`](#overlay_capability) | member type `ty` of a union constant it does not write, read from the bytes of the member it writes |
| [`record_eval_result`](#record_eval_result) | fail the lowering internally when a comptime evaluation failed internally, nothing otherwise |
| [`type_node`](#type_node) | the type node `tid` as name resolution read it, a literal head it split naming the type by its path's prefix and the case by the last segment |
| [`comptime_head`](#comptime_head) | `type_node` as comptime evaluation asks it, of the syntax in scope alone |
| [`expression`](#expression) | the expression node `eid` of the module in scope as name resolution read it |
| [`comptime_expression`](#comptime_expression) | `expression` as comptime evaluation asks it, of the syntax in scope alone |
| [`resolve_module_member_const`](#resolve_module_member_const) | a lowering capability |
| [`comptime_ident_kind`](#comptime_ident_kind) | a lowering capability |
| [`resolve_scalar_value`](#resolve_scalar_value) | `value` as expression `eid`'s own type holds it |
| [`resolve_scalar_cast`](#resolve_scalar_cast) | `value` as the cast expression `eid` converts or reinterprets it |
| [`resolve_type_comparison_operand`](#resolve_type_comparison_operand) | a lowering capability |
| [`resolve_type_query`](#resolve_type_query) | a lowering capability |
| [`laid_type`](#laid_type) | the type the layout intrinsics read for source type `tid`: a handle sizes and aligns as the target's `ptr`, as a name for a resource the target mints or an inert one it does not, and any other type as it lowers |
| [`resolve_layout_intrinsic`](#resolve_layout_intrinsic) | the value of the `$size_of`, `$align_of`, `$length_of`, `$offset_of` or `$type_id` call at `eid`, none for any other expression |
| [`member_offset`](#member_offset) | the byte offset of field or case `index` of the source type `tid`, lowered as `ir`: a record's field, a union's member at zero, or a tag case's payload, which a case with none does not have |
| [`field_offset`](#field_offset) | a field descriptor's offset, from the layout lowering gives the owning type |
| [`type_store`](#type_store) | the type store a comptime evaluation during lowering reads |

---

## Functions

### constant_store

```mach
pub fun constant_store(lc: *mach.lower.context.LowerContext, module_index: u32) res[*mach.front.comptime.deep.Store, mach.base.fail.Fail]
```

the store of constant values the module with stable id `module_index` publishes in its interface,
or the store of the instance being lowered

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `module_index` | the publishing module's stable id, or comptime_deep.INSTANCE_MODULE |
| **returns** | the store, or the failure to reach it |

### constant_store_capability

```mach
pub fun constant_store_capability(lc: *mach.lower.context.LowerContext, module_index: u32) res[*mach.front.comptime.deep.Store, mach.front.comptime.failure.EvalFail]
```

`constant_store` as comptime evaluation asks it, the context's zeros for the scratch module

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `module_index` | as `constant_store` takes it, or comptime_deep.SCRATCH_MODULE |
| **returns** | the store, or the evaluation failure |

### zero_capability

```mach
pub fun zero_capability(lc: *mach.lower.context.LowerContext, ty: u32) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the zero of the type `ty`, which layouts lowering reads are always ready for

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `ty` | the type, a type id |
| **returns** | its zero, or the evaluation failure |

### overlay_capability

```mach
pub fun overlay_capability(lc: *mach.lower.context.LowerContext, store: *mach.front.comptime.deep.Store, node: mach.front.comptime.deep.Node, ty: u32) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

member type `ty` of a union constant it does not write, read from the bytes of the member it writes

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `store` | the store the union constant is in |
| `node` | its node |
| `ty` | the member type read, a type id |
| **returns** | the value, or the evaluation failure |

### record_eval_result

```mach
pub fun record_eval_result(lc: *mach.lower.context.LowerContext, r: res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail])
```

fail the lowering internally when a comptime evaluation failed internally, nothing otherwise

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `r` | the evaluation's result |

### type_node

```mach
pub fun type_node(lc: *mach.lower.context.LowerContext, tid: mach.front.ast.id.TypeId) res[mach.front.ast.type.Type, mach.base.fail.Fail]
```

the type node `tid` as name resolution read it, a literal head it split naming the type by its
path's prefix and the case by the last segment

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the type node |
| **returns** | the node, or the failure, reported internal |

### comptime_head

```mach
pub fun comptime_head(lc: *mach.lower.context.LowerContext, a: *mach.front.ast.Ast, tid: mach.front.ast.id.TypeId) res[mach.front.ast.type.Type, mach.front.comptime.failure.EvalFail]
```

`type_node` as comptime evaluation asks it, of the syntax in scope alone

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `a` | the syntax the node is of |
| `tid` | the type node |
| **returns** | the node, or the evaluation failure |

### expression

```mach
pub fun expression(lc: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId) res[mach.front.ast.expr.Expr, mach.base.fail.Fail]
```

the expression node `eid` of the module in scope as name resolution read it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | the node, or the failure, reported internal, of one that cannot be read or was rejected |

### comptime_expression

```mach
pub fun comptime_expression(lc: *mach.lower.context.LowerContext, a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) res[mach.front.ast.expr.Expr, mach.front.comptime.failure.EvalFail]
```

`expression` as comptime evaluation asks it, of the syntax in scope alone

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `a` | the syntax the node is of |
| `eid` | the expression |
| **returns** | the node, or the evaluation failure |

### resolve_module_member_const

```mach
pub fun resolve_module_member_const(lc: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId) res[opt[mach.front.comptime.value.CTValue], mach.front.comptime.failure.EvalFail]
```

a lowering capability. a nil context, which the capability check refuses before any call,
answers as an evaluation with no lowering would

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | another module's scalar `val` the expression names, none for any other expression |

### comptime_ident_kind

```mach
pub fun comptime_ident_kind(lc: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId) mach.front.comptime.capability.NameKind
```

a lowering capability. a nil context, which the capability check refuses before any call,
answers as an evaluation with no lowering would

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | what kind of name it is, NAME_NONE for one bound to nothing |

### resolve_scalar_value

```mach
pub fun resolve_scalar_value(lc: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId, value: mach.front.comptime.value.CTValue) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

`value` as expression `eid`'s own type holds it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| `value` | the value |
| **returns** | the value in that type, or the evaluation failure |

### resolve_scalar_cast

```mach
pub fun resolve_scalar_cast(lc: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId, value: mach.front.comptime.value.CTValue) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

`value` as the cast expression `eid` converts or reinterprets it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the cast expression |
| `value` | the operand's value |
| **returns** | the value cast, or the evaluation failure |

### resolve_type_comparison_operand

```mach
pub fun resolve_type_comparison_operand(lc: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId) res[opt[u32], mach.front.comptime.failure.EvalFail]
```

a lowering capability. a nil context, which the capability check refuses before any call,
answers as an evaluation with no lowering would

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | its type id, none for no type, or the failure of one that needs an instance |

### resolve_type_query

```mach
pub fun resolve_type_query(lc: *mach.lower.context.LowerContext, tid: u32, which: u8) res[opt[mach.front.comptime.value.CTValue], mach.front.comptime.failure.EvalFail]
```

a lowering capability. a nil context, which the capability check refuses before any call,
answers as an evaluation with no lowering would

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the type, a type id |
| `which` | the query |
| **returns** | the answer, or the evaluation failure |

### laid_type

```mach
pub fun laid_type(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId) res[Type, mach.base.fail.Fail]
```

the type the layout intrinsics read for source type `tid`: a handle sizes and aligns as the
target's `ptr`, as a name for a resource the target mints or an inert one it does not, and any
other type as it lowers. sema refuses the layout of a handle held as a value

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| **returns** | the mirl type, or the refusal of its lowering |

### resolve_layout_intrinsic

```mach
pub fun resolve_layout_intrinsic(lc: *mach.lower.context.LowerContext, eid: u32) res[opt[mach.front.comptime.value.CTValue], mach.front.comptime.failure.EvalFail]
```

the value of the `$size_of`, `$align_of`, `$length_of`, `$offset_of` or `$type_id` call at
`eid`, none for any other expression

a lowering capability. a nil context, which the capability check refuses before any call,
answers as an evaluation with no lowering would

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the call, an expression id |
| **returns** | the value, or the evaluation failure |

### member_offset

```mach
pub fun member_offset(lc: *mach.lower.context.LowerContext, tid: mach.type.kind.TypeId, ir: Type, index: u32) res[u64, mach.base.fail.Fail]
```

the byte offset of field or case `index` of the source type `tid`, lowered as `ir`: a
record's field, a union's member at zero, or a tag case's payload, which a case with none
does not have

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| `ir` | the mirl type it is held in |
| `index` | the field or case |
| **returns** | the offset in bytes, or the refusal |

### field_offset

```mach
pub fun field_offset(lc: *mach.lower.context.LowerContext, owner: u32, index: u32) res[opt[mach.front.comptime.value.CTValue], mach.front.comptime.failure.EvalFail]
```

a field descriptor's offset, from the layout lowering gives the owning type

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `owner` | the owning type, a type id |
| `index` | the field or case |
| **returns** | the offset in bytes, or the evaluation failure |

### type_store

```mach
pub fun type_store(lc: *mach.lower.context.LowerContext) *mach.type.TypeInterner
```

the type store a comptime evaluation during lowering reads

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the type table |

