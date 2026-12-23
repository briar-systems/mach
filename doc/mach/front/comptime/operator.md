[mach](../../README.md) / [front](../README.md) / [comptime](README.md) / **operator**

# mach.front.comptime.operator

what an operator makes of its operands, over whatever holds them: the syntax an evaluation walks,
or the formula of an open array length. the operands give each other a type by one set of rules, so
a length an instance settles is the length the same expression has anywhere else

Source: [`src/front/comptime/operator.mach`](../../../../src/front/comptime/operator.mach)

Uses types from [`mach.base.intern`](../../base/intern.md), [`mach.front.ast.expr`](../ast/expr.md), [`mach.front.comptime.failure`](failure.md), [`mach.front.comptime.value`](value.md), [`mach.target.facts`](../../target/facts.md).

| Type | | |
| :--- | :--- | :--- |
| [`Side`](#side) | `def` | which part of an operation is asked about: an operand, a unary one's its left, or the whole |
| [`Operands`](#operands) | `rec` | the operands of one operation |

| Functions | |
| :--- | :--- |
| [`binary`](#binary) | the value of a binary operation other than `&&` and `\|\|` |
| [`unary`](#unary) | the value of a unary operation other than an address and a dereference |
| [`logical`](#logical) | the value of `&&` or `\|\|` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `SIDE_LEFT` | `Side` | `0` |  |
| `SIDE_RIGHT` | `Side` | `1` |  |
| `SIDE_WHOLE` | `Side` | `2` |  |

## Types

### Side

```mach
pub def Side: u8
```

which part of an operation is asked about: an operand, a unary one's its left, or the whole

### Operands

```mach
pub rec Operands[S] {
    src:      *S;
    read:     fun(*S, Side, mach.front.comptime.value.Expected) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail];
    typed:    fun(*S, Side, mach.front.comptime.value.CTValue) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail];
    literal:  bool;
    interner: *mach.base.intern.Interner;
    nans:     mach.target.facts.Nans;
    arch_id:  u32;
}
```

the operands of one operation

| Field | Type | |
| :--- | :--- | :--- |
| `src` | `*S` | what holds them |
| `read` | `fun(*S, Side, mach.front.comptime.value.Expected) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]` | the value of an operand read at a type |
| `typed` | `fun(*S, Side, mach.front.comptime.value.CTValue) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]` | an integer at the type type checking gave a part of the operation, nil in a phase that knows no types |
| `literal` | `bool` | whether the left operand is a lone unsuffixed literal |
| `interner` | `*mach.base.intern.Interner` | holds the text of a refusal |
| `nans` | `mach.target.facts.Nans` | the target's rule for the nan a float operation returns |
| `arch_id` | `u32` | the target a refusal names |

## Functions

### binary

```mach
pub fun binary[S](o: *Operands[S], op: mach.front.ast.expr.BinOp, at: mach.front.comptime.value.Expected) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value of a binary operation other than `&&` and `||`. an operand with no type of its own is read
at the type of the one beside it

| Parameter | |
| :--- | :--- |
| `o` | the operands |
| `op` | the operator |
| `at` | what the operation is read at |
| **returns** | its value, or why it has none |

### unary

```mach
pub fun unary[S](o: *Operands[S], op: mach.front.ast.expr.UnOp, at: mach.front.comptime.value.Expected) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value of a unary operation other than an address and a dereference

| Parameter | |
| :--- | :--- |
| `o` | the operand, on the left |
| `op` | the operator |
| `at` | what the operation is read at |
| **returns** | its value, or why it has none |

### logical

```mach
pub fun logical[S](o: *Operands[S], op: mach.front.ast.expr.BinOp) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value of `&&` or `||`. a left operand that decides leaves the right one unread

| Parameter | |
| :--- | :--- |
| `o` | the operands |
| `op` | the operator |
| **returns** | its value, or why it has none |

