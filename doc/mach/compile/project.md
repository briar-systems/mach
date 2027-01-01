[mach](../README.md) / [compile](README.md) / **project**

# mach.compile.project

one project compiled for one build cell: its configuration, target, modules and objects

a `Project` is its parts, each filled by the phase that owns it: the cell's configuration, the
target it opens, what the load found, the object cache's state and what the codegen passes and the
link leave behind. each loaded module's staged products and cache record are on its `ModuleEntry`.
a `Closure` is the located dependency closure a plan's cells share.

Source: [`src/compile/project.mach`](../../../src/compile/project.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md), [`mach.base.fail`](../base/fail.md), [`mach.base.handle`](../base/handle.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.base.source.provider.disk`](../base/source/provider/disk.md), [`mach.base.source.provider.overlay`](../base/source/provider/overlay.md), [`mach.compile.backend`](backend.md), [`mach.compile.cache.record`](cache/record.md), [`mach.compile.cache.state`](cache/state.md), [`mach.compile.demand`](demand.md), [`mach.compile.offer.storage`](offer/storage.md), [`mach.compile.pass`](pass.md), [`mach.compile.readahead`](readahead.md), [`mach.compile.remark`](remark.md), [`mach.compile.request`](request.md), [`mach.front.comptime.scope`](../front/comptime/scope.md), [`mach.front.expect`](../front/expect.md), [`mach.front.load`](../front/load.md), [`mach.lower.context`](../lower/context.md), [`mach.lower.linkage`](../lower/linkage.md), [`mach.manifest.link`](../manifest/link.md), [`mach.manifest.model`](../manifest/model.md), [`mach.manifest.plan`](../manifest/plan.md), [`mach.manifest.template`](../manifest/template.md), [`mach.report.readout`](../report/readout.md), [`mach.session`](../session.md), [`mach.session.module`](../session/module.md), [`mach.session.query`](../session/query.md), [`mach.target.resolved`](../target/resolved.md).

| Type | | |
| :--- | :--- | :--- |
| [`RootSet`](#rootset) | `def` | which entries a load starts from |
| [`TargetEntry`](#targetentry) | `rec` | the target a configured cell builds for and the artifact it builds, as target_entry_of makes it |
| [`DepEntry`](#depentry) | `rec` | one dependency of a located closure |
| [`Closure`](#closure) | `rec` | a root manifest's located dependency closure: every dependency realized under dep/, its manifest read once, and its direct edges |
| [`ProjectConfig`](#projectconfig) | `rec` | what a configured build cell compiles, read from its manifest when the build begins and fixed from then on |
| [`ArtifactEntry`](#artifactentry) | `rec` | an artifact entry the union walk loads: the entry module, the artifact it is of, its kind and where the artifact's `entry` is written in the manifest |
| [`ModuleSummary`](#modulesummary) | `rec` | what a load keyed a module under (compile/cache, key_module) |
| [`Built`](#built) | `rec` | one object the build makes of a module, normal or test: its lowered unit, the object, where its bytes went and what the object cache staged for it |
| [`Owner`](#owner) | `rec` | the module that owns an instance the build shares (compile/ownership) |
| [`ModuleEntry`](#moduleentry) | `rec` | a module the project loaded: its identity, what the load decided for it, and what the build made of it |
| [`Record`](#record) | `rec` | the cache record a compiled object carries into `obj/`, nil until the cache publishes one |
| [`Load`](#load) | `rec` | what the load works from and what it found: the entries it starts at, the modules it reached and their order |
| [`PassRun`](#passrun) | `rec` | what a codegen pass left for the presentation and for the pass after it |
| [`Project`](#project) | `rec` | one project compiled for one build cell |
| [`LinkJob`](#linkjob) | `rec` | the link a build asks of its link stage: the artifact it writes and the action that writes it from the stage's current objects |

| Functions | |
| :--- | :--- |
| [`own_names`](#own_names) | give a configured entry its own copy of its declared target's extension and fact names, which the manifest it was made from owns, so the entry holds none of the manifest's arrays |
| [`target_entry_of`](#target_entry_of) | the target entry a selected build unit describes: the one place a TargetEntry is built, so every field is carried wherever an entry is made |
| [`closure_init`](#closure_init) | a closure that holds no dependency |
| [`closure_dnit`](#closure_dnit) | free every entry of a closure, leaving it empty |
| [`kind_name`](#kind_name) | the manifest's spelling of artifact kind `k`, interned: `bin` for an executable, else its output kind's |
| [`module_entry`](#module_entry) | the entry of a module nothing was read or built of yet |
| [`record_dnit`](#record_dnit) | give back a record's bytes |
| [`unit_count`](#unit_count) | the units the build compiles its emitted modules in, one object each: one per module, or one for them all where the family that compiles the build takes an artifact whole |
| [`unit_module`](#unit_module) | the module whose entry holds unit `u`'s object, mirl text and listing: the module itself, or for an artifact taken whole the last module emitted, which no other emitted module imports |
| [`link_name_for`](#link_name_for) | the name a C symbol `bare` takes in the target's objects: the prefix mink's registry gives a C symbol of the target's format on its architecture, then `bare` |
| [`staged_dnit`](#staged_dnit) | drop what the object cache restored of one object, whose `object` is borrowed and stays |
| [`all_staged_dnit`](#all_staged_dnit) | drop what the object cache restored of every module's objects |
| [`built_dnit`](#built_dnit) | give back what the project holds of one object, leaving nothing built |
| [`recorded_dnit`](#recorded_dnit) | give back the front end's warnings a module's record held |
| [`lower_scope_dnit`](#lower_scope_dnit) | release the scope lowering bound a module's constants in |
| [`module_products_dnit`](#module_products_dnit) | give back everything the build made of module `m`, leaving its entry as `module_entry` makes one but for its file and what the load decided, which stay |
| [`remarks_dnit`](#remarks_dnit) | give back the remarks the project holds |
| [`dnit_project`](#dnit_project) | release a project and everything it owns |
| [`set_origin`](#set_origin) | attribute what the project's phases report directly, outside a query, to the phase now running: both the project's store and the session's |
| [`init_project`](#init_project) | make `p` an empty project of session `s`, resetting the session's diagnostics and presentation |
| [`dep_entries_dnit`](#dep_entries_dnit) | release `count` dependency entries and their array of `capacity` |
| [`module_named`](#module_named) | the module loaded under `fqn`, nil when none is |
| [`module_count`](#module_count) | the loaded module count, the next ModuleId to be issued |
| [`module_at`](#module_at) | the entry behind a ModuleId the project has issued |
| [`link_entry_count`](#link_entry_count) | how many link entries the build unit's link reads: the cell's own, then those the dependency closure exports to it |
| [`link_entry_at`](#link_entry_at) | the `i`th link entry the build unit's link reads, in link_entry_count's order |
| [`link_entry_loading`](#link_entry_loading) | the link entry whose loader name is `lib` when no entry is keyed `lib`, nil otherwise |
| [`module_reserve`](#module_reserve) | make room for one more entry so the next module_append cannot fail |
| [`module_append`](#module_append) | publish an entry under the next ModuleId into the slot module_reserve made |
| [`dep_count`](#dep_count) | how many modules a loaded module imports |
| [`dep_at`](#dep_at) | the module a loaded module imports at `i`, as its load record names it |
| [`module_by_file`](#module_by_file) | the loaded module a source file backs, by a scan of the module table: editor edits arrive as file ids and the table is small beside the work a refresh saves |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `ROOT_ARTIFACT` | `RootSet` | `0` | the entry of the one artifact the cell builds |
| `ROOT_UNION` | `RootSet` | `1` | the entry of every artifact of the project, as an editor reads one |

## Types

### RootSet

```mach
pub def RootSet: u8
```

which entries a load starts from

### TargetEntry

```mach
pub rec TargetEntry {
    name:          mach.base.intern.StrId;
    os_name:       mach.base.intern.StrId;
    isa_name:      mach.base.intern.StrId;
    abi_name:      mach.base.intern.StrId;
    of_name:       mach.base.intern.StrId;
    platform_name: mach.base.intern.StrId;
    # the declared target the entry selects, with every key the manifest states
    declared: mach.manifest.model.TargetDef;
    # the entry is of no artifact, a target and a profile alone, as the union's is: it has no
    # entrypoint, kind or linkage, and links nothing
    whole:      bool;
    entrypoint: mach.base.intern.StrId;
    # where the artifact's `entry` is written in the manifest
    entry_at: mach.base.source.Location;
    # the artifact's kind, as mink's output kinds spell it
    kind: Spelled;
    # the name of the artifact's `linkage`, nil for the target's default, and where it was
    # written
    linkage:      mach.base.intern.StrId;
    linkage_from: mach.manifest.model.Origin;
    # the selected profile's `optimize`
    optimize:  bool;
    libs:      *mach.manifest.link.LinkRequirement;
    lib_count: u32;
}
```

the target a configured cell builds for and the artifact it builds, as target_entry_of makes it

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the target's name |
| `os_name` | `mach.base.intern.StrId` | its system |
| `isa_name` | `mach.base.intern.StrId` | its architecture |
| `abi_name` | `mach.base.intern.StrId` | its abi |
| `of_name` | `mach.base.intern.StrId` | its object format |
| `platform_name` | `mach.base.intern.StrId` | its platform |
| `entrypoint` | `mach.base.intern.StrId` | the artifact's entry, as the manifest writes it |
| `libs` | `*mach.manifest.link.LinkRequirement` | the cell's own link requirements |
| `lib_count` | `u32` | length of `libs` |

### DepEntry

```mach
pub rec DepEntry {
    alias:           mach.base.intern.StrId;
    project_id:      mach.base.intern.StrId;
    project_dir_src: mach.base.intern.StrId;
    vendor_root:     mach.base.intern.StrId;
    source:          mach.base.intern.StrId;
    ref:             mach.base.intern.StrId;
    chain:           mach.base.intern.StrId;
    root_declared:   bool;
    # the project each of its dependency declarations reaches, nil for one
    # left out as never realized
    direct:       *mach.base.intern.StrId;
    direct_count: u32;
    manifest:     mach.manifest.model.Manifest;
}
```

one dependency of a located closure

| Field | Type | |
| :--- | :--- | :--- |
| `alias` | `mach.base.intern.StrId` | the key it is declared and realized under |
| `project_id` | `mach.base.intern.StrId` | the project id its manifest states |
| `project_dir_src` | `mach.base.intern.StrId` | its manifest's `src` |
| `vendor_root` | `mach.base.intern.StrId` | the directory it is realized in |
| `source` | `mach.base.intern.StrId` | a label of where it comes from, as messages show it |
| `ref` | `mach.base.intern.StrId` | the ref its selecting declaration names |
| `chain` | `mach.base.intern.StrId` | how the root reaches it, as messages show it |
| `root_declared` | `bool` | the root manifest declares it itself |
| `manifest` | `mach.manifest.model.Manifest` | its manifest, read once |

### Closure

```mach
pub rec Closure {
    alloc: *std.allocator.Allocator;
    deps:  *DepEntry;
    count: u32;
}
```

a root manifest's located dependency closure: every dependency realized under
dep/, its manifest read once, and its direct edges. a plan locates it once and
every cell it configures borrows it. a project configured without one locates
and owns its own

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | owns the entries, their manifests and their edges |

### ProjectConfig

```mach
pub rec ProjectConfig {
    id:                mach.base.intern.StrId;
    version:           mach.base.intern.StrId;
    bin_name:          mach.base.intern.StrId;
    bin_kind:          mach.base.intern.StrId;
    icon:              mach.base.intern.StrId;
    app_manifest:      mach.base.intern.StrId;
    artifact:          *mach.manifest.model.ArtifactDef;
    module:            mach.base.intern.StrId;
    dir_src:           mach.base.intern.StrId;
    project_root:      mach.base.intern.StrId;
    home_root:         mach.base.intern.StrId;
    owner:             DepEntry;
    dependency_owned:  bool;
    closure:           Closure;
    targets:           *TargetEntry;
    target_count:      u32;
    deps:              *DepEntry;
    dep_count:         u32;
    dep_allow:         *mach.base.diagnostic.kind.KindSet;
    cascade_libs:      *mach.manifest.link.LinkRequirement;
    cascade_lib_count: u32;
    profile:           mach.base.intern.StrId;
    project_work:      mach.base.intern.StrId;
    steps:             *mach.manifest.model.StepDef;
    step_count:        u32;
    step_order:        *u32;
    step_order_count:  u32;
    art_reqs:          *mach.manifest.template.Requirement;
    art_req_count:     u32;
    req_scopes:        *mach.manifest.template.Requirements;
    req_scope_count:   u32;
    target_entry:      *TargetEntry;
    directory:         mach.base.intern.StrId;
}
```

what a configured build cell compiles, read from its manifest when the build begins and fixed from
then on

| Field | Type | |
| :--- | :--- | :--- |
| `id` | `mach.base.intern.StrId` | the id of the project that declares the cell |
| `version` | `mach.base.intern.StrId` | its version |
| `bin_name` | `mach.base.intern.StrId` | the name of the cell's artifact, STR_NIL for a cell of none |
| `bin_kind` | `mach.base.intern.StrId` | the kind of the cell's artifact as the manifest spells it, what `$bin.kind` reads, STR_NIL for a cell of none |
| `icon` | `mach.base.intern.StrId` | the artifact's icon file, STR_NIL for none |
| `app_manifest` | `mach.base.intern.StrId` | the artifact's application manifest file, STR_NIL for none |
| `artifact` | `*mach.manifest.model.ArtifactDef` | the cell's artifact as its manifest declares it, borrowed from the manifest a build configures from, nil for a cell of none and in a project `compile.analyze` returns, which outlives the manifest it read |
| `module` | `mach.base.intern.StrId` | the artifact's `entry`, as the manifest writes it |
| `dir_src` | `mach.base.intern.StrId` | the declaring project's source directory |
| `project_root` | `mach.base.intern.StrId` | the directory of the project that declares the cell: the root project, or for a dependency's cell the dependency's realization |
| `home_root` | `mach.base.intern.StrId` | the root project's directory, where `project_work` is rooted |
| `owner` | `DepEntry` | the dependency that declares the cell, as the closure holds it, meaningful only with `dependency_owned` |
| `dependency_owned` | `bool` | the cell is a requirement of a dependency's default library artifacts, built for the root project |
| `closure` | `Closure` | the closure this project located itself, when it was configured without one to borrow, empty otherwise |
| `targets` | `*TargetEntry` | the targets the cell was configured with, `target_entry` the first |
| `target_count` | `u32` | length of `targets` |
| `deps` | `*DepEntry` | the realized closure the cell compiles against: the root's whole closure, or a dependency cell's own transitive closure. the array is the project's, each entry borrowed from the closure |
| `dep_count` | `u32` | length of `deps` |
| `dep_allow` | `*mach.base.diagnostic.kind.KindSet` | the `allow` of the profile each of `deps` selects with no profile named, parallel to `deps`, nil unless the build shows dependencies' warnings |
| `cascade_libs` | `*mach.manifest.link.LinkRequirement` | the link requirements the dependency closure exports to the cell |
| `cascade_lib_count` | `u32` | length of `cascade_libs` |
| `profile` | `mach.base.intern.StrId` | the selected profile's name |
| `project_work` | `mach.base.intern.StrId` | the root manifest's `[project].work`, expanded for the cell |
| `steps` | `*mach.manifest.model.StepDef` | the declaring manifest's steps, a copy of the project's own |
| `step_count` | `u32` | length of `steps` |
| `step_order` | `*u32` | the steps the cell needs, by index into `steps`, in execution order |
| `step_order_count` | `u32` | length of `step_order` |
| `art_reqs` | `*mach.manifest.template.Requirement` | the requirements of the cell's artifact, in its declaring manifest |
| `art_req_count` | `u32` | length of `art_reqs` |
| `req_scopes` | `*mach.manifest.template.Requirements` | one requirement scope per project the cell compiles, the declaring project's first |
| `req_scope_count` | `u32` | length of `req_scopes` |
| `target_entry` | `*TargetEntry` | the entry of `targets` the cell builds, nil until the manifest is read |
| `directory` | `mach.base.intern.StrId` | the directory the build runs in, absolute: a relative source path resolves against it, and a build with debug information names it as every unit's compilation directory |

### ArtifactEntry

```mach
pub rec ArtifactEntry {
    fqn:      mach.base.intern.StrId;
    artifact: mach.base.intern.StrId;
    kind:     Spelled;
    at:       mach.base.source.Location;
}
```

an artifact entry the union walk loads: the entry module, the artifact it is of, its kind and
where the artifact's `entry` is written in the manifest

| Field | Type | |
| :--- | :--- | :--- |
| `fqn` | `mach.base.intern.StrId` | the entry module's fully qualified name |
| `artifact` | `mach.base.intern.StrId` | the artifact it is of |
| `kind` | `Spelled` | the artifact's kind |
| `at` | `mach.base.source.Location` | where the manifest writes the artifact's `entry` |

### ModuleSummary

```mach
pub rec ModuleSummary {
    object:   [32]u8;
    template: [32]u8;
    placed:   [32]u8;
    offer:    [32]u8;
    owners:   [32]u8;
    ready:    bool;
}
```

what a load keyed a module under (compile/cache, key_module)

| Field | Type | |
| :--- | :--- | :--- |
| `object` | `[32]u8` | the key of its object, shared with its test object |
| `template` | `[32]u8` | the digest of what an instance of its templates reads of it and of all it imports |
| `placed` | `[32]u8` | the digest of its own template source and of where each token of it is, all zero in a build with no debug information |
| `offer` | `[32]u8` | the key of the bodies it offers its importers' inliners, all zero in a build that makes no offers |
| `owners` | `[32]u8` | the digest of the shared instances it asks for and the module that owns each (compile/ownership), settled once every module is typed, all zero where nothing is shared |
| `ready` | `bool` | the rest is computed for this load |

### Built

```mach
pub rec Built {
    unit:          *mach.lower.context.Unit;
    object:        *Object;
    output:        str;
    away:          bool;
    home:          str;
    digest:        [32]u8;
    owners:        [32]u8;
    staged:        bool;
    staged_facts:  mach.compile.cache.record.Facts;
    record:        Record;
    cache_checked: bool;
    cache_hit:     bool;
    cache_under:   [32]u8;
    replays:       bool;
}
```

one object the build makes of a module, normal or test: its lowered unit, the object, where its bytes went and what
the object cache staged for it

| Field | Type | |
| :--- | :--- | :--- |
| `unit` | `*mach.lower.context.Unit` | the lowered unit the object was compiled from, nil when none was lowered |
| `object` | `*Object` | the object, borrowed from the codegen product, nil until the product is made |
| `output` | `str` | where the object is written once its unit completes, nil for held until the build ends |
| `away` | `bool` | the object is in the file `home` and `object` is empty until a link reads it back |
| `home` | `str` | the file this build wrote the object to, `output`, or restored it from |
| `digest` | `[32]u8` | the sha-256 of the bytes this build wrote to `home` or restored from there |
| `owners` | `[32]u8` | the digest of the owners the restored object was last held to (compile/cache/objects, Written) |
| `staged` | `bool` | the object cache restored the object and the codegen query did not take it yet |
| `staged_facts` | `mach.compile.cache.record.Facts` | what the record of the restored object states, kept once the object is taken |
| `record` | `Record` | the record the object carries into `obj/` |
| `cache_checked` | `bool` | the object cache was asked for the object under `cache_under` |
| `cache_hit` | `bool` | it held one |
| `cache_under` | `[32]u8` | the key it was asked under |
| `replays` | `bool` | this load restored it, and the back half's warnings its record holds are not reported yet |

### Owner

```mach
pub rec Owner {
    place: u32;
    key:   [32]u8;
}
```

the module that owns an instance the build shares (compile/ownership)

| Field | Type | |
| :--- | :--- | :--- |
| `place` | `u32` | where it stands in `Load.topo` |
| `key` | `[32]u8` | what the instance's code is made from (cache.instance_key), all zero in a build the cache does not key |

### ModuleEntry

```mach
pub rec ModuleEntry {
    fqn:              mach.base.intern.StrId;
    file_id:          mach.base.source.FileId;
    stable_id:        mach.session.module.StableModuleId;
    load:             mach.front.load.Module;
    normal:           Built;
    test:             Built;
    view_outputs:     [compile_view.COUNT]str;
    summary:          ModuleSummary;
    frontend_skipped: bool;
    recorded:         mach.base.diagnostic.DiagnosticStore;
    recorded_held:    bool;
    lower_scope:      mach.front.comptime.scope.ComptimeCtx;
    lower_scoped:     bool;
    open:             ptr;
    expects:          mach.front.expect.Index;
    released:         bool;
    held_expects:     std.collections.vector.Vector[mach.base.diagnostic.Expectation];
    outside:          std.collections.vector.Vector[bool];
    place:            u32;
    owned:            std.collections.vector.Vector[u32];
    offer:            mach.compile.offer.storage.Offer;
}
```

a module the project loaded: its identity, what the load decided for it, and what the build made of it. its front-end
products are the query engine's, keyed by its file and its stable id, and read through mach.compile.frontend.
`module_entry` makes one, and `module_products_dnit` gives back what the build made of one

| Field | Type | |
| :--- | :--- | :--- |
| `fqn` | `mach.base.intern.StrId` | its fully qualified name |
| `file_id` | `mach.base.source.FileId` | its source file, FILE_NIL until the load reads it |
| `stable_id` | `mach.session.module.StableModuleId` | the id its query products are keyed by |
| `load` | `mach.front.load.Module` | what the load decided for it and the imports it records |
| `normal` | `Built` | its normal object |
| `test` | `Built` | its test object, beside the normal one and never changing it: its tests and what they reach that the normal object does not define |
| `view_outputs` | `[compile_view.COUNT]str` | where its step writes each view of it, by compile_view.VIEWS, "" for nowhere |
| `summary` | `ModuleSummary` | the digests its objects and its importers are keyed by |
| `frontend_skipped` | `bool` | its object is reused, its record stands for its whole source, and nothing the build compiles imports it, so the build does not ask for its front end: its record stands in for its front end's warnings |
| `recorded` | `mach.base.diagnostic.DiagnosticStore` | those warnings, with `recorded_held` |
| `recorded_held` | `bool` | `recorded` holds a store |
| `lower_scope` | `mach.front.comptime.scope.ComptimeCtx` | the scope lowering binds its constants in, with `lower_scoped` |
| `lower_scoped` | `bool` | a lowering made `lower_scope` |
| `open` | `ptr` | its typing between its signatures and its bodies, which mach.compile.frontend alone keeps, takes and releases, and only within one query operation. nil when it has none |
| `expects` | `mach.front.expect.Index` | where its `#[expect]` declarations stand, read once per parse of it |
| `released` | `bool` | its front-end products were given back once it was lowered |
| `held_expects` | `std.collections.vector.Vector[mach.base.diagnostic.Expectation]` | its expectations, collected as it was released, which a later refresh reads |
| `outside` | `std.collections.vector.Vector[bool]` | per declaration of its syntax, whether it is a `pub` function code outside the module may name (compile/named) |
| `place` | `u32` | where it stands in `Load.topo`, as the owners of the build's shared instances were settled |
| `owned` | `std.collections.vector.Vector[u32]` | the shared instances its normal object defines for the build's others, by their ids in the project's `instances` (compile/ownership) |
| `offer` | `mach.compile.offer.storage.Offer` | the bodies its normal object offers its importers' inliners (compile/offer): made by its unit's run, handed to its importers as soon as it is made and moved here at its unit's completion, or read from the record of its restored object, empty when it offers none. only the owner replaces it, at its own unit's completion, and the bytes it held were handed to no unit of that pass |

### Record

```mach
pub rec Record {
    bytes: *u8;
    len:   u32;
}
```

the cache record a compiled object carries into `obj/`, nil until the cache publishes one

| Field | Type | |
| :--- | :--- | :--- |
| `bytes` | `*u8` | the encoded record, from the session's allocator |
| `len` | `u32` | length of `bytes` |

### Load

```mach
pub rec Load {
    roots:               RootSet;
    union_entries:       *ArtifactEntry;
    union_entry_count:   u32;
    union_lead:          mach.base.intern.StrId;
    foreign_entries:     *ArtifactEntry;
    foreign_entry_count: u32;

    modules: mach.base.handle.StableChunks[ModuleEntry];
    loader:  mach.front.load.Loader;
    disk:    mach.base.source.provider.disk.Disk;
    overlay: mach.base.source.provider.overlay.Overlay;
    ahead:   *mach.compile.readahead.ReadAhead;

    topo:      *mach.session.module.ModuleId;
    topo_len:  u32;
    topo_cap:  u32;
    plain_len: u32;
    emit_len:  u32;
}
```

what the load works from and what it found: the entries it starts at, the modules it reached and
their order

| Field | Type | |
| :--- | :--- | :--- |
| `roots` | `RootSet` | which entries the load starts from |
| `union_entries` | `*ArtifactEntry` | under ROOT_UNION, the entry of each artifact the target builds, in load order |
| `union_entry_count` | `u32` | length of `union_entries` |
| `union_lead` | `mach.base.intern.StrId` | the artifact whose entry the union loads first, so a module it reaches is its, STR_NIL for the union's own order |
| `foreign_entries` | `*ArtifactEntry` | the entries of artifacts this target does not build, loaded so the modules only they reach are known and left out of the compiled set |
| `foreign_entry_count` | `u32` | length of `foreign_entries` |
| `modules` | `mach.base.handle.StableChunks[ModuleEntry]` | every module the load reached, at the index its id gives |
| `loader` | `mach.front.load.Loader` | the front end's load over the cell's packages, read through the session's open buffers |
| `disk` | `mach.base.source.provider.disk.Disk` | the cell's packages on disk |
| `overlay` | `mach.base.source.provider.overlay.Overlay` | the session's open buffers over `disk` |
| `ahead` | `*mach.compile.readahead.ReadAhead` | the files the running load walk reads and parses ahead of itself, nil when it reads none |
| `topo` | `*mach.session.module.ModuleId` | the modules in topological order, every import before its importer |
| `topo_len` | `u32` | how many modules `topo` orders |
| `topo_cap` | `u32` | how many `topo` has room for |
| `plain_len` | `u32` | how many of `topo`, from its start, the artifact itself is built of: what its entries reach through imports not marked `#[testing]`, in one order whether or not the build runs tests |
| `emit_len` | `u32` | how many of `topo`, from its start, the build compiles: the plain ones, and every module in a test build |

### PassRun

```mach
pub rec PassRun {
    reached: u32;
    threads: u32;
}
```

what a codegen pass left for the presentation and for the pass after it

| Field | Type | |
| :--- | :--- | :--- |
| `reached` | `u32` | the units the pass reached in order: every unit, or those up to and holding the one whose failure ended the pass, which are all its presentation names |
| `threads` | `u32` | the threads it compiled on, 0 when it compiled on the owner |

### Project

```mach
pub rec Project {
    s:        *mach.session.Session;
    alloc:    *std.allocator.Allocator;
    req:      mach.compile.request.BuildRequest;
    progress: *mach.report.readout.Progress;
    queries:  mach.session.query.QueryRuntime[Project];
    diags:    mach.base.diagnostic.DiagnosticStore;

    config: ProjectConfig;

    target:        mach.target.resolved.Target;
    back:          mach.compile.backend.Back;
    compiler_name: mach.base.intern.StrId;
    compiler_ver:  mach.base.intern.StrId;

    load:           Load;
    linkage:        mach.lower.linkage.Linkage;
    instances:      mach.compile.demand.Registry;
    owners:         std.collections.map.Map[mach.base.intern.StrId, Owner];
    since:          u64;
    context_digest: [32]u8;
    context_frozen: bool;

    cache:   mach.compile.cache.state.State;
    pass:    *mach.compile.pass.Pass;
    codegen: PassRun;
    tests:   PassRun;
    remarks: std.collections.vector.Vector[mach.compile.remark.Remark];
    link:    *LinkJob;
}
```

one project compiled for one build cell. begin_build fills the request and the configuration, and
the load the target and all that is read of the modules, so what a phase finds here is what the
phases before it left

| Field | Type | |
| :--- | :--- | :--- |
| `s` | `*mach.session.Session` | the session it builds in |
| `alloc` | `*std.allocator.Allocator` | owns what the project holds |
| `req` | `mach.compile.request.BuildRequest` | what the host asked of the cell |
| `progress` | `*mach.report.readout.Progress` | the unit's phase rows, nil when nothing reads them |
| `queries` | `mach.session.query.QueryRuntime[Project]` | the query engine over the session's database, computing for this project |
| `diags` | `mach.base.diagnostic.DiagnosticStore` | what its phases report outside a query |
| `config` | `ProjectConfig` | what the cell compiles |
| `target` | `mach.target.resolved.Target` | the target the cell builds for, opened when the load begins |
| `back` | `mach.compile.backend.Back` | mirl's target for the cell and mink's formats, opened with `target`, which compile and link the build |
| `compiler_name` | `mach.base.intern.StrId` | the running compiler's name, as `$mach.compiler` reads it |
| `compiler_ver` | `mach.base.intern.StrId` | the running compiler's version |
| `load` | `Load` | the modules the load reached |
| `linkage` | `mach.lower.linkage.Linkage` | what the load declares about linkage and the link phase offers the linker |
| `instances` | `mach.compile.demand.Registry` | every instance the build's modules met, described for its typing |
| `owners` | `std.collections.map.Map[mach.base.intern.StrId, Owner]` | the module that owns each shared instance, by the instance's symbol (compile/ownership) |
| `since` | `u64` | the first query operation this project ran. a product read between its operations counts only when one of them reached it |
| `context_digest` | `[32]u8` | the fingerprint of the build context, once frozen |
| `context_frozen` | `bool` | the build context is frozen, so a change to it is refused |
| `cache` | `mach.compile.cache.state.State` | the object cache's state |
| `pass` | `*mach.compile.pass.Pass` | the codegen pass under way, nil outside one |
| `codegen` | `PassRun` | what the codegen pass left |
| `tests` | `PassRun` | what the test pass left |
| `remarks` | `std.collections.vector.Vector[mach.compile.remark.Remark]` | the remarks mirl gave compiling the modules, placed, in the order the modules completed, where the build asks for its report (`--passes`), their text owned through the session's backing allocator |
| `link` | `*LinkJob` | what the link stage writes and how, set by the build for the span of its link stage |

### LinkJob

```mach
pub rec LinkJob {
    artifact: str;
    ctx:      ptr;
    run:      fun(ptr, *Project, *mach.base.diagnostic.DiagnosticStore) res[mach.compile.backend.LinkRead, mach.base.fail.Fail];
}
```

the link a build asks of its link stage: the artifact it writes and the action that writes it
from the stage's current objects. the stage decides whether it runs

| Field | Type | |
| :--- | :--- | :--- |
| `artifact` | `str` | the path the action writes, whose bytes the stage records |
| `ctx` | `ptr` | the build's state the action reads |
| `run` | `fun(ptr, *Project, *mach.base.diagnostic.DiagnosticStore) res[mach.compile.backend.LinkRead, mach.base.fail.Fail]` | writes `artifact`, reporting what the link tells of itself to the store it is given, answering what the link read |

## Functions

### own_names

```mach
pub fun own_names(a: *std.allocator.Allocator, te: *TargetEntry) err[std.allocator.Error]
```

give a configured entry its own copy of its declared target's extension and fact names, which
the manifest it was made from owns, so the entry holds none of the manifest's arrays. the
config gives them back with the entry. on a refused allocation the entry holds none

| Parameter | |
| :--- | :--- |
| `a` | allocates the copy |
| `te` | the entry |
| **returns** | ok, or the allocator's refusal |

### target_entry_of

```mach
pub fun target_entry_of(bu: *mach.manifest.plan.BuildUnit) TargetEntry
```

the target entry a selected build unit describes: the one place a TargetEntry is
built, so every field is carried wherever an entry is made

| Parameter | |
| :--- | :--- |
| `bu` | the build unit |
| **returns** | the entry, which borrows the manifest's arrays until `own_names` copies its names |

### closure_init

```mach
pub fun closure_init(alloc: *std.allocator.Allocator) Closure
```

a closure that holds no dependency

| Parameter | |
| :--- | :--- |
| `alloc` | owns what the closure comes to hold |
| **returns** | the empty closure |

### closure_dnit

```mach
pub fun closure_dnit(c: *Closure)
```

free every entry of a closure, leaving it empty

| Parameter | |
| :--- | :--- |
| `c` | closure to free, through its own allocator |

### kind_name

```mach
pub fun kind_name(p: *Project, k: Spelled) res[mach.base.intern.StrId, mach.base.fail.Fail]
```

the manifest's spelling of artifact kind `k`, interned: `bin` for an executable, else its output kind's

| Parameter | |
| :--- | :--- |
| `p` | the project, whose session interns the name |
| `k` | the kind |
| **returns** | the name, or the allocator's refusal |

### module_entry

```mach
pub fun module_entry(p: *Project, fqn: mach.base.intern.StrId, stable: mach.session.module.StableModuleId) ModuleEntry
```

the entry of a module nothing was read or built of yet

| Parameter | |
| :--- | :--- |
| `p` | the project, whose allocator the entry's lists use |
| `fqn` | the module's fully qualified name |
| `stable` | the id its query products are keyed by |
| **returns** | the entry, with no file read |

### record_dnit

```mach
pub fun record_dnit(p: *Project, r: *Record)
```

give back a record's bytes

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `r` | the record, left empty |

### unit_count

```mach
pub fun unit_count(p: *Project) u32
```

the units the build compiles its emitted modules in, one object each: one per module, or one for
them all where the family that compiles the build takes an artifact whole

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | the count, 0 when it emits no module |

### unit_module

```mach
pub fun unit_module(p: *Project, u: u32) *ModuleEntry
```

the module whose entry holds unit `u`'s object, mirl text and listing: the module itself, or for an
artifact taken whole the last module emitted, which no other emitted module imports

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `u` | the unit, below `unit_count` |
| **returns** | the module's entry |

### link_name_for

```mach
pub fun link_name_for(p: *Project, bare: mach.base.intern.StrId) res[mach.base.intern.StrId, mach.base.fail.Fail]
```

the name a C symbol `bare` takes in the target's objects: the prefix mink's
registry gives a C symbol of the target's format on its architecture, then `bare`

| Parameter | |
| :--- | :--- |
| `p` | the project, its target resolved |
| `bare` | the C symbol |
| **returns** | the name, or the failure |

### staged_dnit

```mach
pub fun staged_dnit(p: *Project, b: *Built)
```

drop what the object cache restored of one object, whose `object` is borrowed and stays

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `b` | the object, left as one the cache was not asked for |

### all_staged_dnit

```mach
pub fun all_staged_dnit(p: *Project)
```

drop what the object cache restored of every module's objects

| Parameter | |
| :--- | :--- |
| `p` | the project |

### built_dnit

```mach
pub fun built_dnit(p: *Project, b: *Built)
```

give back what the project holds of one object, leaving nothing built

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `b` | the object |

### recorded_dnit

```mach
pub fun recorded_dnit(m: *ModuleEntry)
```

give back the front end's warnings a module's record held

| Parameter | |
| :--- | :--- |
| `m` | the module |

### lower_scope_dnit

```mach
pub fun lower_scope_dnit(m: *ModuleEntry)
```

release the scope lowering bound a module's constants in

| Parameter | |
| :--- | :--- |
| `m` | the module |

### module_products_dnit

```mach
pub fun module_products_dnit(p: *Project, m: *ModuleEntry)
```

give back everything the build made of module `m`, leaving its entry as `module_entry` makes one but for its file and
what the load decided, which stay

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |

### remarks_dnit

```mach
pub fun remarks_dnit(p: *Project)
```

give back the remarks the project holds

| Parameter | |
| :--- | :--- |
| `p` | the project |

### dnit_project

```mach
pub fun dnit_project(p: *Project)
```

release a project and everything it owns. a nil project holds nothing

| Parameter | |
| :--- | :--- |
| `p` | the project, or nil |

### set_origin

```mach
pub fun set_origin(p: *Project, o: mach.base.diagnostic.Origin)
```

attribute what the project's phases report directly, outside a query, to the
phase now running: both the project's store and the session's

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `o` | the phase |

### init_project

```mach
pub fun init_project(p: *Project, s: *mach.session.Session)
```

make `p` an empty project of session `s`, resetting the session's diagnostics and presentation

| Parameter | |
| :--- | :--- |
| `p` | the project to initialize, which allocates in the session's build allocator |
| `s` | the session the project builds in |

### dep_entries_dnit

```mach
pub fun dep_entries_dnit(alloc: *std.allocator.Allocator, deps: *DepEntry, count: u32, capacity: usize)
```

release `count` dependency entries and their array of `capacity`. a nil array owns
nothing

| Parameter | |
| :--- | :--- |
| `alloc` | allocated them |
| `deps` | the entries, or nil |
| `count` | how many are filled |
| `capacity` | how many the array has room for |

### module_named

```mach
pub fun module_named(p: *Project, fqn: str) mach.session.module.ModuleId
```

the module loaded under `fqn`, nil when none is

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `fqn` | the module's fully qualified name |
| **returns** | its id, or MODULE_NIL |

### module_count

```mach
pub fun module_count(p: *Project) u32
```

the loaded module count, the next ModuleId to be issued

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | the count |

### module_at

```mach
pub fun module_at(p: *Project, mid: u32) *ModuleEntry
```

the entry behind a ModuleId the project has issued

the store is a handle.StableChunks: an entry is written once into a fixed
chunk and never moves, so the pointer stays valid until dnit_project however
many modules load after it. total: an id the project never issued stops the
compiler

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `mid` | the module's index |
| **returns** | its entry |

### link_entry_count

```mach
pub fun link_entry_count(p: *Project) u32
```

how many link entries the build unit's link reads: the cell's own, then those the dependency
closure exports to it

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | the count |

### link_entry_at

```mach
pub fun link_entry_at(p: *Project, i: u32) *mach.manifest.link.LinkRequirement
```

the `i`th link entry the build unit's link reads, in link_entry_count's order

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `i` | the entry's place, below `link_entry_count` |
| **returns** | the entry |

### link_entry_loading

```mach
pub fun link_entry_loading(p: *Project, lib: mach.base.intern.StrId) *mach.manifest.link.LinkRequirement
```

the link entry whose loader name is `lib` when no entry is keyed `lib`, nil otherwise. an entry
is named by its key, so a library named this way names a loader, which binds nothing

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `lib` | the loader name |
| **returns** | the entry, or nil |

### module_reserve

```mach
pub fun module_reserve(p: *Project) err[mach.base.fail.Fail]
```

make room for one more entry so the next module_append cannot fail

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | ok, or the allocator's refusal |

### module_append

```mach
pub fun module_append(p: *Project, m: ModuleEntry) mach.session.module.ModuleId
```

publish an entry under the next ModuleId into the slot module_reserve made.
total: a caller that reserved nothing first stops the compiler

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the entry |
| **returns** | the module's id |

### dep_count

```mach
pub fun dep_count(m: *ModuleEntry) u32
```

how many modules a loaded module imports

| Parameter | |
| :--- | :--- |
| `m` | the module |
| **returns** | the count |

### dep_at

```mach
pub fun dep_at(p: *Project, m: *ModuleEntry, i: u32) mach.session.module.ModuleId
```

the module a loaded module imports at `i`, as its load record names it

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| `i` | the import's place, below `dep_count` |
| **returns** | the imported module's id |

### module_by_file

```mach
pub fun module_by_file(p: *Project, fid: mach.base.source.FileId) opt[mach.session.module.ModuleId]
```

the loaded module a source file backs, by a scan of the module table: editor edits
arrive as file ids and the table is small beside the work a refresh saves

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `fid` | the file |
| **returns** | the module's id, or none when no loaded module reads that file |

