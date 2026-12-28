[mach](../../README.md) / [compile](../README.md) / [backend](README.md) / **compile**

# mach.compile.backend.compile

one mirl module compiled on the back half's prepared target, and what mirl and masc said of it
in mach's terms: a refusal as the failure it is reported under, with the source location mirl
states for it, and each warning mirl returns as a failure of the warning's kind, located the
same way. the compile reads the module alone and leaves each failure unplaced, and the caller
places it in the build's sources with `placed` and reports it

Source: [`src/compile/backend/compile.mach`](../../../../src/compile/backend/compile.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.source`](../../base/source.md), [`mach.compile.remark`](../remark.md), [`mach.compile.view`](../view.md), [`mach.lower.context`](../../lower/context.md).

| Type | | |
| :--- | :--- | :--- |
| [`Compiled`](#compiled) | `rec` | what compiling a module made, owned by the caller and given back with `dnit`, or the warnings and remarks alone with `warnings_dnit` once the object has moved on |
| [`Remark`](#remark) | `rec` | a remark before the build maps its source locations |
| [`Unplaced`](#unplaced) | `rec` | a failure of the compile before `placed` puts it in the build's sources |
| [`Spot`](#spot) | `rec` | a source position as mirl's debug table states it |
| [`Codegen`](#codegen) | `rec` | how mirl compiles a module, the same for every unit of a build |

| Functions | |
| :--- | :--- |
| [`compile`](#compile) | compile the mirl module `m` to mink's object |
| [`warnings_dnit`](#warnings_dnit) | give back the warnings and remarks of what `compile` made, which own their text and places through `a`, the allocator it was given |
| [`remark_dnit`](#remark_dnit) | give back what a remark owns through `a` |
| [`unplaced_dnit`](#unplaced_dnit) | give back a failure of the compile, placed or not: its text and places, and the paths of the spots it still holds, all owned through `a`, the allocator the compile was given |
| [`placed`](#placed) | the failure `u` placed in the build's sources |
| [`remark_placed`](#remark_placed) | the remark `r` placed in the build's sources |
| [`dnit`](#dnit) | give back what `compile` made: its object, its warnings and its remarks |
| [`unverified`](#unverified) | mirl's verifier's refusal `e` of the lowered module `name`, a defect of the lowering, in mirl's words and at the source location mirl states for the instruction it names |
| [`bare`](#bare) | the failure `f` with no spot |

---

## Types

### Compiled

```mach
pub rec Compiled {
    object:   Object;
    warnings: std.collections.vector.Vector[Unplaced];
    remarks:  std.collections.vector.Vector[Remark];
}
```

what compiling a module made, owned by the caller and given back with `dnit`, or the warnings and remarks alone
with `warnings_dnit` once the object has moved on

| Field | Type | |
| :--- | :--- | :--- |
| `object` | `Object` | the module's object |
| `warnings` | `std.collections.vector.Vector[Unplaced]` | the warnings mirl gave, each a failure of its warning's kind with where mirl states it |
| `remarks` | `std.collections.vector.Vector[Remark]` | the remarks mirl gave |

### Remark

```mach
pub rec Remark {
    missed:    mirl.target.remark.Missed;
    cause:     mirl.target.remark.Cause;
    function:  str;
    at:        opt[Spot];
    against:   opt[Spot];
    parameter: str;
}
```

a remark before the build maps its source locations

| Field | Type | |
| :--- | :--- | :--- |
| `missed` | `mirl.target.remark.Missed` | the optimization missed |
| `cause` | `mirl.target.remark.Cause` | why, as mirl gives it |
| `function` | `str` | the symbol of the function holding the instruction it is about |
| `at` | `opt[Spot]` | where the source holds that instruction, none where mirl states no location |
| `against` | `opt[Spot]` | where the source holds the instruction against a missing fact or the one a shape is refused for, none where there is none or mirl states no location |
| `parameter` | `str` | the name of the function's parameter a promise of which gives the missing fact, or that holds the value it is about, nil where none does |

### Unplaced

```mach
pub rec Unplaced {
    fail:  mach.base.fail.Fail;
    at:    opt[Spot];
    also:  std.collections.vector.Vector[Spot];
    whole: opt[Function];
}
```

a failure of the compile before `placed` puts it in the build's sources

| Field | Type | |
| :--- | :--- | :--- |
| `fail` | `mach.base.fail.Fail` | the failure |
| `at` | `opt[Spot]` | where mirl's debug table states it, none where it states no location |
| `also` | `std.collections.vector.Vector[Spot]` | the places of the failures it names besides itself, each owned through the allocator the compile was given |
| `whole` | `opt[Function]` | the function of the module it is about as a whole, whose definition is its place, none for any other |

### Spot

```mach
pub rec Spot {
    path: str;
    line: usize;
    col:  usize;
}
```

a source position as mirl's debug table states it

| Field | Type | |
| :--- | :--- | :--- |
| `path` | `str` | the path of its file |
| `line` | `usize` | its line, counted from 1 |
| `col` | `usize` | its column, counted from 1 |

### Codegen

```mach
pub rec Codegen {
    optimise: Optimise;
    checked:  bool;
    checks:   bool;
    relax:    bool;
    unwind:   bool;
    floats:   mirl.ir.relaxation.Relaxations;
    require:  bool;
    report:   bool;
    debug:    bool;
    closed:   bool;
}
```

how mirl compiles a module, the same for every unit of a build

| Field | Type | |
| :--- | :--- | :--- |
| `optimise` | `Optimise` | the optimisation setting |
| `checked` | `bool` | the schedule's own checks run |
| `checks` | `bool` | the run-time checks of what the source promises are emitted, as the profile's `checks` says |
| `relax` | `bool` | the linker may relax the code |
| `unwind` | `bool` | the objects state their frames for unwind tables |
| `floats` | `mirl.ir.relaxation.Relaxations` | the float relaxations permitted |
| `require` | `bool` | a vector operation mirl takes lane by lane is refused, as the profile's `simd = "require"` asks, and otherwise is a warning |
| `report` | `bool` | mirl writes its report of the optimisation passes that changed each function to stdout, each line whole, and gives its remarks |
| `debug` | `bool` | the objects state debug information, whatever locations their modules carry |
| `closed` | `bool` | nothing outside the object refers into it, as the one object of a finished module nothing else links against, so mirl leaves out what no root of its own reaches |

## Functions

### compile

```mach
pub fun compile(b: *Back, a: *std.allocator.Allocator, m: *Module, c: *Codegen, streams: mach.compile.view.Streams, stats: opt[*mirl.base.stats.Stats], name: str, owner: str) res[Compiled, Unplaced]
```

compile the mirl module `m` to mink's object

the module is the schedule's to rewrite, so it is spent here

| Parameter | |
| :--- | :--- |
| `b` | the back end, open for the build's target |
| `a` | owns the object, the warnings, the remarks and a refusal |
| `m` | the module, spent whether it compiles or not |
| `c` | how mirl compiles it |
| `streams` | the writers the module's text after the pass schedule and masc's listing of the object are written to, where it names any |
| `stats` | what the stages are timed and counted into, none for an untimed compile |
| `name` | the object's name, no other object's in a link |
| `owner` | the dependency whose code the module is, which a refusal names, nil for the project being built |
| **returns** | the object with its warnings and remarks, or the refusal. a failure or warning carries the location mirl names, unplaced |

### warnings_dnit

```mach
pub fun warnings_dnit(a: *std.allocator.Allocator, c: *Compiled)
```

give back the warnings and remarks of what `compile` made, which own their text and places through `a`, the
allocator it was given

### remark_dnit

```mach
pub fun remark_dnit(a: *std.allocator.Allocator, r: *Remark)
```

give back what a remark owns through `a`

### unplaced_dnit

```mach
pub fun unplaced_dnit(a: *std.allocator.Allocator, u: *Unplaced)
```

give back a failure of the compile, placed or not: its text and places, and the paths of the
spots it still holds, all owned through `a`, the allocator the compile was given

### placed

```mach
pub fun placed(a: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, u: *Unplaced, defined: *mach.lower.context.Unit) mach.base.fail.Fail
```

the failure `u` placed in the build's sources

one about a function as a whole stands at the function's definition, and any other at the byte of its spot, with
the bytes of the spots it names besides as its related places, as `located` finds them

| Parameter | |
| :--- | :--- |
| `a` | the allocator the compile was given, which the spots are given back through |
| `sources` | the build's sources |
| `u` | the failure, which holds the placed one and no spot from then on |
| `defined` | the facts the module's lowering kept, which state each definition, nil where it kept none, and its failures stand at their spots |
| **returns** | the placed failure |

### remark_placed

```mach
pub fun remark_placed(a: *std.allocator.Allocator, sources: *mach.base.source.SourceMap, r: *Remark) mach.compile.remark.Remark
```

the remark `r` placed in the build's sources

| Parameter | |
| :--- | :--- |
| `a` | the allocator the compile was given, which the spots are given back through |
| `sources` | the build's sources |
| `r` | the remark, whose text the placed one takes over |
| **returns** | the remark with its load and store at the bytes of their spots, an invalid location for one the sources do not hold |

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, c: *Compiled)
```

give back what `compile` made: its object, its warnings and its remarks

### unverified

```mach
pub fun unverified(a: *std.allocator.Allocator, m: *Module, name: str, e: mirl.verify.failure.Error) Unplaced
```

mirl's verifier's refusal `e` of the lowered module `name`, a defect of the lowering, in mirl's words and at the
source location mirl states for the instruction it names

### bare

```mach
pub fun bare(f: mach.base.fail.Fail) Unplaced
```

the failure `f` with no spot

