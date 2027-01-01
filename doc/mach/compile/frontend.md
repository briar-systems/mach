[mach](../README.md) / [compile](README.md) / **frontend**

# mach.compile.frontend

the front end's products: a module's parse, its resolution and the surface it exports, its
types and the typed surface importers read, each a kind declared here beside its computation.
a computation reads what it depends on through the query engine, and a host reads a product
through the readers here: inside an operation by acquiring it, between operations as this
project's operations last published it

Source: [`src/compile/frontend.mach`](../../../src/compile/frontend.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.project`](project.md), [`mach.front.ast`](../front/ast.md), [`mach.front.resolve`](../front/resolve.md), [`mach.front.sema.instance`](../front/sema/instance.md), [`mach.front.sema.module`](../front/sema/module.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.report.phase`](../report/phase.md), [`mach.session.module`](../session/module.md), [`mach.session.query`](../session/query.md), [`mach.session.stores`](../session/stores.md).

| Type | | |
| :--- | :--- | :--- |
| [`ParsedModule`](#parsedmodule) | `rec` | a parse product: the syntax tree it owns and how the parse stood |

| Functions | |
| :--- | :--- |
| [`owner_reads`](#owner_reads) | how a computation on the operation's thread reads products: each acquired in the open operation |
| [`parse`](#parse) | a module's parse in the open operation |
| [`resolution`](#resolution) | a module's resolution in the open operation |
| [`syntax`](#syntax) | a module's syntax tree: inside an operation the parse it acquires, which a computation reading it depends on, and between operations the one this project's operations last published |
| [`parsed`](#parsed) | a module's parse as this project's operations last published it |
| [`resolved`](#resolved) | a module's resolution as this project's operations last published it, nil when none did |
| [`typed`](#typed) | a module's types as this project's operations last published them, nil when none did |
| [`load_status`](#load_status) | the standing of the load walk alone, over every module it reached |
| [`module_status`](#module_status) | the standing of one module: its load's and that of each product this project's operations published for it |
| [`frontend_status`](#frontend_status) | the standing of the front end over every module |
| [`read_definition`](#read_definition) | a module's definition as far as a phase reads it, through the products of this operation |
| [`definition_read`](#definition_read) | a module's definition as `reads` reads it, up to its signature: one asked for typed comes without its typing and the scope its constants are read in |
| [`typed_definition_read`](#typed_definition_read) | a module's whole definition as `reads` reads it, off the operation's thread |
| [`acquire_sema`](#acquire_sema) | a module's sema product in the open operation, its field graph installed in the projection |
| [`kept_sema`](#kept_sema) | what a module's sema product keeps once its front-end products are given back: its status, refusal, interface and field graph, the graph installed in the projection |
| [`kept_sema_read`](#kept_sema_read) | the semantic product of module `mid` as `reads` reads it, its field graph installed in the type table of `s`, the stores the reader works |
| [`signature`](#signature) | a module's signature in the open operation |
| [`owner_source`](#owner_source) | how a computation on the operation's thread reads the modules it names |
| [`open_take`](#open_take) | the typing kept of module `m`, its caller's from here on, nil when none is |
| [`sema_fill`](#sema_fill) | the typing of a prepared SEMA put in it, which owns it from then on |
| [`surface_read`](#surface_read) | the typed surface of the module `owner` as `reads` reads it, its field graph installed in the type table of `s`, the stores the reader works: none for a module `read_surface` has none for |
| [`record_load_views`](#record_load_views) | set each module's load view from what the walk left it |
| [`instance_deps`](#instance_deps) | what typing the instance `item` reads besides its declaring module's definition: the surfaces of the modules its body names, read where it names them, and, acquired here, the surface of every module declaring a type its arguments or pack name, whose fields the body may reach with no name for them |
| [`begin_query_phase`](#begin_query_phase) | open a query operation over the project: the build context must be as it was frozen, and the type projections the last operation installed are reset |
| [`refresh_diagnostics`](#refresh_diagnostics) | the session's store is rebuilt from the project's and the query presentation's, dropping the warnings a declaration's `#[expect]` acknowledges and the ones their owner's governance hides or silences, then reporting each judged expectation nothing fulfilled |
| [`products_dnit`](#products_dnit) | give back a lowered module's front-end products, which nothing the build runs after its lowering reads: its syntax tree, its resolution, its signature, its lowering scope and what its typing holds beyond the interface its importers' lowerings read |
| [`finish_query_phase`](#finish_query_phase) | close a query operation over the project and show it: end it, hold its failure where the session presents it, collect the diagnostics of every product the roots reach into the session's presentation and refresh the session's store from it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `PARSE` | `mach.session.query.Kind` | `query.Kind{...}` | a file's parse: the syntax tree and how the parse stood, keyed by the file |
| `LOAD_VIEW` | `mach.session.query.Kind` | `query.Kind{...}` | the digest of what the load walk decided for a module, keyed by its stable id |
| `MODULE_NUMBER` | `mach.session.query.Kind` | `query.Kind{...}` | the module id this build numbers a module with, keyed by its stable id |
| `RESOLVE` | `mach.session.query.Kind` | `query.Kind{...}` | a module's resolution, keyed by its stable id |
| `EXPORTS` | `mach.session.query.Kind` | `query.Kind{...}` | what a module's resolution exports to an importer, keyed by its stable id |
| `SIGNATURE` | `mach.session.query.Kind` | `query.Kind{...}` | a module's declarations typed, which is all its importers read before its bodies are, keyed by its stable id |
| `SEMA` | `mach.session.query.Kind` | `query.Kind{...}` | a module's types, keyed by its stable id |
| `TYPED_EXPORTS` | `mach.session.query.Kind` | `query.Kind{...}` | the typed surface a module exports to its importers, shared by every one, keyed by its stable id |

## Types

### ParsedModule

```mach
pub rec ParsedModule {
    a:      *mach.front.ast.Ast;
    status: mach.report.phase.PhaseStatus;
}
```

a parse product: the syntax tree it owns and how the parse stood

## Functions

### owner_reads

```mach
pub fun owner_reads(p: *mach.compile.project.Project) mach.session.query.Reads
```

how a computation on the operation's thread reads products: each acquired in the open operation

| Parameter | |
| :--- | :--- |
| `p` | the project, which outlives the reads |
| **returns** | the reads |

### parse

```mach
pub fun parse(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) res[ParsedModule, mach.base.fail.Fail]
```

a module's parse in the open operation

### resolution

```mach
pub fun resolution(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) res[*mach.front.resolve.ResolveResult, mach.base.fail.Fail]
```

a module's resolution in the open operation

### syntax

```mach
pub fun syntax(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) *mach.front.ast.Ast
```

a module's syntax tree: inside an operation the parse it acquires, which a computation reading
it depends on, and between operations the one this project's operations last published. nil
when the module has none, and inside an operation when the parse could not be acquired: the
operation keeps that failure and ends with it, so nothing built on the nil is published

### parsed

```mach
pub fun parsed(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) opt[ParsedModule]
```

a module's parse as this project's operations last published it

### resolved

```mach
pub fun resolved(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) *mach.front.resolve.ResolveResult
```

a module's resolution as this project's operations last published it, nil when none did

### typed

```mach
pub fun typed(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) *mach.front.sema.product.SemaResult
```

a module's types as this project's operations last published them, nil when none did

### load_status

```mach
pub fun load_status(p: *mach.compile.project.Project) mach.report.phase.PhaseStatus
```

the standing of the load walk alone, over every module it reached

### module_status

```mach
pub fun module_status(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) mach.report.phase.PhaseStatus
```

the standing of one module: its load's and that of each product this project's operations
published for it

### frontend_status

```mach
pub fun frontend_status(p: *mach.compile.project.Project) mach.report.phase.PhaseStatus
```

the standing of the front end over every module

### read_definition

```mach
pub fun read_definition(raw: ptr, mid: mach.session.module.ModuleId, phase: mach.front.sema.product.DefinitionPhase) res[mach.front.sema.product.Definition, mach.base.fail.Fail]
```

a module's definition as far as a phase reads it, through the products of this operation

### definition_read

```mach
pub fun definition_read(p: *mach.compile.project.Project, s: *mach.session.stores.Stores, reads: *mach.session.query.Reads, mid: mach.session.module.ModuleId,
    phase: mach.front.sema.product.DefinitionPhase) res[mach.front.sema.product.Definition, mach.base.fail.Fail]
```

a module's definition as `reads` reads it, up to its signature: one asked for typed comes without
its typing and the scope its constants are read in

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `s` | the stores the reader works |
| `reads` | reads the products |
| `mid` | the module |
| `phase` | how far it is read |
| **returns** | the definition, which the products own, or the failure of a read |

### typed_definition_read

```mach
pub fun typed_definition_read(p: *mach.compile.project.Project, s: *mach.session.stores.Stores, reads: *mach.session.query.Reads, mid: mach.session.module.ModuleId) res[mach.front.sema.product.Definition, mach.base.fail.Fail]
```

a module's whole definition as `reads` reads it, off the operation's thread. the owner read it typed in
this operation already, which brought the scope its constants are read in up to date

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `s` | the stores the reader works |
| `reads` | reads the products |
| `mid` | the module |
| **returns** | the definition, which the products own, or the failure of a read |

### acquire_sema

```mach
pub fun acquire_sema(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId) res[*mach.front.sema.product.SemaResult, mach.base.fail.Fail]
```

a module's sema product in the open operation, its field graph installed in the projection.
once the module's front-end products are given back (products_dnit) only kept_sema reads it

### kept_sema

```mach
pub fun kept_sema(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId) res[*mach.front.sema.product.SemaResult, mach.base.fail.Fail]
```

what a module's sema product keeps once its front-end products are given back: its status,
refusal, interface and field graph, the graph installed in the projection. the rest of it is
acquire_sema's

### kept_sema_read

```mach
pub fun kept_sema_read(p: *mach.compile.project.Project, s: *mach.session.stores.Stores, reads: *mach.session.query.Reads, mid: mach.session.module.ModuleId) res[*mach.front.sema.product.SemaResult, mach.base.fail.Fail]
```

the semantic product of module `mid` as `reads` reads it, its field graph installed in the type table of
`s`, the stores the reader works

### signature

```mach
pub fun signature(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId) res[*mach.front.sema.product.Signature, mach.base.fail.Fail]
```

a module's signature in the open operation

### owner_source

```mach
pub fun owner_source(p: *mach.compile.project.Project) mach.front.sema.product.Source
```

how a computation on the operation's thread reads the modules it names

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | reads through the products of the open operation |

### open_take

```mach
pub fun open_take(m: *mach.compile.project.ModuleEntry) *mach.front.sema.module.Open
```

the typing kept of module `m`, its caller's from here on, nil when none is

### sema_fill

```mach
pub fun sema_fill(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry, prepared: mach.session.query.PreparedQuery, result: *mach.front.sema.product.SemaResult) err[mach.base.fail.Fail]
```

the typing of a prepared SEMA put in it, which owns it from then on

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| `prepared` | its SEMA, prepared and not yet completed |
| `result` | its typing, as its bodies gave it. moved out of on success alone |
| **returns** | ok, or the failure to read its parse or to hold the typing |

### surface_read

```mach
pub fun surface_read(p: *mach.compile.project.Project, s: *mach.session.stores.Stores, reads: *mach.session.query.Reads, owner: mach.session.module.StableModuleId) res[opt[*mach.front.sema.product.ModuleSema], mach.base.fail.Fail]
```

the typed surface of the module `owner` as `reads` reads it, its field graph installed in the type
table of `s`, the stores the reader works: none for a module `read_surface` has none for

### record_load_views

```mach
pub fun record_load_views(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

set each module's load view from what the walk left it. an unchanged view is no change

### instance_deps

```mach
pub fun instance_deps(p: *mach.compile.project.Project, s: *mach.session.stores.Stores, from: mach.front.sema.product.Source, item: *mach.front.sema.instance.Instance) res[mach.front.sema.product.SemaDeps, mach.base.fail.Fail]
```

what typing the instance `item` reads besides its declaring module's definition: the surfaces of the
modules its body names, read where it names them, and, acquired here, the surface of every module
declaring a type its arguments or pack name, whose fields the body may reach with no name for them

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `s` | the stores the typing works, whose allocator lists what it reads |
| `from` | how the typing reads other modules |
| `item` | the instance |
| **returns** | the readers, released with `mach.front.sema.product.deps_dnit`, or the failure of a read |

### begin_query_phase

```mach
pub fun begin_query_phase(p: *mach.compile.project.Project) res[mach.session.query.Operation, mach.base.fail.Fail]
```

open a query operation over the project: the build context must be as it was frozen, and the
type projections the last operation installed are reset

### refresh_diagnostics

```mach
pub fun refresh_diagnostics(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

the session's store is rebuilt from the project's and the query presentation's,
dropping the warnings a declaration's `#[expect]` acknowledges and the ones their
owner's governance hides or silences, then reporting each judged expectation nothing
fulfilled. a warning replayed from the cache passes through here as a fresh one does

### products_dnit

```mach
pub fun products_dnit(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId) err[mach.base.fail.Fail]
```

give back a lowered module's front-end products, which nothing the build runs after its
lowering reads: its syntax tree, its resolution, its signature, its lowering scope and what its
typing holds beyond the interface its importers' lowerings read. its expectations are collected first and
held, so a later refresh judges them as it would have. called inside the operation that
lowered it, once its own products and every reader of them are done. a later read of any of
them refuses: the syntax, resolution and signature in the query engine, the typing in acquire_sema

### finish_query_phase

```mach
pub fun finish_query_phase(p: *mach.compile.project.Project, operation: mach.session.query.Operation,
    roots: *mach.session.query.QueryKey, count: usize,
    result: err[mach.base.fail.Fail]) err[mach.base.fail.Fail]
```

close a query operation over the project and show it: end it, hold its failure where the
session presents it, collect the diagnostics of every product the roots reach into the
session's presentation and refresh the session's store from it

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `operation` | the operation begin_query_phase opened |
| `roots` | the products whose diagnostics the phase presents |
| `count` | how many roots |
| `result` | the phase's own result. an operation failure that is a message displaces it. given back unless it is ok and the refresh fails |

