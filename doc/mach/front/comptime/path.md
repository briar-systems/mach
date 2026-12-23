[mach](../../README.md) / [front](../README.md) / [comptime](README.md) / **path**

# mach.front.comptime.path

the comptime path registry: one row per `$root.segment...` path the compiler
answers, matched once against a written path's segments

a row names the value its path reads. the evaluator reads it by that id and
never by a segment's spelling. a path that matches no row is refused with the
message of the most specific family it falls in, or, when a previous major
named its leading segments, with the name this one gives them. a new path is a row here and its read

Source: [`src/front/comptime/path.mach`](../../../../src/front/comptime/path.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.comptime.failure`](failure.md), [`mach.front.comptime.scope`](scope.md), [`mach.front.comptime.value`](value.md).

| Type | | |
| :--- | :--- | :--- |
| [`Read`](#read) | `def` | what a path reads |
| [`Row`](#row) | `rec` | one path |

| Functions | |
| :--- | :--- |
| [`lookup`](#lookup) | the row a written path matches, called or not |
| [`unknown`](#unknown) | the refusal of a path no row matches |
| [`varies`](#varies) | whether the expression `e` is a path whose value two builds of one source may read differently (Row.varies) |
| [`eval_path`](#eval_path) | the value of a rooted comptime path expression `$root.segment...` |
| [`resolve_comptime_path`](#resolve_comptime_path) | the value of a written comptime path given as its segments |
| [`sys_tag_for`](#sys_tag_for) | the tag of `$mach.sys.<name>`: the position of mink's system of that name |
| [`arch_tag_for`](#arch_tag_for) | the tag of `$mach.arch.<name>`: the position of mink's architecture of that name |
| [`abi_tag_for`](#abi_tag_for) | the tag of `$mach.abi.<name>`: the spelling's place among mink's conventions |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `READ_SYS_TAG` | `Read` | `4` |  |
| `READ_ARCH_TAG` | `Read` | `5` |  |
| `READ_ABI_TAG` | `Read` | `6` |  |
| `READ_MODE_TAG` | `Read` | `7` |  |
| `READ_BUILD_CT_MUL` | `Read` | `22` |  |
| `READ_REFUSED` | `Read` | `30` |  |
| `READ_RESERVED` | `Read` | `31` |  |
| `COMPTIME_BARE_IDENT_MSG` | `str` | `` "comptime parameters are referenced without `$`. a comptime path starts at `$mach`, `$project` or `$bin`" `` | the refusal of a comptime parameter spelled with a `$` |
| `MODE_DEBUG` | `u32` | `0` | the values of `$mach.build.mode`, each its tag's place in MODES |
| `MODE_RELEASE` | `u32` | `1` |  |
| `MODE_COUNT` | `usize` | `2` | the `$mach.mode.*` tags, each at its mode's value |
| `SIMD_COUNT` | `usize` | `2` | the `$mach.simd.*` tags, each at its lever's value in the manifest model |

## Types

### Read

```mach
pub def Read: u8
```

what a path reads. `Row.arg` refines the version components, 0 major, 1 minor and 2 patch

### Row

```mach
pub rec Row {
    path:   str;
    read:   Read;
    arg:    u32;
    call:   bool;
    varies: bool;
    note:   str;
}
```

one path

| Field | Type | |
| :--- | :--- | :--- |
| `path` | `str` | its segments after the `$`, `.`-separated, where `*` is any one segment |
| `arg` | `u32` | what `read` needs beyond the path, a version component |
| `call` | `bool` | the path is called with arguments, `$mach.build.ct_mul(op, width)` |
| `varies` | `bool` | two builds of one source that link into one image may read it differently, so an instance whose modules read it is named for its value (compile/facts). the target and its instruction set are not such a fact, since the link holds every input to one |
| `note` | `str` | the refusal READ_REFUSED and READ_RESERVED report |

## Functions

### lookup

```mach
pub fun lookup(source: str, stack: *mach.base.source.Span, depth: u32, call: bool) *Row
```

the row a written path matches, called or not. nil when none does. `stack`
holds its `depth` segments innermost first, the root at `depth - 1`

### unknown

```mach
pub fun unknown(source: str, stack: *mach.base.source.Span, depth: u32) str
```

the refusal of a path no row matches. nil when its root names no family

### varies

```mach
pub fun varies(a: *mach.front.ast.Ast, source: str, e: mach.front.ast.id.ExprId) bool
```

whether the expression `e` is a path whose value two builds of one source may read differently
(Row.varies)

| Parameter | |
| :--- | :--- |
| `a` | the tree |
| `source` | the tree's source text |
| `e` | the expression, of any kind |
| **returns** | true for such a path, written whole, and false for anything else |

### eval_path

```mach
pub fun eval_path(
    c: *mach.front.comptime.scope.ComptimeCtx,
    a: *mach.front.ast.Ast,
    source: str,
    e: mach.front.ast.id.ExprId,
    interner: *mach.base.intern.Interner) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value of a rooted comptime path expression `$root.segment...`

| Parameter | |
| :--- | :--- |
| `c` | the scope whose environment the path reads |
| `a` | the tree |
| `source` | the tree's source text |
| `e` | the outermost member of the path, or the bare `$name` |
| `interner` | the interner names are ids in |
| **returns** | the value, or a refusal for a path deeper than 16 segments, one not rooted at a `$` identifier, one no row matches or one whose value the build does not have |

### resolve_comptime_path

```mach
pub fun resolve_comptime_path(c: *mach.front.comptime.scope.ComptimeCtx, source: str, file: mach.base.source.FileId, stack: *mach.base.source.Span, depth: u32, interner: *mach.base.intern.Interner) res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail]
```

the value of a written comptime path given as its segments

| Parameter | |
| :--- | :--- |
| `c` | the scope whose environment the path reads |
| `source` | the text the segments index |
| `file` | the file the path is written in, which `$mach.source.line` reads |
| `stack` | the `depth` segments innermost first, the root at `depth - 1` |
| `depth` | how many segments |
| `interner` | the interner names are ids in |
| **returns** | the value, or a refusal naming the family an unknown path falls in, a root that is no comptime path or a value the build does not have |

### sys_tag_for

```mach
pub fun sys_tag_for(name: View) res[u32, mach.base.fail.Fail]
```

the tag of `$mach.sys.<name>`: the position of mink's system of that name

### arch_tag_for

```mach
pub fun arch_tag_for(name: View) res[u32, mach.base.fail.Fail]
```

the tag of `$mach.arch.<name>`: the position of mink's architecture of that name

### abi_tag_for

```mach
pub fun abi_tag_for(name: View) res[u32, mach.base.fail.Fail]
```

the tag of `$mach.abi.<name>`: the spelling's place among mink's conventions

