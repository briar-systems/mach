[mach](../README.md) / [front](README.md) / **comptime**

# mach.front.comptime

the comptime evaluator: an expression's value under the capabilities of the phase that
asks, over the scope it runs in

Source: [`src/front/comptime.mach`](../../../src/front/comptime.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.float`](../base/float.md), [`mach.base.intern`](../base/intern.md), [`mach.front.ast`](ast.md), [`mach.front.ast.decl`](ast/decl.md), [`mach.front.ast.expr`](ast/expr.md), [`mach.front.ast.id`](ast/id.md), [`mach.front.ast.type`](ast/type.md), [`mach.front.comptime.capability`](comptime/capability.md), [`mach.front.comptime.failure`](comptime/failure.md), [`mach.front.comptime.scope`](comptime/scope.md), [`mach.front.comptime.value`](comptime/value.md).

| Functions | |
| :--- | :--- |
| [`evaluate`](#evaluate) | the compile-time value of an expression, with no float format given by its context |
| [`evaluate_function`](#evaluate_function) | the function an argument of a `$` parameter of function type names, as the phase resolves it, or the function an enclosing `$` parameter binds |
| [`evaluate_at_float_format`](#evaluate_at_float_format) | the compile-time value of an expression whose unsuffixed float literals read at `fmt` a secret is readable only under a `:>` or in lowering |
| [`evaluate_secret_at_float_format`](#evaluate_secret_at_float_format) | the value of the initializer of a constant whose declared type holds a secret, which may read other secret constants: the value it binds is secret in turn |
| [`declared_float_format`](#declared_float_format) | the float format a declared type spells: a primitive float name, read through `^` |
| [`error_message`](#error_message) | the message of a `$error(...)` directive |
| [`bind_pack_len`](#bind_pack_len) | bind the count of the pack function `d`'s pack under the pack's name in the open frame of `c`, which its instance reads as `.len` |
| [`names_case`](#names_case) | a literal head names a tag case, `T.c{...}` or `T.[c]{...}`, read as its phase reads it: the parser records the case only for a head with generic arguments, and name resolution splits the others, so the answer is complete once the literal's head has been bound |
| [`literal_head_type`](#literal_head_type) | the head type of a literal in either parsed spelling: the parser emits a positional `T.c{x}` as a lane list, which name resolution reads as a case construction once it learns the head names a case |
| [`literal_case`](#literal_case) | the case the head of the literal `e` selects, STR_NIL for a record literal or any other expression |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMPTIME_TYPE_NEEDS_INSTANCE_MSG` | `str` | `"a type comparison on an unsubstituted generic parameter is only decidable at an instantiation"` |  |
| `COMPTIME_IDENT_PER_INSTANCE_MSG` | `str` | `"identifier names a comptime parameter, which has a value only in each instance of its function"` |  |
| `COMPTIME_FIELD_UNKNOWN_MEMBER_MSG` | `str` | `` "a field descriptor has only `.name`, `.type`, and `.offset`" `` |  |
| `COMPTIME_CASE_UNKNOWN_MEMBER_MSG` | `str` | `` "a case descriptor has only `.name`, `.has_payload`, `.type`, `.offset`, and `.code`" `` |  |
| `COMPTIME_DESCRIPTOR_LAYOUT_MSG` | `str` | `"this descriptor's offset has no answer, because the layout of its owning type could not be determined"` |  |
| `COMPTIME_SECRET_MSG` | `str` | `` "a secret may not choose which code or layout exists, as a compile-time value does. declassify it where a public value is meant, as in `K:>u64`" `` |  |

## Functions

### evaluate

```mach
pub fun evaluate[T](
    c: *mach.front.comptime.scope.ComptimeCtx,
    cap_ctx: *T,
    caps: mach.front.comptime.capability.PhaseCapabilities[T],
    a: *mach.front.ast.Ast,
    source: str,
    e: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the compile-time value of an expression, with no float format given by its context

| Parameter | |
| :--- | :--- |
| `c` | the scope it reads and binds in |
| `cap_ctx` | the phase context |
| `caps` | the phase's capabilities |
| `a` | the tree |
| `source` | the tree's source text |
| `e` | the expression |
| `interner` | the interner its strings live in |
| **returns** | the value, or why it has none: refused, waiting on a phase or an instance, or internal |

### evaluate_function

```mach
pub fun evaluate_function[T](
    c: *mach.front.comptime.scope.ComptimeCtx,
    cap_ctx: *T,
    caps: mach.front.comptime.capability.PhaseCapabilities[T],
    a: *mach.front.ast.Ast,
    source: str,
    e: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the function an argument of a `$` parameter of function type names, as the phase resolves it, or
the function an enclosing `$` parameter binds. any other value is known only at run time

| Parameter | |
| :--- | :--- |
| `c` | the scope it reads and binds in |
| `cap_ctx` | the phase context |
| `caps` | the phase's capabilities |
| `a` | the tree |
| `source` | the tree's source text |
| `e` | the expression |
| `interner` | the interner its strings live in |
| **returns** | the function value, or why it has none |

### evaluate_at_float_format

```mach
pub fun evaluate_at_float_format[T](
    c: *mach.front.comptime.scope.ComptimeCtx,
    cap_ctx: *T,
    caps: mach.front.comptime.capability.PhaseCapabilities[T],
    a: *mach.front.ast.Ast,
    source: str,
    e: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner,
    fmt: mach.base.float.Format) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the compile-time value of an expression whose unsuffixed float literals read at `fmt`
a secret is readable only under a `:>` or in lowering

| Parameter | |
| :--- | :--- |
| `c` | the scope it reads and binds in |
| `cap_ctx` | the phase context |
| `caps` | the phase's capabilities |
| `a` | the tree |
| `source` | the tree's source text |
| `e` | the expression |
| `interner` | the interner its strings live in |
| `fmt` | the float format its context gives, FORMAT_NONE for none |
| **returns** | the value, or why it has none |

### evaluate_secret_at_float_format

```mach
pub fun evaluate_secret_at_float_format[T](
    c: *mach.front.comptime.scope.ComptimeCtx,
    cap_ctx: *T,
    caps: mach.front.comptime.capability.PhaseCapabilities[T],
    a: *mach.front.ast.Ast,
    source: str,
    e: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner,
    fmt: mach.base.float.Format) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value of the initializer of a constant whose declared type holds a secret, which may read
other secret constants: the value it binds is secret in turn

### declared_float_format

```mach
pub fun declared_float_format(a: *mach.front.ast.Ast, source: str, t: mach.front.ast.id.TypeId) mach.base.float.Format
```

the float format a declared type spells: a primitive float name, read through `^`

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `t` | the declared type syntax |
| **returns** | its format, FORMAT_NONE for a nil type, a generic name, a type that is no name or a name that is no float |

### error_message

```mach
pub fun error_message[T](
    c: *mach.front.comptime.scope.ComptimeCtx,
    cap_ctx: *T,
    caps: mach.front.comptime.capability.PhaseCapabilities[T],
    a: *mach.front.ast.Ast,
    source: str,
    eid: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner) res[str, mach.front.comptime.failure.EvalFail]
```

the message of a `$error(...)` directive

| Parameter | |
| :--- | :--- |
| `c` | the scope it is evaluated in |
| `cap_ctx` | the phase context |
| `caps` | the phase's capabilities |
| `a` | the tree |
| `source` | the tree's source text |
| `eid` | the directive's call |
| `interner` | the interner its strings live in |
| **returns** | the message, borrowed from the interner, or a refusal for a malformed directive or a message that is no string, or the failure of evaluating it |

### bind_pack_len

```mach
pub fun bind_pack_len(c: *mach.front.comptime.scope.ComptimeCtx, interner: *mach.base.intern.Interner, source: str, a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl, count: u32) err[mach.base.fail.Fail]
```

bind the count of the pack function `d`'s pack under the pack's name in the open frame of `c`,
which its instance reads as `.len`. the pack itself has no comptime value, so nothing else reads it

| Parameter | |
| :--- | :--- |
| `c` | the comptime scope, with a frame open for the instance |
| `interner` | the string store |
| `source` | the text of the file declaring `d` |
| `a` | the tree holding `d` |
| `d` | the function, whose last parameter is the pack |
| `count` | how many elements the instance's pack holds |
| **returns** | ok, or the failure binding it |

### names_case

```mach
pub fun names_case(head: mach.front.ast.type.Type) bool
```

a literal head names a tag case, `T.c{...}` or `T.[c]{...}`, read as its phase reads it: the
parser records the case only for a head with generic arguments, and name resolution splits the
others, so the answer is complete once the literal's head has been bound

### literal_head_type

```mach
pub fun literal_head_type(e: *mach.front.ast.expr.Expr) mach.front.ast.id.TypeId
```

the head type of a literal in either parsed spelling: the parser emits a positional `T.c{x}` as a
lane list, which name resolution reads as a case construction once it learns the head names a case

### literal_case

```mach
pub fun literal_case[T](
    c: *mach.front.comptime.scope.ComptimeCtx,
    cap_ctx: *T,
    caps: mach.front.comptime.capability.PhaseCapabilities[T],
    a: *mach.front.ast.Ast,
    source: str,
    e: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner) res[mach.base.intern.StrId, mach.front.comptime.failure.EvalFail]
```

the case the head of the literal `e` selects, STR_NIL for a record literal or any other expression

