[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **product**

# mach.front.sema.product

what sema publishes for a module, and how one module reads another's

Source: [`src/front/sema/product.mach`](../../../../src/front/sema/product.mach)

Uses types from [`mach.base.diagnostic`](../../base/diagnostic.md), [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.front.comptime.deep`](../comptime/deep.md), [`mach.front.comptime.scope`](../comptime/scope.md), [`mach.front.refusal`](../refusal.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.fields`](fields.md), [`mach.front.sema.growth`](growth.md), [`mach.front.sema.instance`](instance.md), [`mach.front.sema.interface`](interface.md), [`mach.report.phase`](../../report/phase.md), [`mach.session.module`](../../session/module.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.remap`](../../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`SemaResult`](#semaresult) | `rec` | what sema produced for one module, owned by the result and released with `result_dnit` |
| [`InstanceResult`](#instanceresult) | `rec` | one instance typed on its own, which every user of it reads |
| [`TypeExport`](#typeexport) | `rec` | a constant an array, record or case literal gives is a value naming a node of the store its module's interface publishes |
| [`ModuleSema`](#modulesema) | `rec` | exports are append-only, and `index` maps (origin, canon) to the first export with that key over the first `indexed` of them |
| [`Signature`](#signature) | `rec` | what typing a module's signatures gave: its declared types and bound constants, which its importers read before any of its bodies is typed |
| [`DefinitionPhase`](#definitionphase) | `def` | how far the frontend took a module when a definition was acquired |
| [`Definition`](#definition) | `rec` | a module's definition as far as a phase acquired it |
| [`DefinitionReader`](#definitionreader) | `rec` | reads the definitions of other modules, keeping the one acquired for each origin |
| [`DefinedSymbol`](#definedsymbol) | `rec` | a symbol and the definition of the module that declares it |
| [`SurfaceReader`](#surfacereader) | `rec` | reads the typed surfaces of other modules, keeping the one acquired for each module |
| [`ValueReader`](#valuereader) | `rec` | reads the interfaces other modules published once their bodies were typed, which alone hold what their constants are worth, keeping the one acquired for each module |
| [`SemaDeps`](#semadeps) | `rec` | what typing reads of other modules, for one computation |
| [`Source`](#source) | `rec` | how a computation's readers acquire what they read |

| Functions | |
| :--- | :--- |
| [`result_dnit`](#result_dnit) | release a semantic result; a nil result holds nothing |
| [`result_remap`](#result_remap) | the ids `r` holds rewritten to where a merge put them |
| [`result_shed`](#result_shed) | give back what only the module's own lowering reads of a semantic result, once it is lowered: its typing, its bound constants, its instances and its growth |
| [`instance_dnit`](#instance_dnit) | release a typed instance; a nil one holds nothing |
| [`instance_remap`](#instance_remap) | the ids `r` holds rewritten to where a merge put them |
| [`module_sema_init`](#module_sema_init) | an empty surface for one module |
| [`module_sema_dnit`](#module_sema_dnit) | releases the exports, graph and index of `module` |
| [`exports_index`](#exports_index) | brings the index of `module` up to its exports |
| [`module_export_for`](#module_export_for) | the export of `module` keyed (origin, canon), bringing the index up to the current exports |
| [`signature_dnit`](#signature_dnit) | release a module's signature; a nil one holds nothing |
| [`reader_init`](#reader_init) | a reader lives for one computation, which acquires the same current definition once per origin |
| [`reader_dnit`](#reader_dnit) | release a reader; a nil reader holds nothing |
| [`acquire_definition`](#acquire_definition) | the definition of module `origin` as far as each phase got: an importer is checked against what a rejected module resolved and typed, since what it refused carries the error type |
| [`acquire_symbol`](#acquire_symbol) | the current definition of `requested`, which module `origin` defines as this operation numbers it |
| [`deps_init`](#deps_init) | readers that have acquired nothing |
| [`deps_redirect`](#deps_redirect) | has `deps` acquire what it reads from here on through `from` |
| [`deps_dnit`](#deps_dnit) | release the lists of what `deps` acquired; the products themselves are borrowed |
| [`acquire_values`](#acquire_values) | the interface module `origin` published once its bodies were typed, read on the first request for it |
| [`acquire_surface`](#acquire_surface) | the typed surface of the module `owner`, read on the first request for it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `INFERRED_LEN_NONE` | `u64` | `0xFFFFFFFFFFFFFFFF` | a type node no literal or `embed` gave a length |
| `INFERRED_LEN_FAILED` | `u64` | `0xFFFFFFFFFFFFFFFE` | a `[_]T` annotation whose initializer was refused, already reported |
| `INFERRED_LEN_NEEDS_LITERAL` | `u64` | `0xFFFFFFFFFFFFFFFD` | a `[_]T` annotation on a binding whose initializer is absent or not an array or string literal |
| `DEFINITION_PARSED` | `DefinitionPhase` | `0` |  |
| `DEFINITION_RESOLVED` | `DefinitionPhase` | `1` |  |
| `DEFINITION_SIGNED` | `DefinitionPhase` | `2` |  |
| `DEFINITION_TYPED` | `DefinitionPhase` | `3` |  |

## Types

### SemaResult

```mach
pub rec SemaResult {
    field_graph:      mach.front.sema.fields.Graph;
    status:           mach.report.phase.PhaseStatus;
    alloc:            *std.allocator.Allocator;
    expr_type:        *mach.type.kind.TypeId;
    guard_case:       *u32;
    type_resolved_ty: *mach.type.kind.TypeId;
    inferred_len:     std.collections.map.Map[u32, u64];
    decl_type:        *mach.type.kind.TypeId;
    expr_count:       u32;
    type_count:       u32;
    decl_count:       u32;
    embed_paths:      *mach.base.intern.StrId;
    embed_path_count: u32;
    embed_path_cap:   u32;
    # the constants sema bound and the gates it decided, over the load's and resolve's
    constants: mach.front.comptime.scope.Bindings;
    # every instance the module's own code asks for, with where and from what each is asked,
    # and the calls and gates of its own typing (frame 0); each instance is typed by itself
    # (InstanceResult), not here
    instances: mach.front.sema.instance.Set;
    # whether the module's annotations reach a secret, which an instance of its templates
    # starts its own answer from
    has_secret: bool;
    # the growing cycles among the module's templates
    growth: mach.front.sema.growth.Analysis;
    # what the lowering of every importer reads of the module
    interface: mach.front.sema.interface.Interface;
    # why typing refused the module, if it did: a module-scope `$error` that only typing
    # decides fired in it, or a module it imports was refused
    refusal: mach.front.refusal.Refusal;
    # the `$bin` facts its load, resolution and typing read, comptime_scope.BIN_READ_ values
    # or'd, which no lowering trims
    bin_reads: u8;
}
```

what sema produced for one module, owned by the result and released with `result_dnit`

| Field | Type | |
| :--- | :--- | :--- |
| `field_graph` | `mach.front.sema.fields.Graph` | the field tables of the types the module was typed with |
| `status` | `mach.report.phase.PhaseStatus` | whether typing passed, rejected the module or failed internally |
| `alloc` | `*std.allocator.Allocator` | the allocator the typing arrays and embed paths are held in |
| `expr_type` | `*mach.type.kind.TypeId` | the type of each expression, `expr_count` of them |
| `type_resolved_ty` | `*mach.type.kind.TypeId` | the type each type node resolved to, `type_count` of them |
| `inferred_len` | `std.collections.map.Map[u32, u64]` | the length each `[_]` type node takes from its literal or `embed`, or an INFERRED_LEN_ value, by type index |
| `decl_type` | `*mach.type.kind.TypeId` | the type of each declaration, `decl_count` of them |
| `expr_count` | `u32` | how many expressions `expr_type` holds |
| `type_count` | `u32` | how many type nodes `type_resolved_ty` holds |
| `decl_count` | `u32` | how many declarations `decl_type` holds |
| `embed_paths` | `*mach.base.intern.StrId` | the path of each file an `embed` read, `embed_path_count` of them |
| `embed_path_count` | `u32` | how many embed paths are recorded |
| `embed_path_cap` | `u32` | how many embed paths `embed_paths` has room for |

### InstanceResult

```mach
pub rec InstanceResult {
    status:    mach.report.phase.PhaseStatus;
    set:       mach.front.sema.instance.Set;
    values:    mach.front.comptime.deep.Store;
    diags:     mach.base.diagnostic.DiagnosticStore;
    bin_reads: u8;
}
```

one instance typed on its own, which every user of it reads

| Field | Type | |
| :--- | :--- | :--- |
| `status` | `mach.report.phase.PhaseStatus` | whether its body type checks |
| `set` | `mach.front.sema.instance.Set` | the instance at its head (id 0), its typing in the head's frames, and after it every instance its body asks for, with where each is asked |
| `values` | `mach.front.comptime.deep.Store` | the constants its body builds, which answer to comptime_deep.INSTANCE_MODULE |
| `diags` | `mach.base.diagnostic.DiagnosticStore` | what typing it reported; a report the instance raises where it is asked for is placed nowhere (base_source.FILE_NIL), for the demand of each module reaching it to place |
| `bin_reads` | `u8` | the `$bin` facts its body read in its declaring module's scope, comptime_scope.BIN_READ_ values or'd |

### TypeExport

```mach
pub rec TypeExport {
    origin:   mach.session.module.StableModuleId;
    canon:    mach.base.intern.StrId;
    ty:       mach.type.kind.TypeId;
    constant: mach.front.resolve.ExportConstant;
}
```

a constant an array, record or case literal gives is a value naming a node of the store its
module's interface publishes

### ModuleSema

```mach
pub rec ModuleSema {
    path:    mach.base.intern.StrId;
    module:  mach.session.module.ModuleId;
    stable:  mach.session.module.StableModuleId;
    exports: std.collections.vector.Vector[TypeExport];
    graph:   mach.front.sema.fields.Graph;
    index:   std.collections.map.Map[u64, u32];
    indexed: usize;
    # the module is refused, by its own `$error` or an import's: an importer is not typed
    refused: bool;
}
```

exports are append-only, and `index` maps (origin, canon) to the first export with
that key over the first `indexed` of them. `stable` names the module whose surface it is

### Signature

```mach
pub rec Signature {
    alloc:            *std.allocator.Allocator;
    type_resolved_ty: *mach.type.kind.TypeId;
    type_count:       u32;
    interface:        mach.front.sema.interface.Interface;
    surface:          ModuleSema;
    refusal_open:     bool;
    refused:          bool;
}
```

what typing a module's signatures gave: its declared types and bound constants, which its
importers read before any of its bodies is typed. it owns what it holds

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the allocator `type_resolved_ty` is held in |
| `type_resolved_ty` | `*mach.type.kind.TypeId` | the type each type node resolved to, `type_count` of them |
| `type_count` | `u32` | how many type nodes `type_resolved_ty` holds |
| `interface` | `mach.front.sema.interface.Interface` | each declaration with its flags and parameters. a declaration's value is set only for an exported case literal, as the module's typing publishes the rest |
| `surface` | `ModuleSema` | what the module exports with its types. it says nothing of a refusal |
| `refusal_open` | `bool` | a module-scope directive of the module is decided only as its bodies are typed, so whether an `$error` refuses it is its whole typing's to say |
| `refused` | `bool` | the module's resolution or an import refused it |

### DefinitionPhase

```mach
pub def DefinitionPhase: u8
```

how far the frontend took a module when a definition was acquired

### Definition

```mach
pub rec Definition {
    parsed:     mach.front.resolve.ParsedDefinition;
    origin:     mach.session.module.ModuleId;
    rr:         *mach.front.resolve.ResolveResult;
    signature:  *Signature;
    sr:         *SemaResult;
    ctx:        *mach.front.comptime.scope.ComptimeCtx;
    attributes: *mach.front.comptime.scope.ComptimeCtx;
}
```

a module's definition as far as a phase acquired it

| Field | Type | |
| :--- | :--- | :--- |
| `signature` | `*Signature` | what typing its signatures gave, once signed |
| `ctx` | `*mach.front.comptime.scope.ComptimeCtx` | the scope its constants are read in, once typed |
| `attributes` | `*mach.front.comptime.scope.ComptimeCtx` | a scope that reads the load's records of its attributes, at every phase |

### DefinitionReader

```mach
pub rec DefinitionReader {
    ctx:      ptr;
    read:     fun(ptr, mach.session.module.ModuleId, DefinitionPhase) res[Definition, mach.base.fail.Fail];
    acquired: std.collections.vector.Vector[AcquiredDefinition];
}
```

reads the definitions of other modules, keeping the one acquired for each origin

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the context passed to `read` |
| `read` | `fun(ptr, mach.session.module.ModuleId, DefinitionPhase) res[Definition, mach.base.fail.Fail]` | acquires a module's definition as far as a phase |
| `acquired` | `std.collections.vector.Vector[AcquiredDefinition]` | each definition read so far, with the phase it reached |

### DefinedSymbol

```mach
pub rec DefinedSymbol {
    definition: Definition;
    symbol:     mach.front.resolve.Symbol;
}
```

a symbol and the definition of the module that declares it

| Field | Type | |
| :--- | :--- | :--- |
| `definition` | `Definition` | the declaring module's definition |
| `symbol` | `mach.front.resolve.Symbol` | the symbol as that module resolved it |

### SurfaceReader

```mach
pub rec SurfaceReader {
    ctx:      ptr;
    read:     fun(ptr, mach.session.module.StableModuleId) res[opt[*ModuleSema], mach.base.fail.Fail];
    acquired: std.collections.map.Map[u32, *ModuleSema];
}
```

reads the typed surfaces of other modules, keeping the one acquired for each module

a surface is borrowed from the driver, which shares one between every reader in a pass. a
reader asks for a module's surface where it needs it: what it depends on is what it asked for

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the context passed to `read` |
| `read` | `fun(ptr, mach.session.module.StableModuleId) res[opt[*ModuleSema], mach.base.fail.Fail]` | acquires the surface of a module, its field graph installed, none for a module that is not part of the build |
| `acquired` | `std.collections.map.Map[u32, *ModuleSema]` | each answer so far, nil for none, by the module's stable index |

### ValueReader

```mach
pub rec ValueReader {
    ctx:      ptr;
    read:     fun(ptr, mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail];
    acquired: std.collections.map.Map[u32, *mach.front.sema.interface.Interface];
}
```

reads the interfaces other modules published once their bodies were typed, which alone hold what
their constants are worth, keeping the one acquired for each module

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the context passed to `read` |
| `read` | `fun(ptr, mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail]` | acquires a module's interface, the fields of every type its values name installed |
| `acquired` | `std.collections.map.Map[u32, *mach.front.sema.interface.Interface]` | each interface read so far, by the module's id |

### SemaDeps

```mach
pub rec SemaDeps {
    definitions:    DefinitionReader;
    surfaces:       SurfaceReader;
    values:         ValueReader;
    import_refused: bool;
}
```

what typing reads of other modules, for one computation

| Field | Type | |
| :--- | :--- | :--- |
| `definitions` | `DefinitionReader` | the definitions of the modules that declare what it names |
| `surfaces` | `SurfaceReader` | the typed surfaces of those modules |
| `values` | `ValueReader` | the interfaces of the modules whose array, record or case constants it reads |
| `import_refused` | `bool` | a module it imports is refused, so it is not typed |

### Source

```mach
pub rec Source {
    ctx:        ptr;
    definition: fun(ptr, mach.session.module.ModuleId, DefinitionPhase) res[Definition, mach.base.fail.Fail];
    surface:    fun(ptr, mach.session.module.StableModuleId) res[opt[*ModuleSema], mach.base.fail.Fail];
    values:     fun(ptr, mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail];
}
```

how a computation's readers acquire what they read

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | the context passed to each of them |
| `definition` | `fun(ptr, mach.session.module.ModuleId, DefinitionPhase) res[Definition, mach.base.fail.Fail]` | acquires a module's definition as far as a phase |
| `surface` | `fun(ptr, mach.session.module.StableModuleId) res[opt[*ModuleSema], mach.base.fail.Fail]` | acquires a module's typed surface |
| `values` | `fun(ptr, mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail]` | acquires a module's interface with its constants' values |

## Functions

### result_dnit

```mach
pub fun result_dnit(r: *SemaResult)
```

release a semantic result; a nil result holds nothing

### result_remap

```mach
pub fun result_remap(r: *SemaResult, to: *mach.type.remap.Remap) err[mach.base.fail.Fail]
```

the ids `r` holds rewritten to where a merge put them

| Parameter | |
| :--- | :--- |
| `r` | the typing, its field graph installed in no table |
| `to` | where the merged layer's ids landed |
| **returns** | ok, or the refused allocation, after which the typing is only released |

### result_shed

```mach
pub fun result_shed(r: *SemaResult)
```

give back what only the module's own lowering reads of a semantic result, once it is lowered:
its typing, its bound constants, its instances and its growth. the interface every importer's
lowering reads, the field graph, the status and the refusal stay

### instance_dnit

```mach
pub fun instance_dnit(r: *InstanceResult)
```

release a typed instance; a nil one holds nothing

### instance_remap

```mach
pub fun instance_remap(r: *InstanceResult, to: *mach.type.remap.Remap) err[mach.base.fail.Fail]
```

the ids `r` holds rewritten to where a merge put them. its reports hold text

| Parameter | |
| :--- | :--- |
| `r` | the typed instance |
| `to` | where the merged layer's ids landed |
| **returns** | ok, or the refused allocation, after which the instance is only released |

### module_sema_init

```mach
pub fun module_sema_init(a: *std.allocator.Allocator, path: mach.base.intern.StrId, module: mach.session.module.ModuleId, stable: mach.session.module.StableModuleId) ModuleSema
```

an empty surface for one module

| Parameter | |
| :--- | :--- |
| `a` | the allocator its exports, graph and index are held in |
| `path` | the module's path |
| `module` | the module's id in this session |
| `stable` | the module's stable id |
| **returns** | the surface, released with `module_sema_dnit` |

### module_sema_dnit

```mach
pub fun module_sema_dnit(module: *ModuleSema)
```

releases the exports, graph and index of `module`

| Parameter | |
| :--- | :--- |
| `module` | the surface to release |

### exports_index

```mach
pub fun exports_index(module: *ModuleSema) err[std.allocator.Error]
```

brings the index of `module` up to its exports. once it has, a lookup writes nothing, so threads
may share the surface

| Parameter | |
| :--- | :--- |
| `module` | the surface to index |
| **returns** | ok, or the refused allocation |

### module_export_for

```mach
pub fun module_export_for(module: *ModuleSema, origin: mach.session.module.StableModuleId, canon: mach.base.intern.StrId) res[opt[TypeExport], std.allocator.Error]
```

the export of `module` keyed (origin, canon), bringing the index up to the current exports

### signature_dnit

```mach
pub fun signature_dnit(g: *Signature)
```

release a module's signature; a nil one holds nothing

| Parameter | |
| :--- | :--- |
| `g` | the signature to release |

### reader_init

```mach
pub fun reader_init(ctx: ptr, read: fun(ptr, mach.session.module.ModuleId, DefinitionPhase) res[Definition, mach.base.fail.Fail],
    a: *std.allocator.Allocator) DefinitionReader
```

a reader lives for one computation, which acquires the same current definition once per origin

### reader_dnit

```mach
pub fun reader_dnit(reader: *DefinitionReader)
```

release a reader; a nil reader holds nothing

### acquire_definition

```mach
pub fun acquire_definition(reader: *DefinitionReader, origin: mach.session.module.ModuleId, phase: DefinitionPhase) res[Definition, mach.base.fail.Fail]
```

the definition of module `origin` as far as each phase got: an importer is checked against
what a rejected module resolved and typed, since what it refused carries the error type

### acquire_symbol

```mach
pub fun acquire_symbol(reader: *DefinitionReader, requested: *mach.front.resolve.Symbol, origin: mach.session.module.ModuleId,
    phase: DefinitionPhase) res[DefinedSymbol, mach.base.fail.Fail]
```

the current definition of `requested`, which module `origin` defines as this operation numbers it

### deps_init

```mach
pub fun deps_init(from: Source, a: *std.allocator.Allocator) SemaDeps
```

readers that have acquired nothing

| Parameter | |
| :--- | :--- |
| `from` | what they acquire through |
| `a` | the allocator what they acquired is listed in |
| **returns** | the readers, released with `deps_dnit` |

### deps_redirect

```mach
pub fun deps_redirect(deps: *SemaDeps, from: Source)
```

has `deps` acquire what it reads from here on through `from`. what it acquired stays

| Parameter | |
| :--- | :--- |
| `deps` | the readers |
| `from` | what they acquire through |

### deps_dnit

```mach
pub fun deps_dnit(deps: *SemaDeps)
```

release the lists of what `deps` acquired; the products themselves are borrowed

| Parameter | |
| :--- | :--- |
| `deps` | the readers to release |

### acquire_values

```mach
pub fun acquire_values(reader: *ValueReader, origin: mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail]
```

the interface module `origin` published once its bodies were typed, read on the first request
for it

| Parameter | |
| :--- | :--- |
| `reader` | the interfaces acquired so far |
| `origin` | the module |
| **returns** | the interface, or the failure to read it, after which the next request reads it again |

### acquire_surface

```mach
pub fun acquire_surface(reader: *SurfaceReader, owner: mach.session.module.StableModuleId) res[opt[*ModuleSema], mach.base.fail.Fail]
```

the typed surface of the module `owner`, read on the first request for it

| Parameter | |
| :--- | :--- |
| `reader` | the surfaces acquired so far |
| `owner` | the module |
| **returns** | the surface, none for a module that is not part of the build, or the failure to read it, after which the next request reads it again |

