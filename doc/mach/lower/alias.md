[mach](../README.md) / [lower](README.md) / **alias**

# mach.lower.alias

what evaluating an expression can name, write or read, and which places a write through a pointer could reach

lowering asks these before it reads a place without copying it, or builds a value straight into its destination.
each answer errs toward the copy: an expression too deep to walk, or one not read, is taken to do anything.

Source: [`src/lower/alias.mach`](../../../src/lower/alias.mach)

Uses types from [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.resolve`](../front/resolve.md), [`mach.lower.context`](context.md).

| Functions | |
| :--- | :--- |
| [`expr_names`](#expr_names) | whether the expression `eid` may name the local `sym`, anything not read taken to |
| [`expr_write_free`](#expr_write_free) | whether evaluating `eid` can write no memory: a call, an assignment, or an address that escapes may, and anything unrecognized is taken to |
| [`place_fixed`](#place_fixed) | whether nothing can change the place `eid` names between a guard on it and a read under that guard: it is reached by value, through fields alone, from a local or parameter that nothing takes the address of, in whole or in part, or names in an asm block |
| [`quiet_root`](#quiet_root) | the local whose storage holds the place `eid`, where finding the place reads no value and has no effect: a variable local to the function, or a field of a record reached through fields alone from one |
| [`literal_unseen`](#literal_unseen) | whether evaluating the literal `eid` cannot see the local `root`, so the literal may be built in it: `eid` names `root` nowhere, and either no address into `root` exists (`SYM_FLAG_REACHED`), so no call or pointer reaches it, or `eid` makes no call and reads nothing through a pointer (`reads_only_named`) |
| [`pointee_unseen`](#pointee_unseen) | whether the literal `rhs` may be built in the place `lhs` a pointer reaches (`pointer_place`): the pointee may be any storage an address exists of, so the literal makes no call, follows no pointer and reads only storage no address of exists (`reads_only_named` with `unaddressed`) |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NAMES_DEPTH` | `u32` | `64` | how deep a walk of the source for the names it holds, or the storage it reads, goes before it takes the rest to be anything |

## Functions

### expr_names

```mach
pub fun expr_names(ctx: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId, sym: mach.front.resolve.SymbolId, depth: u32) bool
```

whether the expression `eid` may name the local `sym`, anything not read taken to

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `eid` | the expression, which names nothing where it is EXPR_NIL |
| `sym` | the local looked for |
| `depth` | how far into a walk the expression stands, 0 for one asked about on its own |
| **returns** | false only where no node of it names `sym` |

### expr_write_free

```mach
pub fun expr_write_free(ctx: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId, calls: bool) bool
```

whether evaluating `eid` can write no memory: a call, an assignment, or an address that escapes may, and anything
unrecognized is taken to

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `eid` | the expression |
| `calls` | ask only whether it assigns nothing by name, so a call and an address are admitted, their parts walked |
| **returns** | true only where the walk read every node and found none that writes |

### place_fixed

```mach
pub fun place_fixed(ctx: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId) bool
```

whether nothing can change the place `eid` names between a guard on it and a read under
that guard: it is reached by value, through fields alone, from a local or parameter that
nothing takes the address of, in whole or in part, or names in an asm block. sema refuses a
write by name under the guard, so only a pointer could change it, and none exists

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `eid` | the place |
| **returns** | true where nothing can change it |

### quiet_root

```mach
pub fun quiet_root(ctx: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId) opt[mach.front.resolve.SymbolId]
```

the local whose storage holds the place `eid`, where finding the place reads no value and has no effect: a variable
local to the function, or a field of a record reached through fields alone from one. an index reads its index, a
member through a pointer reads the pointer, a tag's payload checks its case, a union member and a projection name a
part of storage some other way, and a global or a module-qualified name is storage a call may reach, so each is
none and keeps the order the language states, the right side before the place

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `eid` | the place |
| **returns** | the local |

### literal_unseen

```mach
pub fun literal_unseen(ctx: *mach.lower.context.LowerContext, eid: mach.front.ast.id.ExprId, root: mach.front.resolve.SymbolId) bool
```

whether evaluating the literal `eid` cannot see the local `root`, so the literal may be built in it: `eid` names
`root` nowhere, and either no address into `root` exists (`SYM_FLAG_REACHED`), so no call or pointer reaches it, or
`eid` makes no call and reads nothing through a pointer (`reads_only_named`). a literal zeroes the members it omits
before it evaluates any it names, so a read of `root` anywhere in it, even of a member it never writes, rules it out

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `eid` | the literal |
| `root` | the local |
| **returns** | true where it may be built in the local |

### pointee_unseen

```mach
pub fun pointee_unseen(ctx: *mach.lower.context.LowerContext, lhs: mach.front.ast.id.ExprId, rhs: mach.front.ast.id.ExprId) bool
```

whether the literal `rhs` may be built in the place `lhs` a pointer reaches (`pointer_place`): the pointee may be
any storage an address exists of, so the literal makes no call, follows no pointer and reads only storage no address
of exists (`reads_only_named` with `unaddressed`)

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `lhs` | the place written |
| `rhs` | the literal |
| **returns** | true where it may be built there |

