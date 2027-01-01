[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **growth**

# mach.front.sema.growth

which of a module's templates can instantiate themselves without end

the graph is over declarations: a node is one parameter of one template of the module, a
type parameter, a comptime value parameter or the pack, and an edge says that parameter
flows into an argument of a template a call in the body names. an edge grows when the
argument derives from the parameter without being it: `f[*T]` from `T`, `f(n + 1)` from
`n`, a pack forwarded with more elements than it had, or an element derived from one of
the pack's. a cycle with a growing edge mints a fresh instance at every trip around it, so
only a comptime gate on it can stop it. a call inside a comptime arm or an `$each` is gated.
one outside both is reached by every instance of its caller. a cycle all of whose edges are
ungated and one of which grows never stops, and is refused before any of it is expanded.
every other instantiation is finite: outside a growing cycle by construction, and inside
one only as far as its gates let it run, which is as far as the program asks. a call to
another module's template cannot come back, since modules do not import each other in a
cycle

Source: [`src/front/sema/growth.mach`](../../../../src/front/sema/growth.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.resolve`](../resolve.md), [`mach.session.module`](../../session/module.md), [`mach.session.stores`](../../session/stores.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.remap`](../../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`Cycle`](#cycle) | `rec` | a growing cycle: the templates on it, and whether it is refused, at the growing call of its ungated part and the templates that call joins |
| [`Analysis`](#analysis) | `rec` | nested: the walk met a body nested deeper than the stack lets it descend, at nested_at, and left the rest of that body unwalked |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty analysis, with no cycles |
| [`dnit`](#dnit) | release an analysis |
| [`remap`](#remap) | the names `an` holds rewritten to where a merge put them |
| [`cycle_of`](#cycle_of) | the growing cycle declaration `decl` lies on |
| [`fun_is_template`](#fun_is_template) | a generic, a function with a comptime value parameter, or one with a pack: emitted only as its instances |
| [`analyze`](#analyze) | the growing cycles of a module's templates |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NONE` | `u32` | `0xFFFFFFFF` | no node, no parameter slot and no cycle |

## Types

### Cycle

```mach
pub rec Cycle {
    members: mach.base.intern.StrId;
    refused: bool;
    site:    mach.base.source.Span;
    caller:  mach.base.intern.StrId;
    callee:  mach.base.intern.StrId;
}
```

a growing cycle: the templates on it, and whether it is refused, at the growing call of
its ungated part and the templates that call joins

### Analysis

```mach
pub rec Analysis {
    alloc:     *std.allocator.Allocator;
    cycle_of:  std.collections.map.Map[u32, u32];
    cycles:    std.collections.vector.Vector[Cycle];
    nested:    bool;
    nested_at: mach.base.source.Span;
}
```

nested: the walk met a body nested deeper than the stack lets it descend, at nested_at,
and left the rest of that body unwalked

## Functions

### init

```mach
pub fun init(alloc: *std.allocator.Allocator) Analysis
```

an empty analysis, with no cycles

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator its tables are held in |
| **returns** | the analysis, released with `dnit` |

### dnit

```mach
pub fun dnit(an: *Analysis)
```

release an analysis. a nil one, or one never made, holds nothing

### remap

```mach
pub fun remap(an: *Analysis, r: *mach.type.remap.Remap)
```

the names `an` holds rewritten to where a merge put them

| Parameter | |
| :--- | :--- |
| `an` | the analysis |
| `r` | where the merged layer's ids landed |

### cycle_of

```mach
pub fun cycle_of(an: *Analysis, decl: mach.front.ast.id.DeclId) opt[*Cycle]
```

the growing cycle declaration `decl` lies on

| Parameter | |
| :--- | :--- |
| `an` | the finished analysis of the module declaring it |
| `decl` | the declaration |
| **returns** | the cycle, owned by the analysis, or none when it lies on none |

### fun_is_template

```mach
pub fun fun_is_template(a: *mach.front.ast.Ast, d: *mach.front.ast.decl.Decl) bool
```

a generic, a function with a comptime value parameter, or one with a pack: emitted only
as its instances

### analyze

```mach
pub fun analyze(s: *mach.session.stores.Stores, a: *mach.front.ast.Ast, rr: *mach.front.resolve.ResolveResult, source: str, typed: *mach.type.kind.TypeId, own: mach.session.module.ModuleId,
    alloc: *std.allocator.Allocator) res[Analysis, mach.base.fail.Fail]
```

the growing cycles of a module's templates

| Parameter | |
| :--- | :--- |
| `s` | the stores |
| `a` | the module's syntax |
| `rr` | its resolution |
| `source` | its text |
| `typed` | the type each of its type nodes has in its template, an error type for one that only an instance or an iteration gives |
| `own` | the module |
| `alloc` | the allocator the analysis is held in |
| **returns** | the analysis, empty without syntax or a resolution, or the internal failure |

