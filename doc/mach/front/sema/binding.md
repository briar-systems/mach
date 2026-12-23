[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **binding**

# mach.front.sema.binding

the binding a name has in one typing frame, where a `$if` arm may give it one

name resolution binds the names of every arm it cannot decide and leaves each use after the
chain the bindings it may have (`resolve.Conditional`). type checking records the verdict of
each gate in the frame it walks, so the frame says which arms are taken: a name is the first of
its bindings whose arm is, and a name an arm not taken binds is not bound by it. lowering reads
the same frames, so both phases read one name alike.

Source: [`src/front/sema/binding.mach`](../../../../src/front/sema/binding.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.front.arms`](../arms.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.instance`](instance.md).

| Type | | |
| :--- | :--- | :--- |
| [`Reading`](#reading) | `rec` | the typing a name is read in |
| [`Taken`](#taken) | `def` | whether a frame takes an arm |

| Functions | |
| :--- | :--- |
| [`arm_taken`](#arm_taken) | whether the frame takes arm `id` and every arm around it |
| [`expr_symbol`](#expr_symbol) | the symbol expression `eid` names in the typing, or the sentinel resolution left for it |
| [`type_symbol`](#type_symbol) | the symbol type node `tid` names in the typing, or the sentinel resolution left for it |
| [`redeclared`](#redeclared) | the symbol that already has the name `did` declares where the frame takes the arms of both, so the two are a duplicate there |
| [`asm_binds`](#asm_binds) | the local or constant each `{name}` of the asm block `sid` binds in the typing, one for each name in the order the body first spells them |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TAKEN_NO` | `Taken` | `0` |  |
| `TAKEN_YES` | `Taken` | `1` |  |
| `TAKEN_OPEN` | `Taken` | `2` | the frame has no verdict that says, as the template of a function no value is bound in |

## Types

### Reading

```mach
pub rec Reading {
    rr:      *mach.front.resolve.ResolveResult;
    a:       *mach.front.ast.Ast;
    set:     *mach.front.sema.instance.Set;
    frame:   u32;
    decided: bool;
}
```

the typing a name is read in

| Field | Type | |
| :--- | :--- | :--- |
| `rr` | `*mach.front.resolve.ResolveResult` | the resolution of the module that spells the name |
| `a` | `*mach.front.ast.Ast` | that module's tree |
| `set` | `*mach.front.sema.instance.Set` | the instances whose frames hold the gates' verdicts, nil where none are kept |
| `frame` | `u32` | the frame in `set` |
| `decided` | `bool` | whether the frame's gates are decided as far as the reading goes. a name read before that has the binding it has past every arm |

### Taken

```mach
pub def Taken: u8
```

whether a frame takes an arm

## Functions

### arm_taken

```mach
pub fun arm_taken(in: *Reading, id: mach.front.arms.ArmId) Taken
```

whether the frame takes arm `id` and every arm around it

| Parameter | |
| :--- | :--- |
| `in` | the typing |
| `id` | the arm, ARM_NIL for code in none |
| **returns** | TAKEN_YES for ARM_NIL, TAKEN_OPEN when a gate it hangs on has no verdict there |

### expr_symbol

```mach
pub fun expr_symbol(in: *Reading, eid: mach.front.ast.id.ExprId) mach.front.resolve.SymbolId
```

the symbol expression `eid` names in the typing, or the sentinel resolution left for it. the
expression lies in the resolution's table

### type_symbol

```mach
pub fun type_symbol(in: *Reading, tid: mach.front.ast.id.TypeId) mach.front.resolve.SymbolId
```

the symbol type node `tid` names in the typing, or the sentinel resolution left for it. the node
lies in the resolution's table

### redeclared

```mach
pub fun redeclared(in: *Reading, did: mach.front.ast.id.DeclId) mach.front.resolve.SymbolId
```

the symbol that already has the name `did` declares where the frame takes the arms of both, so
the two are a duplicate there

| Parameter | |
| :--- | :--- |
| `in` | the typing, whose walk stands at `did` |
| `did` | the declaration of a local |
| **returns** | the earlier symbol, SYMBOL_NIL when the frame takes none |

### asm_binds

```mach
pub fun asm_binds(in: *Reading, sid: mach.front.ast.id.StmtId, out: *std.collections.vector.Vector[mach.front.resolve.AsmBind]) err[mach.base.fail.Fail]
```

the local or constant each `{name}` of the asm block `sid` binds in the typing, one for each name
in the order the body first spells them

| Parameter | |
| :--- | :--- |
| `in` | the typing |
| `sid` | the asm block |
| `out` | where the bindings go |
| **returns** | ok, or the allocator's refusal |

