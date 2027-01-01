[mach](../README.md) / [compile](README.md) / **passes**

# mach.compile.passes

the back half's query kinds, and the passes that drive a project's modules through the build

lowering, codegen, instance typing, each module's instances and the link are each a kind
declared here beside its computation. the resolve pass folds a rejected module and carries on
over the rest, and an internal failure ends a pass. compile/typing drives the typing.

Source: [`src/compile/passes.mach`](../../../src/compile/passes.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.compile.demand`](demand.md), [`mach.compile.project`](project.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.session.module`](../session/module.md), [`mach.session.query`](../session/query.md), [`mach.type`](../type.md), [`mach.type.query`](../type/query.md), [`mach.type.query.extent`](../type/query/extent.md).

| Type | | |
| :--- | :--- | :--- |
| [`Lent`](#lent) | `rec` | the stores a thread lends every lowering it runs, each keeping only what is derived from the frozen table's types, which every unit's layer names alike (type.memo_keyed), so one serves each unit the thread lowers |
| [`Lending`](#lending) | `rec` | the stores a crew's threads lend the lowerings they run, one set per thread, each drawn from the backing allocator and dropped when the pass ends |

| Functions | |
| :--- | :--- |
| [`run_resolve_pass`](#run_resolve_pass) | a rejected module is one module's answer, so the pass folds it and carries on over the rest |
| [`retain_modules`](#retain_modules) | every module the load reached, gated out or not, is held under the session's active retainer: the project borrows each one's parse |
| [`back_half_key`](#back_half_key) | the key of a module's own lowering and codegen products, its stable id |
| [`back_half_key_is_test`](#back_half_key_is_test) | whether a back-half key names a module's test object |
| [`unit_key`](#unit_key) | the key of unit `u`'s lowering and codegen: its module's normal key, or for an artifact taken whole that module's key with the whole bit |
| [`back_half_key_for`](#back_half_key_for) | the normal object's key, the same in every build that compiles the module |
| [`test_key_for`](#test_key_for) | the back-half key of a module's test object: its stable id with the test bit |
| [`has_test_object`](#has_test_object) | the module gets a test object in this build: a test build, and a module whose source declares a test or a `#[testing]` declaration |
| [`test_build`](#test_build) | whether this build's goal builds tests |
| [`prepare_codegen_pass`](#prepare_codegen_pass) | what every unit reads of the build as a whole, made once every module is typed and before any unit runs: the imports its claims are stated from, which the object cache pinned already where the build keeps one, and the owners of the instances the modules share, to which the restored objects are then held |
| [`owner_lent`](#owner_lent) | the stores the owner lends a lowering it runs: the session's |
| [`lending_init`](#lending_init) | `into` filled with `count` sets of lent stores, one per crew thread, drawn from the backing allocator |
| [`lending_dnit`](#lending_dnit) | release every set of lent stores `l` holds |
| [`lending_take`](#lending_take) | a free set of `l`, taken for the calling run's span |
| [`lending_give`](#lending_give) | the set `lent` of `l` given back |
| [`instance_typed`](#instance_typed) | the typing of the instance named `name`, which the registry describes |
| [`module_bin_reads`](#module_bin_reads) | the `$bin` facts the module `mid` read: in its load, resolution and typing, and in the body of every instance of its templates the last operation typed |
| [`growth_watch`](#growth_watch) | the growing cycles of the project's modules, and their expansion shown under the phase readout as it runs |
| [`instance_fill`](#instance_fill) | the typing of a prepared INSTANCE_SEMA put in it, which owns it from then on |
| [`run_test_pass`](#run_test_pass) | the test stage's computation: each test object's typed inputs, then each test object |
| [`run_codegen_pass`](#run_codegen_pass) | each module in topological order, its front-end products given back once its own unit is done |
| [`codegen_modules_reached`](#codegen_modules_reached) | how many modules, in topological order, the codegen pass lowered or would have: every one for an artifact taken whole, whose one unit lowers them all, else those up to the unit it reached |
| [`compile_module`](#compile_module) | compile a mirl module of the project's own into an object |
| [`run_link_pass`](#run_link_pass) | the link stage's computation: the current objects, then the link the build's job names, which runs only when one of its inputs moved |
| [`prepare_link`](#prepare_link) | before the link stage's operation: when the artifact on disk is not what the link last wrote to `artifact`, or nothing was linked yet, LINK_ARTIFACT moves to a value it never held, the database's next revision, so the link runs again |
| [`prepare_object_cache`](#prepare_object_cache) | key the loaded modules and read `obj/` under their keys (compile/cache), reported as the cache phase carved out of resolve, which it precedes |
| [`module_in_current_project`](#module_in_current_project) | whether a module's path starts with the configured project's id |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LOWER` | `mach.session.query.Kind` | `query.Kind{...}` | a module's code lowered into a mirl module on a heap of its own, with the facts its lowering kept, keyed by its back-half key |
| `DEFINED` | `mach.session.query.Kind` | `query.Kind{...}` | the symbols a module's lowered code defines under a binding other objects see, keyed by its back-half key: each one's session id, a little-endian u32, and none for a module that declares no tests |
| `CODEGEN` | `mach.session.query.Kind` | `query.Kind{...}` | a module's object, mink's, and the facts its lowering kept, keyed by its back-half key: its lowered module compiled, prepared and completed by the pass (run_units), or the object the object cache staged |
| `INSTANCE_SEMA` | `mach.session.query.Kind` | `query.Kind{...}` | one instance typed on its own (sema_product.InstanceResult), keyed by the session's id of its symbol, which is its identity: it reads its declaring module's typed definition and the typed surfaces instance_deps acquires, never a module that asks for it, so it is typed once per build however many modules reach it |
| `INSTANCES` | `mach.session.query.Kind` | `query.Kind{...}` | every instance a module's code asks for, closed through what each instance's body asks for (compile/demand), each typed, keyed by the module's stable id |
| `LINK` | `mach.session.query.Kind` | `query.Kind{...}` | the build's artifact, written by the link job from the current objects |
| `LINK_CONFIG` | `mach.session.query.Kind` | `query.Kind{...}` | what the link is configured with beyond the build context, set by the build |
| `LINK_ARTIFACT` | `mach.session.query.Kind` | `query.Kind{...}` | moves whenever the artifact on disk is not the one the link last wrote, so a missing or overwritten artifact is linked again |

## Types

### Lent

```mach
pub rec Lent {
    facts:  *mach.type.query.Facts;
    laying: *mach.type.query.extent.Laying;
    side:   *mach.type.Side;
    spans:  *std.allocator.heap.Pool;
    summed: bool;
}
```

the stores a thread lends every lowering it runs, each keeping only what is derived from the frozen table's
types, which every unit's layer names alike (type.memo_keyed), so one serves each unit the thread lowers. the
owner lends the session's own

| Field | Type | |
| :--- | :--- | :--- |
| `facts` | `*mach.type.query.Facts` | the type facts |
| `laying` | `*mach.type.query.extent.Laying` | how types are laid out over the build's target |
| `side` | `*mach.type.Side` | the memos and scan sets a unit's layer is handed for its run (type.side_lend) |
| `spans` | `*std.allocator.heap.Pool` | the pool the unit's heap draws its spans from and gives them back to |
| `summed` | `bool` | the run is one of a crew's, whose lowering row sums its threads |

### Lending

```mach
pub rec Lending {
    lents:   *Lent;
    facts:   *mach.type.query.Facts;
    sides:   *mach.type.Side;
    pools:   *std.allocator.heap.Pool;
    busy:    *i64;
    count:   usize;
    backing: *std.allocator.Allocator;
}
```

the stores a crew's threads lend the lowerings they run, one set per thread, each drawn from the backing
allocator and dropped when the pass ends. a run takes a free set for its span and gives it back, and at most
one run per thread is under way, so a set is always free. each set holds a pool of spans over the session's:
a thread's units run one after another, each heap torn down whole before the next is made, which is the
pattern a pool serves, so a unit takes the spans the thread's last unit gave back and the pass's threads do
not trade spans through one pool. the sets split the session pool's budget, so what a thread holds past its
share goes back to the session's pool, where any thread finds it, and the pass's pools together hold no more
than the session's would

| Field | Type | |
| :--- | :--- | :--- |
| `lents` | `*Lent` | each set, `count` of them |
| `pools` | `*std.allocator.heap.Pool` | each set's pool of spans |
| `busy` | `*i64` | whether each is taken |

## Functions

### run_resolve_pass

```mach
pub fun run_resolve_pass(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

a rejected module is one module's answer, so the pass folds it and carries
on over the rest. an internal failure ends the pass where it met it

### retain_modules

```mach
pub fun retain_modules(p: *mach.compile.project.Project, rejected: bool) err[mach.base.fail.Fail]
```

every module the load reached, gated out or not, is held under the session's active retainer: the
project borrows each one's parse. the load closes its retainer's round, and whatever no retainer
holds is retired

### back_half_key

```mach
pub fun back_half_key(stable: mach.session.module.StableModuleId) u64
```

the key of a module's own lowering and codegen products, its stable id. its test object's
adds cache.TEST_KEY_BIT

### back_half_key_is_test

```mach
pub fun back_half_key_is_test(key: u64) bool
```

whether a back-half key names a module's test object

| Parameter | |
| :--- | :--- |
| `key` | the key |
| **returns** | true when its test bit is set |

### unit_key

```mach
pub fun unit_key(p: *mach.compile.project.Project, u: u32) u64
```

the key of unit `u`'s lowering and codegen: its module's normal key, or for an artifact taken
whole that module's key with the whole bit

### back_half_key_for

```mach
pub fun back_half_key_for(m: *mach.compile.project.ModuleEntry) u64
```

the normal object's key, the same in every build that compiles the module

### test_key_for

```mach
pub fun test_key_for(m: *mach.compile.project.ModuleEntry) u64
```

the back-half key of a module's test object: its stable id with the test bit

| Parameter | |
| :--- | :--- |
| `m` | the module |
| **returns** | the key |

### has_test_object

```mach
pub fun has_test_object(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the module gets a test object in this build: a test build, and a module whose
source declares a test or a `#[testing]` declaration

### test_build

```mach
pub fun test_build(p: *mach.compile.project.Project) bool
```

whether this build's goal builds tests

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | true for a test build or a test listing |

### prepare_codegen_pass

```mach
pub fun prepare_codegen_pass(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

what every unit reads of the build as a whole, made once every module is typed and before any unit runs: the imports
its claims are stated from, which the object cache pinned already where the build keeps one, and the owners of the
instances the modules share, to which the restored objects are then held. a build that compiles nothing restored
objects that agree on their owners already, and types no module to settle them from

### owner_lent

```mach
pub fun owner_lent(p: *mach.compile.project.Project, summed: bool) Lent
```

the stores the owner lends a lowering it runs: the session's

### lending_init

```mach
pub fun lending_init(p: *mach.compile.project.Project, into: *Lending, count: usize) err[mach.base.fail.Fail]
```

`into` filled with `count` sets of lent stores, one per crew thread, drawn from the backing allocator

### lending_dnit

```mach
pub fun lending_dnit(l: *Lending)
```

release every set of lent stores `l` holds

### lending_take

```mach
pub fun lending_take(l: *Lending) *Lent
```

a free set of `l`, taken for the calling run's span

### lending_give

```mach
pub fun lending_give(l: *Lending, lent: *Lent)
```

the set `lent` of `l` given back

### instance_typed

```mach
pub fun instance_typed(p: *mach.compile.project.Project, name: mach.base.intern.StrId) res[*mach.front.sema.product.InstanceResult, mach.base.fail.Fail]
```

the typing of the instance named `name`, which the registry describes

### module_bin_reads

```mach
pub fun module_bin_reads(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId) res[u8, mach.base.fail.Fail]
```

the `$bin` facts the module `mid` read: in its load, resolution and typing, and in the body
of every instance of its templates the last operation typed. what was not typed adds nothing

### growth_watch

```mach
pub fun growth_watch(p: *mach.compile.project.Project) mach.compile.demand.GrowthWatch
```

the growing cycles of the project's modules, and their expansion shown under the phase readout
as it runs

### instance_fill

```mach
pub fun instance_fill(p: *mach.compile.project.Project, prepared: mach.session.query.PreparedQuery, result: *mach.front.sema.product.InstanceResult) err[mach.base.fail.Fail]
```

the typing of a prepared INSTANCE_SEMA put in it, which owns it from then on

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `prepared` | the product, prepared and not yet completed |
| `result` | the typed instance. moved out of on success alone |
| **returns** | ok, or the failure to hold it |

### run_test_pass

```mach
pub fun run_test_pass(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

the test stage's computation: each test object's typed inputs, then each test object

### run_codegen_pass

```mach
pub fun run_codegen_pass(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

each module in topological order, its front-end products given back once its own unit is done.
a unit's prepare reads the syntax, resolution, per-node typing and lowering scope of its own
modules alone: what it reads of another module is that module's interface (its declarations,
constants, template copy), the typed instances, the surfaces instance typing reads and the source
identities instances are bound by, each a product of its own that outlives the release. those
made from the released products are made before it: the instances once sema is done, and the
identities before the first unit (run_units). a read of a released product refuses
(query.get, frontend.acquire_sema). a test build lowers every module again and gives back none

### codegen_modules_reached

```mach
pub fun codegen_modules_reached(p: *mach.compile.project.Project) u32
```

how many modules, in topological order, the codegen pass lowered or would have: every one for an artifact
taken whole, whose one unit lowers them all, else those up to the unit it reached

### compile_module

```mach
pub fun compile_module(p: *mach.compile.project.Project, diags: *mach.base.diagnostic.DiagnosticStore, m: *Module, name: str) res[Object, mach.base.fail.Fail]
```

compile a mirl module of the project's own into an object

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `diags` | takes the warnings mirl gave |
| `m` | the module, spent whether it compiles or not |
| `name` | the object's name, no other object's in a link |
| **returns** | the object, which owns its storage in the session's backing allocator, or the refusal |

### run_link_pass

```mach
pub fun run_link_pass(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

the link stage's computation: the current objects, then the link the build's job names,
which runs only when one of its inputs moved

### prepare_link

```mach
pub fun prepare_link(p: *mach.compile.project.Project, artifact: str) err[mach.base.fail.Fail]
```

before the link stage's operation: when the artifact on disk is not what the link last wrote
to `artifact`, or nothing was linked yet, LINK_ARTIFACT moves to a value it never held, the
database's next revision, so the link runs again

### prepare_object_cache

```mach
pub fun prepare_object_cache(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

key the loaded modules and read `obj/` under their keys (compile/cache),
reported as the cache phase carved out of resolve, which it precedes

### module_in_current_project

```mach
pub fun module_in_current_project(p: *mach.compile.project.Project, fqn: mach.base.intern.StrId) bool
```

whether a module's path starts with the configured project's id

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `fqn` | the module's fully qualified name |
| **returns** | true when the path's first segment is the project id |

