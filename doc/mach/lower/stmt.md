[mach](../README.md) / [lower](README.md) / **stmt**

# mach.lower.stmt

the lowering of statements, with `asm` blocks and the comptime `$if` and `$each` among them

an `asm` block reaches mirl as inline assembly whose `{name}` substitutions are placed by what
they name: a constant or a scalar local by its value, any other local as a memory operand bound
to its slot. a `$each` is lowered once per element of the array value sema recorded for it.

Source: [`src/lower/stmt.mach`](../../../src/lower/stmt.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.lower.context`](context.md), [`mach.type.kind`](../type/kind.md).

| Functions | |
| :--- | :--- |
| [`lower_stmt`](#lower_stmt) | lower the statement `sid` into the function being built, at its own source location |
| [`lower_body`](#lower_body) | lower the body of the function being built, whose block a debugger reads the locals of beside the parameters unless one takes the name of a parameter it then hides |
| [`is_pack_type`](#is_pack_type) | whether `t` is the type of a pack parameter |

---

## Functions

### lower_stmt

```mach
pub fun lower_stmt(ctx: *mach.lower.context.LowerContext, sid: mach.front.ast.id.StmtId) err[mach.base.fail.Fail]
```

lower the statement `sid` into the function being built, at its own source location

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context, positioned in the block the statement continues |
| `sid` | the statement |
| **returns** | ok, or the failure located at the statement, a statement nested past the stack's reach refused |

### lower_body

```mach
pub fun lower_body(ctx: *mach.lower.context.LowerContext, body: mach.front.ast.id.StmtId, start: u32, len: u32) err[mach.base.fail.Fail]
```

lower the body of the function being built, whose block a debugger reads the locals of beside the parameters unless
one takes the name of a parameter it then hides

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `body` | the body's statement |
| `start` | the first of the function's parameters in the pool of typed names |
| `len` | how many it has |
| **returns** | ok, or the failure located at the statement |

### is_pack_type

```mach
pub fun is_pack_type(ctx: *mach.lower.context.LowerContext, t: mach.type.kind.TypeId) bool
```

whether `t` is the type of a pack parameter

| Parameter | |
| :--- | :--- |
| `ctx` | the lowering context |
| `t` | the type |
| **returns** | true where it is |

