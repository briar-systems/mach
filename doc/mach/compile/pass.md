[mach](../README.md) / [compile](README.md) / **pass**

# mach.compile.pass

what one codegen pass holds while it runs: the products its lowerings read and the stores it froze

a pass is a value of the function that runs it, which the project names for as long as the pass
runs, so nothing of it outlives the pass. on a crew the session's type table and interner are
frozen and each unit lowers into stores of its own over them (compile/passes). on one thread
nothing is frozen and a unit writes the session's stores itself.

Source: [`src/compile/pass.mach`](../../../src/compile/pass.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.session`](../session.md), [`mach.session.query`](../session/query.md), [`mach.type`](../type.md).

| Type | | |
| :--- | :--- | :--- |
| [`Pass`](#pass) | `rec` | one codegen pass under way |

| Functions | |
| :--- | :--- |
| [`init`](#init) | a pass that gathered no product and froze nothing |
| [`dnit`](#dnit) | release a pass, whose stores are thawed |
| [`frozen`](#frozen) | whether the pass froze the session's stores, so a unit lowers into stores of its own |
| [`freeze`](#freeze) | the session's type table and interner frozen for a pass on a crew: each of the session's handles names a child over the frozen store, which the owner writes until the pass ends, and every unit lowers into a layer of its own over the frozen table and names its strings in a child of its own over the frozen interner |
| [`thaw`](#thaw) | the owner's children folded back into the session's table and interner when the pass ends, every id they gave standing |

---

## Types

### Pass

```mach
pub rec Pass {
    views:        mach.session.query.Views;
    types:        *mach.type.TypeInterner;
    types_merged: u32;
    names:        *mach.base.intern.Interner;
    names_merged: usize;
}
```

one codegen pass under way

| Field | Type | |
| :--- | :--- | :--- |
| `views` | `mach.session.query.Views` | what the pass's lowerings read of other products, gathered when the pass starts |
| `types` | `*mach.type.TypeInterner` | the session's type table as the pass froze it, which every lowering layers its own types over while the session's handle names the owner's layer, nil when nothing is frozen |
| `types_merged` | `u32` | how many types the owner's layer holds from merged lowerings, which is every type it holds: a lowering reads the frozen table, so a type the owner made itself would be one it cannot see |
| `names` | `*mach.base.intern.Interner` | the session's interner as the pass froze it, which every lowering names its own strings over while the session's handle names the owner's child of it, nil when nothing is frozen |
| `names_merged` | `usize` | how many strings the owner's child holds from merged lowerings, which is every string it holds: the owner names strings only by merging units, in their order |

## Functions

### init

```mach
pub fun init(a: *std.allocator.Allocator) Pass
```

a pass that gathered no product and froze nothing

| Parameter | |
| :--- | :--- |
| `a` | the allocator its views are held in |
| **returns** | the pass, released with `dnit` |

### dnit

```mach
pub fun dnit(r: *Pass)
```

release a pass, whose stores are thawed

| Parameter | |
| :--- | :--- |
| `r` | the pass |

### frozen

```mach
pub fun frozen(r: *Pass) bool
```

whether the pass froze the session's stores, so a unit lowers into stores of its own

| Parameter | |
| :--- | :--- |
| `r` | the pass |
| **returns** | true from `freeze` to `thaw` |

### freeze

```mach
pub fun freeze(r: *Pass, s: *mach.session.Session) err[mach.base.fail.Fail]
```

the session's type table and interner frozen for a pass on a crew: each of the session's handles names a
child over the frozen store, which the owner writes until the pass ends, and every unit lowers into a
layer of its own over the frozen table and names its strings in a child of its own over the frozen
interner. a frozen store takes nothing new, so a lowering reads it without a lock. every field table a
lowering reads is already published there: a lowering reads the field graphs of the modules whose
typed definitions the pass's inputs acquired, which installed them (frontend.sema_kept)

| Parameter | |
| :--- | :--- |
| `r` | the pass, which nothing is frozen for yet |
| `s` | the session whose stores freeze |
| **returns** | ok, or the refused allocation, which leaves the session's stores as they were |

### thaw

```mach
pub fun thaw(r: *Pass, s: *mach.session.Session) err[mach.base.fail.Fail]
```

the owner's children folded back into the session's table and interner when the pass ends, every id they
gave standing

| Parameter | |
| :--- | :--- |
| `r` | the pass, left with nothing frozen |
| `s` | the session `freeze` was given |
| **returns** | ok, also where nothing was frozen, or the failure of a fold |

