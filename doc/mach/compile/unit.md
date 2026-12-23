[mach](../README.md) / [compile](README.md) / **unit**

# mach.compile.unit

one unit's object, normal or test, made in two steps: a unit is one module, or every module of an
artifact where the target's family compiles it whole. `lower` lowers the unit's
code into a mirl module on a heap of its own and hands both back as one value, which its
owner keeps until `compile` has bound the offers of other modules' bodies it was given,
verified it, written the views asked of it and compiled it into an object; `dnit` then tears
the heap down. compiling reads the lowered unit and its job and writes only what it returns,
so compiles of different units can run side by side on one shared target (mirl#406). each
step times the stages it runs and keeps the counts each owner holds of the module, for the
readout

Source: [`src/compile/unit.mach`](../../../src/compile/unit.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.backend`](backend.md), [`mach.compile.backend.compile`](backend/compile.md), [`mach.compile.offer`](offer.md), [`mach.lower.context`](../lower/context.md).

| Type | | |
| :--- | :--- | :--- |
| [`Lowered`](#lowered) | `rec` | a unit lowered and not yet compiled |
| [`Job`](#job) | `rec` | how one lowered unit is compiled, all of it read only to the step |
| [`Stats`](#stats) | `rec` | what compiling one lowered unit measured: mach's verifier and mirl's own stages and counts |
| [`Made`](#made) | `rec` | what compiling a unit made |

| Functions | |
| :--- | :--- |
| [`lower`](#lower) | lower the modules of one unit into one mirl module on a heap of its own |
| [`dnit`](#dnit) | tear down what `lower` made in `out`: the heap and the module on it, unless compiling tore them down |
| [`compile`](#compile) | compile a lowered unit into its object |

---

## Types

### Lowered

```mach
pub rec Lowered {
    src:       std.allocator.heap.Source;
    h:         std.allocator.heap.Heap;
    ir:        std.allocator.Allocator;
    m:         Module;
    facts:     mach.lower.context.Unit;
    lower:     std.chrono.duration.Duration;
    functions: u64;
    ir_count:  u64;
    bound:     mach.compile.offer.Bound;
    spent:     bool;
}
```

a unit lowered and not yet compiled. it lives where `lower` was told to put it until `dnit`

| Field | Type | |
| :--- | :--- | :--- |
| `src` | `std.allocator.heap.Source` | where the heap draws its spans from |
| `h` | `std.allocator.heap.Heap` | the heap the module lives on |
| `ir` | `std.allocator.Allocator` | the heap's allocator |
| `m` | `Module` | the module |
| `facts` | `mach.lower.context.Unit` | the facts its lowering kept, the holder's to give back or hand on |
| `lower` | `std.chrono.duration.Duration` | lowering the module into mirl |
| `functions` | `u64` | the module's functions, as mirl's module holds them |
| `ir_count` | `u64` | the instructions lowering built into its bodies, as mirl's bodies hold them |
| `bound` | `mach.compile.offer.Bound` | the other modules' offers of their bodies and the pieces of each the module binds before it is compiled (compile/offer), views of offers handed over, which outlive the compile, chosen on the unit's heap |
| `spent` | `bool` | compiling the module tore down the heap |

### Job

```mach
pub rec Job {
    back:       *mach.compile.backend.Back;
    codegen:    mach.compile.backend.compile.Codegen;
    out:        *std.allocator.Allocator;
    view_paths: [compile_view.COUNT]str;
    name:       str;
    timed:      bool;
    owner:      str;
}
```

how one lowered unit is compiled, all of it read only to the step

| Field | Type | |
| :--- | :--- | :--- |
| `back` | `*mach.compile.backend.Back` | the assembled target, shared by every step and never written |
| `codegen` | `mach.compile.backend.compile.Codegen` | how mirl compiles the module |
| `out` | `*std.allocator.Allocator` | where the object lives, which outlives the step |
| `view_paths` | `[compile_view.COUNT]str` | where each view of compile/view is written, by its row, "" for nowhere |
| `name` | `str` | the name of the object it makes, the module's or its test object's, no other object's in a link, which refusals name and the object's format may name symbols after |
| `timed` | `bool` | whether mirl times and counts its stages, which only a readout reads |
| `owner` | `str` | the dependency whose code the module is, which a refusal names, nil for the project being built |

### Stats

```mach
pub rec Stats {
    verify:   std.chrono.duration.Duration;
    verifies: u64;
    blocks:   u64;
    bytes:    u64;
    peak:     u64;
    mirl:     mirl.base.stats.Stats;
}
```

what compiling one lowered unit measured: mach's verifier and mirl's own stages and counts

| Field | Type | |
| :--- | :--- | :--- |
| `verify` | `std.chrono.duration.Duration` | mirl's verifier over the lowered module |
| `verifies` | `u64` | the verifier runs mach made over it |
| `blocks` | `u64` | the blocks the unit's heap allocated, lowering and compiling, as std's heap counts them, and not what the compile allocates on the object's allocator, which outlives the step |
| `bytes` | `u64` | the bytes of those allocations |
| `peak` | `u64` | the most bytes the unit's heap mapped |
| `mirl` | `mirl.base.stats.Stats` | mirl's stages and counts, masc's beside them, all zero for an untimed job |

### Made

```mach
pub rec Made {
    compiled: mach.compile.backend.compile.Compiled;
    stats:    Stats;
}
```

what compiling a unit made

| Field | Type | |
| :--- | :--- | :--- |
| `compiled` | `mach.compile.backend.compile.Compiled` | the unit's object and the warnings and remarks mirl gave, owned by the caller |
| `stats` | `Stats` | what the compile measured |

## Functions

### lower

```mach
pub fun lower(reqs: *mach.lower.context.LowerRequest, count: usize, back: *mach.compile.backend.Back, spans: *std.allocator.heap.Pool, out: *std.allocator.Allocator) res[*Lowered, mach.base.fail.Fail]
```

lower the modules of one unit into one mirl module on a heap of its own

| Parameter | |
| :--- | :--- |
| `reqs` | the requests naming the modules, whose `malloc` holds the facts and any refusal |
| `count` | how many |
| `back` | the back end, open for the build's target |
| `spans` | the pool the heap draws its spans from, which every unit of the build shares under its lock |
| `out` | holds the lowered unit until `dnit` |
| **returns** | the lowered unit, or why it was not lowered |

### dnit

```mach
pub fun dnit(out: *std.allocator.Allocator, l: *Lowered)
```

tear down what `lower` made in `out`: the heap and the module on it, unless compiling tore them
down. the facts are the holder's, who gives them back or hands them on

### compile

```mach
pub fun compile(job: *Job, l: *Lowered) res[Made, mach.compile.backend.compile.Unplaced]
```

compile a lowered unit into its object

compiling spends the module and tears down the unit's heap, so a lowered unit is compiled once

| Parameter | |
| :--- | :--- |
| `job` | how the unit is compiled |
| `l` | the lowered unit, still its holder's to `dnit` |
| **returns** | the object and what compiling it measured, or why it was not made, unplaced |

