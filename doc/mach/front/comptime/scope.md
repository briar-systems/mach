[mach](../../README.md) / [front](../README.md) / [comptime](README.md) / **scope**

# mach.front.comptime.scope

the scope a comptime evaluation runs in: the description of the build, the stages'
bindings over a module, its frames and the gates it decided

Source: [`src/front/comptime/scope.mach`](../../../../src/front/comptime/scope.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.comptime.capability`](capability.md), [`mach.front.comptime.failure`](failure.md), [`mach.front.comptime.value`](value.md), [`mach.target.facts`](../../target/facts.md), [`mach.type.query.extent`](../../type/query/extent.md), [`mach.type.remap`](../../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`GateState`](#gatestate) | `def` | what a scope knows of a `$if` condition |
| [`NamedConst`](#namedconst) | `rec` | one comptime value a stage binds |
| [`FrameMark`](#framemark) | `rec` | where a frame of a scope's own bindings began, which frame_end rolls back to |
| [`ComptimeEnv`](#comptimeenv) | `rec` | laying: what the build lays its types out by, borrowed from its back end, nil where it         opened no target |
| [`BuildFacts`](#buildfacts) | `rec` | the build a program is compiled by and for: its mode, its simd lever, the compiler, the project, the names its target entry gives the os, isa, abi and platform, and the binary: its name and its kind as the manifest spells it |
| [`EmbedPathKind`](#embedpathkind) | `def` | what the load made of an `embed` argument |
| [`EmbedPath`](#embedpath) | `rec` | artifact: the artifact whose output a resolved template names, nil when it names none align:    the alignment the file's bytes need, the named output's format word, 1 otherwise |
| [`Bindings`](#bindings) | `rec` | what one stage binds over one module, which that stage alone writes and every later stage reads |
| [`ComptimeCtx`](#comptimectx) | `rec` | the scope one stage evaluates a module in: the shared description of the build and the module, the bindings of the stages before it, which it only reads, and its own, which it alone writes |

| Functions | |
| :--- | :--- |
| [`build_facts`](#build_facts) | the build facts of a build that names no project, artifact or target entry |
| [`bindings_init`](#bindings_init) | empty bindings that grow from `alloc` |
| [`bindings_dnit`](#bindings_dnit) | release a binding list |
| [`bindings_remap`](#bindings_remap) | the ids `b` holds rewritten to where a merge put them |
| [`bindings_copy`](#bindings_copy) | an owned copy of `b` from `alloc`, which reads as `b` does |
| [`lowering_over`](#lowering_over) | a lowering scope over the description `env` that reads the bindings the load, resolve and sema made, and binds its own from `alloc` |
| [`environment`](#environment) | the description of the build and the module the scope evaluates in |
| [`init`](#init) | a load scope over the target and build `target` and `build` describe, with no module yet |
| [`stage_init`](#stage_init) | the scope `stage` evaluates a module in, over the load's scope of the module: the load's description and bindings, with every stage between them left for `layer_set` |
| [`lowering_prepare`](#lowering_prepare) | make or bring up to date the scope lowering binds a module's constants in, over what the module's load scope `load`, its resolution and its typing bound, nil where there is none |
| [`layer_set`](#layer_set) | read the bindings `b` an earlier stage made, beneath the scope's own |
| [`layer_at`](#layer_at) | the bindings of the earlier stage `stage` the scope reads, nil where it reads none |
| [`reader_init`](#reader_init) | a scope that reads everything `c` reads and binds, with nothing of its own, for evaluating in another stage's or another module's scope without writing to it, so threads may each read one scope through their own |
| [`note_bin_read`](#note_bin_read) | note that the scope's evaluation read the `$bin` fact `which`, a BIN_READ_ value |
| [`bin_reads`](#bin_reads) | the `$bin` facts the module's evaluation read in the scope's own stage and every stage below it |
| [`publish`](#publish) | hand the bindings the scope's stage made to its product |
| [`set_source_context`](#set_source_context) | the module a context compiles, what `$mach.source.*` and `$mach.project.*` read |
| [`dnit`](#dnit) | release the scope's own bindings |
| [`prepare_gates`](#prepare_gates) | size the scope's own gate decisions for a module tree of `expr_count` expressions |
| [`gate_state`](#gate_state) | the decision on a gate: the scope's own, else the latest stage's below it that made one |
| [`set_gate_state`](#set_gate_state) | record the scope's own decision on a gate |
| [`defer_float_format`](#defer_float_format) | record in the scope's own bindings that `name`'s float format is read only by type checking |
| [`float_format_deferred`](#float_format_deferred) | whether the scope or a stage below it deferred the float format of `name` |
| [`bind`](#bind) | bind the constant `name` to `value` innermost in the scope's own bindings, shadowing any binding of the name |
| [`bind_local`](#bind_local) | bind the comptime parameter or `$each` loop variable `name` in the open frame |
| [`frame_begin`](#frame_begin) | open a frame of the scope's own bindings, inside the frame open now |
| [`frame_end`](#frame_end) | close the innermost frame, dropping the bindings and deferred names made since it opened |
| [`binding_count`](#binding_count) | how many bindings of its own the scope holds, which lift_bindings goes back to |
| [`lift_bindings`](#lift_bindings) | take the bindings made after `count` out of the scope, so what is read next reads the scope as it stood then |
| [`return_bindings`](#return_bindings) | put back what lift_bindings took out |
| [`lookup`](#lookup) | whatever `name` is bound to: the scope's own latest binding, else the latest stage's below it |
| [`lookup_constant`](#lookup_constant) | the constant `name` is bound to, past any local of the same spelling |
| [`lookup_local`](#lookup_local) | the value an open frame binds the comptime parameter or `$each` loop variable `name` to, past any constant of the same spelling |
| [`attribute_string_set`](#attribute_string_set) | record the string the attribute argument `arg` evaluates to |
| [`attribute_string_at`](#attribute_string_at) | the string the attribute argument `arg` evaluates to, as the scope or the latest stage below it recorded it: the load records each it can evaluate, and type checking each other only it can |
| [`attribute_embed_set`](#attribute_embed_set) | record what the `embed` argument `arg` names |
| [`attribute_embed_at`](#attribute_embed_at) | what the `embed` argument `arg` names, as the load recorded it |
| [`attribute_embed_file`](#attribute_embed_file) | the file the `embed` argument `arg` names, as the load resolved it |
| [`attributes_clear`](#attributes_clear) | drop every attribute record of the scope's own, before they are recorded again |
| [`field_type_of_binding`](#field_type_of_binding) | the type of the field a bound field descriptor names |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `GATE_STATE_UNKNOWN` | `GateState` | `0` |  |
| `GATE_STATE_TRUE` | `GateState` | `1` |  |
| `GATE_STATE_FALSE` | `GateState` | `2` |  |
| `GATE_STATE_REJECTED` | `GateState` | `3` |  |
| `STAGE_LOAD` | `Stage` | `0` |  |
| `STAGE_RESOLVE` | `Stage` | `1` |  |
| `STAGE_SEMA` | `Stage` | `2` |  |
| `STAGE_LOWER` | `Stage` | `3` |  |
| `EMBED_PATH_RESOLVED` | `EmbedPathKind` | `0` |  |
| `EMBED_PATH_NO_LOCATION` | `EmbedPathKind` | `1` |  |
| `EMBED_PATH_REFUSED` | `EmbedPathKind` | `2` |  |
| `EMBED_PATH_ESCAPED` | `EmbedPathKind` | `3` |  |
| `BIN_READ_NAME` | `u8` | `1` | what `Bindings.bin_reads` records: `$bin.name` and `$bin.kind` were read |
| `BIN_READ_KIND` | `u8` | `2` |  |

## Types

### GateState

```mach
pub def GateState: u8
```

what a scope knows of a `$if` condition

| Field | Type | |
| :--- | :--- | :--- |
| `GATE_STATE_UNKNOWN` |  | not decided yet |
| `GATE_STATE_TRUE` |  | it holds |
| `GATE_STATE_FALSE` |  | it does not hold |
| `GATE_STATE_REJECTED` |  | it was refused and reported |

### NamedConst

```mach
pub rec NamedConst {
    name:  mach.base.intern.StrId;
    value: mach.front.comptime.value.CTValue;
    local: bool;
}
```

one comptime value a stage binds

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the bound name |
| `value` | `mach.front.comptime.value.CTValue` | its value |
| `local` | `bool` | bound by a body's frame, a comptime parameter or an `$each` loop variable, rather than a constant |

### FrameMark

```mach
pub rec FrameMark {
    owner:        ptr;
    entries_len:  u32;
    deferred_len: u32;
    generation:   u64;
    parent:       u64;
}
```

where a frame of a scope's own bindings began, which frame_end rolls back to

| Field | Type | |
| :--- | :--- | :--- |
| `owner` | `ptr` | the scope the frame was opened in |
| `entries_len` | `u32` | the scope's own entry count when the frame began |
| `deferred_len` | `u32` | the scope's own deferred name count when the frame began |
| `generation` | `u64` | the frame's number, unique within the scope |
| `parent` | `u64` | the generation of the frame it was opened inside, 0 at the top |

### ComptimeEnv

```mach
pub rec ComptimeEnv {
    alloc:  *std.allocator.Allocator;
    target: mach.target.facts.Facts;
    laying: *mach.type.query.extent.Laying;
    build:  BuildFacts;
    source: SourceFacts;
}
```

laying: what the build lays its types out by, borrowed from its back end, nil where it
        opened no target

### BuildFacts

```mach
pub rec BuildFacts {
    mode_id:       u32;
    simd_id:       u32;
    pie:           u32;
    compiler_name: mach.base.intern.StrId;
    compiler_ver:  mach.base.intern.StrId;
    project_id:    mach.base.intern.StrId;
    project_ver:   mach.base.intern.StrId;
    os_name:       mach.base.intern.StrId;
    isa_name:      mach.base.intern.StrId;
    abi_name:      mach.base.intern.StrId;
    platform_name: mach.base.intern.StrId;
    bin_name:      mach.base.intern.StrId;
    bin_kind:      mach.base.intern.StrId;
}
```

the build a program is compiled by and for: its mode, its simd lever, the compiler, the project, the
names its target entry gives the os, isa, abi and platform, and the binary: its name and its
kind as the manifest spells it

### EmbedPathKind

```mach
pub def EmbedPathKind: u8
```

what the load made of an `embed` argument

| Field | Type | |
| :--- | :--- | :--- |
| `EMBED_PATH_RESOLVED` |  | it names the file at `text` |
| `EMBED_PATH_NO_LOCATION` |  | the declaring file has no path on disk to resolve it against |
| `EMBED_PATH_REFUSED` |  | its path template is refused, for the reason `text` |
| `EMBED_PATH_ESCAPED` |  | it names a file outside the project root or through a linked directory, which is never read |

### EmbedPath

```mach
pub rec EmbedPath {
    kind:     EmbedPathKind;
    text:     mach.base.intern.StrId;
    artifact: mach.base.intern.StrId;
    align:    u32;
}
```

artifact: the artifact whose output a resolved template names, nil when it names none
align:    the alignment the file's bytes need, the named output's format word, 1 otherwise

### Bindings

```mach
pub rec Bindings {
    alloc:        *std.allocator.Allocator;
    entries:      *NamedConst;
    entries_len:  u32;
    entries_cap:  u32;
    shadows:      *u32;
    shadows_cap:  u32;
    latest:       std.collections.map.Map[mach.base.intern.StrId, u32];
    deferred:     *mach.base.intern.StrId;
    deferred_len: u32;
    deferred_cap: u32;
    gate_states:  *GateState;
    gate_count:   u32;
    strings:      std.collections.map.Map[u32, mach.base.intern.StrId];
    embeds:       std.collections.map.Map[u32, EmbedPath];
    bin_reads:    u8;
}
```

what one stage binds over one module, which that stage alone writes and every later stage reads

| Field | Type | |
| :--- | :--- | :--- |
| `entries` | `*NamedConst` | its constants, innermost last |
| `shadows` | `*u32` | per entry, one past the index of the entry of its name it shadows, 0 where none |
| `latest` | `std.collections.map.Map[mach.base.intern.StrId, u32]` | by name, one past the index of its innermost entry |
| `deferred` | `*mach.base.intern.StrId` | the names whose float format only type checking can read |
| `gate_states` | `*GateState` | the gates it decided, by condition |
| `strings` | `std.collections.map.Map[u32, mach.base.intern.StrId]` | the string each attribute argument evaluates to, by argument. the load records each it can evaluate, and type checking each other one |
| `embeds` | `std.collections.map.Map[u32, EmbedPath]` | what each `embed` argument names, by argument. only the load records them |
| `bin_reads` | `u8` | the `$bin` facts the stage's evaluation read, BIN_READ_NAME and BIN_READ_KIND or'd |

### ComptimeCtx

```mach
pub rec ComptimeCtx {
    env:              ComptimeEnv;
    stage:            Stage;
    own:              Bindings;
    below:            [STAGE_COUNT]*Bindings;
    frame_generation: u64;
    frame_top:        u64;
}
```

the scope one stage evaluates a module in: the shared description of the build and the module,
the bindings of the stages before it, which it only reads, and its own, which it alone writes

| Field | Type | |
| :--- | :--- | :--- |
| `stage` | `Stage` | the stage whose bindings `own` holds |
| `below` | `[STAGE_COUNT]*Bindings` | each earlier stage's bindings by stage, nil where the scope reads none |

## Functions

### build_facts

```mach
pub fun build_facts(mode_id: u32, simd_id: u32, pie: u32, compiler_name: mach.base.intern.StrId, compiler_ver: mach.base.intern.StrId) BuildFacts
```

the build facts of a build that names no project, artifact or target entry

### bindings_init

```mach
pub fun bindings_init(alloc: *std.allocator.Allocator) Bindings
```

empty bindings that grow from `alloc`

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator every table of the bindings grows from until bindings_dnit |
| **returns** | the bindings |

### bindings_dnit

```mach
pub fun bindings_dnit(b: *Bindings)
```

release a binding list. a nil list, or one never made, holds nothing

### bindings_remap

```mach
pub fun bindings_remap(b: *Bindings, r: *mach.type.remap.Remap) err[mach.base.fail.Fail]
```

the ids `b` holds rewritten to where a merge put them

| Parameter | |
| :--- | :--- |
| `b` | the bindings |
| `r` | where the merged layer's ids landed |
| **returns** | ok, or the refused allocation, after which the bindings are only released |

### bindings_copy

```mach
pub fun bindings_copy(b: *Bindings, alloc: *std.allocator.Allocator) res[Bindings, mach.base.fail.Fail]
```

an owned copy of `b` from `alloc`, which reads as `b` does

### lowering_over

```mach
pub fun lowering_over(env: ComptimeEnv, load: *Bindings, resolved: *Bindings, typed: *Bindings, alloc: *std.allocator.Allocator) ComptimeCtx
```

a lowering scope over the description `env` that reads the bindings the load, resolve and sema
made, and binds its own from `alloc`. nothing it binds reaches the bindings it reads

### environment

```mach
pub fun environment(c: *ComptimeCtx) ComptimeEnv
```

the description of the build and the module the scope evaluates in

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| **returns** | a copy of its description |

### init

```mach
pub fun init(alloc: *std.allocator.Allocator, target: mach.target.facts.Facts, build: BuildFacts) ComptimeCtx
```

a load scope over the target and build `target` and `build` describe, with no module yet

### stage_init

```mach
pub fun stage_init(load: *ComptimeCtx, stage: Stage, alloc: *std.allocator.Allocator) ComptimeCtx
```

the scope `stage` evaluates a module in, over the load's scope of the module: the load's
description and bindings, with every stage between them left for `layer_set`. what the stage
binds is allocated from `alloc`, which outlives the product the bindings are published to

### lowering_prepare

```mach
pub fun lowering_prepare(scope: *ComptimeCtx, made: *bool, load: *ComptimeCtx, expr_count: u32,
    resolved: *Bindings, typed: *Bindings) err[mach.base.fail.Fail]
```

make or bring up to date the scope lowering binds a module's constants in, over what the
module's load scope `load`, its resolution and its typing bound, nil where there is none.
`made` says the scope exists. it is made on the first call with room for the gate decisions
of a tree of `expr_count` expressions, and each call points its layers at the products given

### layer_set

```mach
pub fun layer_set(c: *ComptimeCtx, stage: Stage, b: *Bindings)
```

read the bindings `b` an earlier stage made, beneath the scope's own

### layer_at

```mach
pub fun layer_at(c: *ComptimeCtx, stage: Stage) *Bindings
```

the bindings of the earlier stage `stage` the scope reads, nil where it reads none

### reader_init

```mach
pub fun reader_init(c: *ComptimeCtx, alloc: *std.allocator.Allocator, laying: *mach.type.query.extent.Laying) ComptimeCtx
```

a scope that reads everything `c` reads and binds, with nothing of its own, for evaluating in
another stage's or another module's scope without writing to it, so threads may each read one scope
through their own

| Parameter | |
| :--- | :--- |
| `c` | the scope to read |
| `alloc` | what the reader binds and evaluates with |
| `laying` | how it lays types out, nil where the build opened no target |
| **returns** | the reader, released with `dnit` |

### note_bin_read

```mach
pub fun note_bin_read(c: *ComptimeCtx, which: u8)
```

note that the scope's evaluation read the `$bin` fact `which`, a BIN_READ_ value

### bin_reads

```mach
pub fun bin_reads(c: *ComptimeCtx) u8
```

the `$bin` facts the module's evaluation read in the scope's own stage and every stage below it

### publish

```mach
pub fun publish(c: *ComptimeCtx) Bindings
```

hand the bindings the scope's stage made to its product. the scope keeps none

### set_source_context

```mach
pub fun set_source_context(c: *ComptimeCtx, sources: *mach.base.source.SourceMap, module: mach.base.intern.StrId, file: mach.base.intern.StrId,
    owner_id: mach.base.intern.StrId, owner_ver: mach.base.intern.StrId)
```

the module a context compiles, what `$mach.source.*` and `$mach.project.*` read

| Parameter | |
| :--- | :--- |
| `module` | the module's fully qualified name |
| `file` | its file, relative to the root of the project that owns it |
| `owner_id` | the owning project's `[project].id` |
| `owner_ver` | the owning project's `[project].version` |

### dnit

```mach
pub fun dnit(c: *ComptimeCtx)
```

release the scope's own bindings. what it reads below belongs to the stages that made it.
a nil scope holds nothing

### prepare_gates

```mach
pub fun prepare_gates(c: *ComptimeCtx, expr_count: u32) err[mach.base.fail.Fail]
```

size the scope's own gate decisions for a module tree of `expr_count` expressions

### gate_state

```mach
pub fun gate_state(c: *ComptimeCtx, eid: mach.front.ast.id.ExprId) GateState
```

the decision on a gate: the scope's own, else the latest stage's below it that made one

### set_gate_state

```mach
pub fun set_gate_state(c: *ComptimeCtx, eid: mach.front.ast.id.ExprId, state: GateState)
```

record the scope's own decision on a gate. a gate past the room prepare_gates made, or a
scope with none, records nothing

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| `eid` | the gate's condition |
| `state` | the decision |

### defer_float_format

```mach
pub fun defer_float_format(c: *ComptimeCtx, name: mach.base.intern.StrId) err[mach.base.fail.Fail]
```

record in the scope's own bindings that `name`'s float format is read only by type checking

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| `name` | the deferred name |
| **returns** | ok, or the failure when the list cannot grow |

### float_format_deferred

```mach
pub fun float_format_deferred(c: *ComptimeCtx, name: mach.base.intern.StrId) bool
```

whether the scope or a stage below it deferred the float format of `name`

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| `name` | the name |
| **returns** | true when some bindings it reads list the name |

### bind

```mach
pub fun bind(c: *ComptimeCtx, name: mach.base.intern.StrId, value: mach.front.comptime.value.CTValue) err[mach.base.fail.Fail]
```

bind the constant `name` to `value` innermost in the scope's own bindings, shadowing any
binding of the name

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| `name` | the name |
| `value` | its value |
| **returns** | ok, or the failure when the bindings cannot grow |

### bind_local

```mach
pub fun bind_local(c: *ComptimeCtx, name: mach.base.intern.StrId, value: mach.front.comptime.value.CTValue) err[mach.base.fail.Fail]
```

bind the comptime parameter or `$each` loop variable `name` in the open frame

### frame_begin

```mach
pub fun frame_begin(c: *ComptimeCtx) res[FrameMark, mach.base.fail.Fail]
```

open a frame of the scope's own bindings, inside the frame open now

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| **returns** | the frame's mark for frame_end, or a failure for a nil scope or exhausted frame numbers |

### frame_end

```mach
pub fun frame_end(c: *ComptimeCtx, mark: FrameMark) err[mach.base.fail.Fail]
```

close the innermost frame, dropping the bindings and deferred names made since it opened

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| `mark` | the mark frame_begin gave for the innermost frame |
| **returns** | ok, or a failure when the mark belongs to another scope, is not the innermost frame's or is ahead of the scope's bindings |

### binding_count

```mach
pub fun binding_count(c: *ComptimeCtx) u32
```

how many bindings of its own the scope holds, which lift_bindings goes back to

### lift_bindings

```mach
pub fun lift_bindings(c: *ComptimeCtx, count: u32, lifted: *std.collections.vector.Vector[NamedConst]) err[mach.base.fail.Fail]
```

take the bindings made after `count` out of the scope, so what is read next reads the scope as it stood then. what it
binds in the meantime it drops again before return_bindings puts them back

| Parameter | |
| :--- | :--- |
| `c` | the scope |
| `count` | what binding_count gave |
| `lifted` | an empty list, which takes the bindings outermost first |
| **returns** | ok, or the allocator's refusal, which leaves the scope as it was |

### return_bindings

```mach
pub fun return_bindings(c: *ComptimeCtx, lifted: *std.collections.vector.Vector[NamedConst]) err[mach.base.fail.Fail]
```

put back what lift_bindings took out

### lookup

```mach
pub fun lookup(c: *ComptimeCtx, name: mach.base.intern.StrId) opt[NamedConst]
```

whatever `name` is bound to: the scope's own latest binding, else the latest stage's below it

### lookup_constant

```mach
pub fun lookup_constant(c: *ComptimeCtx, name: mach.base.intern.StrId) opt[NamedConst]
```

the constant `name` is bound to, past any local of the same spelling

### lookup_local

```mach
pub fun lookup_local(c: *ComptimeCtx, name: mach.base.intern.StrId) opt[NamedConst]
```

the value an open frame binds the comptime parameter or `$each` loop variable `name` to, past
any constant of the same spelling

### attribute_string_set

```mach
pub fun attribute_string_set(c: *ComptimeCtx, arg: mach.front.ast.id.ExprId, value: mach.base.intern.StrId) err[mach.base.fail.Fail]
```

record the string the attribute argument `arg` evaluates to

### attribute_string_at

```mach
pub fun attribute_string_at(c: *ComptimeCtx, arg: mach.front.ast.id.ExprId) mach.base.intern.StrId
```

the string the attribute argument `arg` evaluates to, as the scope or the latest stage below it
recorded it: the load records each it can evaluate, and type checking each other only it can.
STR_NIL when it is not a constant string

### attribute_embed_set

```mach
pub fun attribute_embed_set(c: *ComptimeCtx, arg: mach.front.ast.id.ExprId, path: EmbedPath) err[mach.base.fail.Fail]
```

record what the `embed` argument `arg` names

### attribute_embed_at

```mach
pub fun attribute_embed_at(c: *ComptimeCtx, arg: mach.front.ast.id.ExprId) opt[EmbedPath]
```

what the `embed` argument `arg` names, as the load recorded it. none when it recorded nothing

### attribute_embed_file

```mach
pub fun attribute_embed_file(c: *ComptimeCtx, arg: mach.front.ast.id.ExprId) mach.base.intern.StrId
```

the file the `embed` argument `arg` names, as the load resolved it. STR_NIL when it names none
the build reads

### attributes_clear

```mach
pub fun attributes_clear(c: *ComptimeCtx)
```

drop every attribute record of the scope's own, before they are recorded again

### field_type_of_binding

```mach
pub fun field_type_of_binding[T](c: *ComptimeCtx, cap_ctx: *T, caps: mach.front.comptime.capability.PhaseCapabilities[T], name: mach.base.intern.StrId) res[opt[u32], mach.front.comptime.failure.EvalFail]
```

the type of the field a bound field descriptor names

| Parameter | |
| :--- | :--- |
| `c` | the scope the name is looked up in |
| `cap_ctx` | the phase context |
| `caps` | the phase's capabilities |
| `name` | the bound name |
| **returns** | the field's type id, none when the name binds no descriptor, the phase knows no types or the descriptor names no field, or the failure of reading the field, a payloadless case's refusal included |

