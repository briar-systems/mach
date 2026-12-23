[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **formula**

# mach.front.sema.formula

the formula of an open array length: the expression a generic declares, kept as text over the types
it reads, so it is the same length wherever it is spelled alike and an instance settles it with no
syntax at hand

an open length is an instance of a TYPE_FORMULA at those types (mach.type), so what the type store
does to an instance's arguments, it does to a formula's. the text is a run of words, one node after
another with each operation before its operands. a node is its letter, the operand index of the type
type checking gave it, and what its letter takes:

  v width unsigned hold high low    an integer
  l width unsigned hold high low    an integer a lone unsuffixed literal spells
  f format bits                     a float
  m intrinsic type                  a size, an alignment, an element count or an identity
  o type member                     the offset of a member
  q query type                      a question about a type, as `$is_record`
  u operator node                   a unary operation
  b operator node node              a binary operation
  c reinterpret type type node      a cast from the first type to the second

Source: [`src/front/sema/formula.mach`](../../../../src/front/sema/formula.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.front.ast.expr`](../ast/expr.md), [`mach.front.comptime.intrinsic`](../comptime/intrinsic.md), [`mach.front.comptime.value`](../comptime/value.md), [`mach.type`](../../type.md), [`mach.type.kind`](../../type/kind.md).

| Type | | |
| :--- | :--- | :--- |
| [`NodeKind`](#nodekind) | `def` | what a node is, the letter its text starts with |
| [`Writer`](#writer) | `rec` | a formula being written: its text so far, the types it reads, each once, and the first failure met |
| [`Formula`](#formula) | `rec` | an open length as it is read: its text and where the types it reads start in the store's pool |
| [`Node`](#node) | `rec` | one node of a formula |

| Functions | |
| :--- | :--- |
| [`writer_init`](#writer_init) | an empty formula, released with writer_dnit |
| [`writer_dnit`](#writer_dnit) | release what a writer holds |
| [`write_value`](#write_value) | appends a constant number |
| [`write_measure`](#write_measure) | appends what the layout intrinsic `id`, any but `$offset_of`, answers of `of` |
| [`write_offset`](#write_offset) | appends the offset of the member of `of` named `member` |
| [`write_query`](#write_query) | appends the answer of the type question `id`, as `$is_record`, about `of` |
| [`write_unary`](#write_unary) | appends a unary operation, whose operand's node is written next |
| [`write_binary`](#write_binary) | appends a binary operation, whose left and right operands' nodes are written next |
| [`write_cast`](#write_cast) | appends a cast from `from` to `to`, whose operand's node is written next |
| [`finish`](#finish) | the open length the formula written is, at the types it reads |
| [`of`](#of) | the formula of the open length `length` |
| [`read`](#read) | the node of a formula at `at` |
| [`word_len`](#word_len) | how long the word `text` starts with is, as an offset's member stands in a formula |
| [`skip`](#skip) | where the node past the one at `at` and everything under it starts, the end of the text when none does |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NODE_VALUE` | `NodeKind` | `'v'` |  |
| `NODE_LITERAL` | `NodeKind` | `'l'` |  |
| `NODE_FLOAT` | `NodeKind` | `'f'` |  |
| `NODE_MEASURE` | `NodeKind` | `'m'` |  |
| `NODE_OFFSET` | `NodeKind` | `'o'` |  |
| `NODE_QUERY` | `NodeKind` | `'q'` |  |
| `NODE_UNARY` | `NodeKind` | `'u'` |  |
| `NODE_BINARY` | `NodeKind` | `'b'` |  |
| `NODE_CAST` | `NodeKind` | `'c'` |  |

## Types

### NodeKind

```mach
pub def NodeKind: u8
```

what a node is, the letter its text starts with

### Writer

```mach
pub rec Writer {
    text:     std.collections.vector.Vector[u8];
    operands: std.collections.vector.Vector[mach.type.kind.TypeId];
    failure:  err[mach.base.fail.Fail];
}
```

a formula being written: its text so far, the types it reads, each once, and the first failure met

### Formula

```mach
pub rec Formula {
    types: *mach.type.TypeInterner;
    text:  str;
    start: u32;
    count: u32;
}
```

an open length as it is read: its text and where the types it reads start in the store's pool

### Node

```mach
pub rec Node {
    kind:    NodeKind;
    ty:      mach.type.kind.TypeId;
    code:    u64;
    lhs:     mach.type.kind.TypeId;
    rhs:     mach.type.kind.TypeId;
    value:   mach.front.comptime.value.CTValue;
    member:  str;
    operand: usize;
}
```

one node of a formula. what a kind has no use for is zero

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `NodeKind` | what it is |
| `ty` | `mach.type.kind.TypeId` | the type type checking gave it |
| `code` | `u64` | the intrinsic, the question or the operator, or 1 for a cast that reinterprets |
| `lhs` | `mach.type.kind.TypeId` | the type it reads, the source of a cast |
| `rhs` | `mach.type.kind.TypeId` | the destination of a cast |
| `value` | `mach.front.comptime.value.CTValue` | a number's value |
| `member` | `str` | an offset's member, in the formula's text for `word_len` bytes |
| `operand` | `usize` | where its first operand's node starts, and past a node with none where the next one does |

## Functions

### writer_init

```mach
pub fun writer_init(a: *std.allocator.Allocator) Writer
```

an empty formula, released with writer_dnit

### writer_dnit

```mach
pub fun writer_dnit(w: *Writer)
```

release what a writer holds

### write_value

```mach
pub fun write_value(w: *Writer, ty: mach.type.kind.TypeId, v: mach.front.comptime.value.CTValue, literal: bool)
```

appends a constant number

| Parameter | |
| :--- | :--- |
| `w` | the formula |
| `ty` | the type type checking gave it |
| `v` | the integer or float |
| `literal` | whether a lone unsuffixed literal spells it |

### write_measure

```mach
pub fun write_measure(w: *Writer, ty: mach.type.kind.TypeId, id: mach.front.comptime.intrinsic.Id, of: mach.type.kind.TypeId)
```

appends what the layout intrinsic `id`, any but `$offset_of`, answers of `of`

### write_offset

```mach
pub fun write_offset(w: *Writer, ty: mach.type.kind.TypeId, of: mach.type.kind.TypeId, member: str)
```

appends the offset of the member of `of` named `member`

### write_query

```mach
pub fun write_query(w: *Writer, ty: mach.type.kind.TypeId, id: mach.front.comptime.intrinsic.Id, of: mach.type.kind.TypeId)
```

appends the answer of the type question `id`, as `$is_record`, about `of`

### write_unary

```mach
pub fun write_unary(w: *Writer, ty: mach.type.kind.TypeId, op: mach.front.ast.expr.UnOp)
```

appends a unary operation, whose operand's node is written next

### write_binary

```mach
pub fun write_binary(w: *Writer, ty: mach.type.kind.TypeId, op: mach.front.ast.expr.BinOp)
```

appends a binary operation, whose left and right operands' nodes are written next

### write_cast

```mach
pub fun write_cast(w: *Writer, ty: mach.type.kind.TypeId, reinterpret: bool, from: mach.type.kind.TypeId, to: mach.type.kind.TypeId)
```

appends a cast from `from` to `to`, whose operand's node is written next

### finish

```mach
pub fun finish(w: *Writer, types: *mach.type.TypeInterner, names: *mach.base.intern.Interner) res[mach.type.kind.TypeId, mach.base.fail.Fail]
```

the open length the formula written is, at the types it reads

| Parameter | |
| :--- | :--- |
| `w` | the formula |
| `types` | the store it is interned in |
| `names` | the interner its text is named in |
| **returns** | the interned length, or the first failure the writing met |

### of

```mach
pub fun of(types: *mach.type.TypeInterner, names: *mach.base.intern.Interner, length: mach.type.kind.TypeId) opt[Formula]
```

the formula of the open length `length`

| Parameter | |
| :--- | :--- |
| `types` | the store holding it |
| `names` | the interner its text is named in |
| `length` | an instance of a TYPE_FORMULA |
| **returns** | the formula, borrowed from the interner, none for a type that is no open length |

### read

```mach
pub fun read(f: *Formula, at: usize) opt[Node]
```

the node of a formula at `at`

| Parameter | |
| :--- | :--- |
| `f` | the formula |
| `at` | where the node starts, 0 for the whole length's |
| **returns** | the node, none where the text holds no node |

### word_len

```mach
pub fun word_len(text: str) usize
```

how long the word `text` starts with is, as an offset's member stands in a formula

### skip

```mach
pub fun skip(f: *Formula, at: usize) opt[usize]
```

where the node past the one at `at` and everything under it starts, the end of the text when none does

| Parameter | |
| :--- | :--- |
| `f` | the formula |
| `at` | where the node starts |
| **returns** | the next node's start, none where the text holds no node |

