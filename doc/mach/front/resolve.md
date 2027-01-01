[mach](../README.md) / [front](README.md) / **resolve**

# mach.front.resolve

name resolution: every name a module spells bound to the symbol it means

a module resolves in a scope over its load, reading the load's constants, gate decisions and
import bindings and the public surface of each module it imports. it gives each expression,
type node and declaration its symbol, records how each ambiguous bracket and literal head reads
(`mach.front.ast.interpretation`), binds the `{name}` substitutions of asm blocks, and builds
what the module exports to its importers. it reports a name that resolves to nothing and a
symbol import nothing uses.

Source: [`src/front/resolve.mach`](../../../src/front/resolve.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.arms`](arms.md), [`mach.front.ast`](ast.md), [`mach.front.ast.expr`](ast/expr.md), [`mach.front.ast.id`](ast/id.md), [`mach.front.ast.interpretation`](ast/interpretation.md), [`mach.front.ast.type`](ast/type.md), [`mach.front.comptime.capability`](comptime/capability.md), [`mach.front.comptime.scope`](comptime/scope.md), [`mach.front.comptime.value`](comptime/value.md), [`mach.front.load`](load.md), [`mach.front.omitted`](omitted.md), [`mach.front.refusal`](refusal.md), [`mach.report.phase`](../report/phase.md), [`mach.session.module`](../session/module.md), [`mach.session.stores`](../session/stores.md), [`mach.type`](../type.md), [`mach.type.deprecation`](../type/deprecation.md).

| Type | | |
| :--- | :--- | :--- |
| [`SymbolId`](#symbolid) | `def` | a symbol's slot in the resolve context's symbol table |
| [`SymKind`](#symkind) | `def` | what a symbol names |
| [`TypeFrame`](#typeframe) | `def` | how a type node reads what only a frame settles, a set of `TYPE_FRAME_*` |
| [`Symbol`](#symbol) | `rec` | one binding a module's resolution knows: declared here, imported, or built in |
| [`PublicSymbol`](#publicsymbol) | `rec` | one symbol a module exports, as an importer reads it |
| [`ModuleExports`](#moduleexports) | `rec` | what a module exports to an importer, every module it names by stable id |
| [`ExportConstant`](#exportconstant) | `rec` | a constant an importer reads, whose per-tuple gate is the published declaration's, not this record's |
| [`ParsedDefinition`](#parseddefinition) | `rec` | a parsed module as a definition reads it |
| [`ResolveDeps`](#resolvedeps) | `rec` | what a module's resolve reads of the modules it imports |
| [`Alternate`](#alternate) | `rec` | one binding a name may have where a `$if` arm that is not decided yet binds it |
| [`Alternates`](#alternates) | `rec` | the bindings one name may have: a run of `Conditional.alternates`, tried in order, the first whose arm is taken being the name's and the last standing in no arm |
| [`Redeclared`](#redeclared) | `rec` | a local that repeats a name its block already has, which is a duplicate only where the arms both stand in are taken |
| [`Conditional`](#conditional) | `rec` | what the `$if` arms name resolution cannot decide leave open, read with the frame that decides them (see mach.front.sema.binding) |
| [`ResolveResult`](#resolveresult) | `rec` | what resolving one module produced, owned by the result and released with result_dnit |
| [`AsmBind`](#asmbind) | `rec` | one `{name}` of an asm block and the local it binds |
| [`Exporters`](#exporters) | `rec` | the modules an importer's resolution reads: how many are loaded, with ids below that count, what each one exports, and the path it is imported by |

| Functions | |
| :--- | :--- |
| [`symbol_id`](#symbol_id) | the symbol id of slot `index` |
| [`symbol_index`](#symbol_index) | the slot symbol id `id` names |
| [`symbol_same`](#symbol_same) | whether two symbol ids are the same id |
| [`symbol_is_sentinel`](#symbol_is_sentinel) | whether an id is one of the sentinels, which name no symbol |
| [`symbol_is_nil`](#symbol_is_nil) | whether `id` is SYMBOL_NIL, a name bound to nothing |
| [`symbol_is_rejected`](#symbol_is_rejected) | whether `id` marks a name resolution visited and rejected |
| [`symbol_deferred`](#symbol_deferred) | whether `sid` marks a name left for sema to report, in value or type position |
| [`expr_alternates`](#expr_alternates) | the bindings expression `eid` may name, `len` 0 when it has the one `expr_resolved` holds |
| [`type_alternates`](#type_alternates) | the bindings type node `tid` may name, `len` 0 when it has the one `type_resolved` holds |
| [`expr_may_name`](#expr_may_name) | whether expression `eid` names `target` in some typing of it |
| [`type_may_name`](#type_may_name) | whether type node `tid` names `target` in some typing of it |
| [`expr_declared`](#expr_declared) | the symbol expression `eid` names past every binding a `$if` arm may give it: the only one of its bindings that can be a declaration of a module, since an arm binds locals alone |
| [`type_declared`](#type_declared) | the symbol type node `tid` names past every binding a `$if` arm may give it, as `expr_declared` answers for an expression |
| [`param_symbol`](#param_symbol) | the symbol of parameter `slot` of function `decl`, SYMBOL_NIL when it has none |
| [`own_nominal`](#own_nominal) | the symbol of the record, union or tag of `kind` the module defines under `canon`: SYMBOL_NIL when it defines none, SYMBOL_AMBIGUOUS when more than one declaration does |
| [`own_declared`](#own_declared) | the symbol of `kind` the module declares at module scope under `canon`, the last of them: SYMBOL_NIL when it declares none, SYMBOL_AMBIGUOUS when more than one declaration does |
| [`stable_of_module`](#stable_of_module) | the stable id of module `mid`, nil for a nil module or one with no name |
| [`type_owner`](#type_owner) | the owner the types module `mid` declares in `file` carry |
| [`origin_of`](#origin_of) | the module a symbol is defined in, as the current operation numbers it |
| [`foreign_to`](#foreign_to) | whether `sym` names a binding a module other than the one `own` names declares: an import, or a `fwd` of one, which carries the kind the binding is declared with there as its own |
| [`use_target`](#use_target) | the module a `use` symbol names, as the current operation numbers it |
| [`use_stable`](#use_stable) | the stable id of the module a `use` symbol names, nil for any other symbol |
| [`result_exports`](#result_exports) | what a finished resolution of module `stable` exports to an importer, under no path: `exports_copy` gives each importer its own |
| [`exports_copy`](#exports_copy) | an importer's own copy of `from`, under the importer's path for it |
| [`exports_dnit`](#exports_dnit) | release what an exports record owns |
| [`deps_of`](#deps_of) | the exports module `m` of loader `l` reads: each loaded module it imports and every module a reached one re-exports, each once, allocated from `alloc` and released with deps_dnit |
| [`deps_dnit`](#deps_dnit) | release what deps_of allocated |
| [`result_dnit`](#result_dnit) | release a resolution |
| [`result_copy`](#result_copy) | an owned copy of `r` from `alloc`, every entry at the id it has in `r` |
| [`resolve`](#resolve) | resolve a module's names in a scope over the load's, `load`, whose constants and gate decisions resolve reads and never writes |
| [`attributes_deprecation`](#attributes_deprecation) | the message is the string the argument evaluates to |
| [`declaration_testing`](#declaration_testing) | whether a declaration carries `#[testing]`, which confines every reference to it to test code |
| [`testing_regions`](#testing_regions) | the source ranges only tests run: the test bodies and the `#[testing]` declarations of `decls` |
| [`in_testing_region`](#in_testing_region) | whether a source offset lies inside one of the ranges `testing_regions` listed |
| [`asm_constant`](#asm_constant) | whether `sym` may name a compile-time constant an asm block binds: a module `val` or a comptime parameter, whose value lowering reads |
| [`asm_names`](#asm_names) | whether the asm block `sid` may bind the local `sym` |
| [`symbol_is_runtime`](#symbol_is_runtime) | whether `sym` is a runtime binding: a local `val` or `var` or a parameter, none of them comptime |
| [`symbol_is_instance_bound`](#symbol_is_instance_bound) | a comptime parameter or a variadic pack, whose value or count each instance of its function binds |
| [`symbol_is_comptime_local`](#symbol_is_comptime_local) | a comptime parameter or `$each` loop variable, whose value a frame binds by name |
| [`symbol_name_kind`](#symbol_name_kind) | what a comptime evaluation reads a name resolved to `sym` as |
| [`expression`](#expression) | expression `eid` of `a` as name resolution read it |
| [`type_node`](#type_node) | the type node `tid` of `a`, whose text is `source`, as name resolution read it: a literal head it split names the type by its path's prefix and the case by the last segment |
| [`unknown_catalog`](#unknown_catalog) | the internal failure naming a member its catalog lacks |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `SYMBOL_NIL` | `SymbolId` | `0xFFFFFFFF` | no symbol |
| `SYMBOL_DEFERRED_TYPE` | `SymbolId` | `0xFFFFFFFC` | the same, in type position |
| `SYM_FUN` | `SymKind` | `0` | a function |
| `SYM_REC` | `SymKind` | `1` | a record type |
| `SYM_DEF` | `SymKind` | `2` | an alias |
| `SYM_VAL` | `SymKind` | `3` | a `val` |
| `SYM_VAR` | `SymKind` | `4` | a `var` |
| `SYM_PARAM` | `SymKind` | `5` | a value parameter |
| `SYM_GENERIC` | `SymKind` | `6` | a type parameter |
| `SYM_USE` | `SymKind` | `7` | a module |
| `SYM_IMPORTED` | `SymKind` | `8` | a definition of another module |
| `SYM_UNI` | `SymKind` | `10` | a union type |
| `SYM_PRIM` | `SymKind` | `11` | a primitive type |
| `SYM_VECTOR` | `SymKind` | `12` | a vector type |
| `SYM_TAG` | `SymKind` | `13` | a tag type |
| `SYM_FLAG_PUB` | `u8` | `1` | the symbol is exported, so it joins the module's public surface |
| `SYM_FLAG_COMPTIME` | `u8` | `2` | the name is bound to a compile-time value: a `$` parameter or a `$each` variable |
| `SYM_FLAG_MODULE` | `u8` | `4` | the name is declared at module scope |
| `SYM_FLAG_STORED` | `u8` | `8` | something stores to the local or parameter, takes its address or names it in an asm block, so it has storage of its own |
| `SYM_FLAG_REACHED` | `u8` | `16` | the address of something reached from the local or parameter by name, a field or an element, is taken, or an asm block names it |
| `SYM_FLAG_WRITTEN` | `u8` | `32` | an assignment writes a field or element reached from the local or parameter by name, so what it holds changes in part where nothing stores to it whole |
| `SYM_FLAG_VALUE_SIZED` | `u8` | `64` | a function whose body spells a type one of its comptime parameters, its pack's count or the layout of one of its type parameters sizes, so each instance types the body afresh |
| `SYM_FLAG_PACK` | `u8` | `128` | a variadic pack parameter |
| `TYPE_FRAME_NONE` | `TypeFrame` | `0` | reads none |
| `TYPE_FRAME_BODY` | `TypeFrame` | `1` | resolved in each frame that binds what it reads |
| `TYPE_FRAME_REFUSED` | `TypeFrame` | `2` | refused in a signature |
| `TYPE_FRAME_ARMS` | `TypeFrame` | `4` | resolved in each frame, the template's too, as the body is walked |
| `SYMBOL_AMBIGUOUS` | `SymbolId` | `0xFFFFFFFD` | a nominal the module defines named by more than one declaration |
| `ASM_NO_LOCAL` | `str` | `"' in inline asm names no local, parameter or constant in scope"` | what follows the name in the report of a `{name}` that names nothing an asm block can bind |

## Types

### SymbolId

```mach
pub def SymbolId: u32
```

a symbol's slot in the resolve context's symbol table

### SymKind

```mach
pub def SymKind: u8
```

what a symbol names

### TypeFrame

```mach
pub def TypeFrame: u8
```

how a type node reads what only a frame settles, a set of `TYPE_FRAME_*`. a comptime parameter, a
`$each` loop variable or a type parameter that sizes an array is read in a body, where each frame
that binds them resolves the node afresh, or in a signature, where it is refused. what a name an
undecided `$if` arm may bind stands for is settled in each frame by the walk of its body

### Symbol

```mach
pub rec Symbol {
    kind:                SymKind;
    definition_kind:     SymKind;
    definition_file:     mach.base.source.FileId;
    generic_arity:       u32;
    has_comptime_params: bool;
    has_pack_param:      bool;
    deprecation:         mach.type.deprecation.Deprecation;
    testing:             bool;
    flags:               u8;
    name:                mach.base.intern.StrId;
    canon:               mach.base.intern.StrId;
    decl:                mach.front.ast.id.DeclId;
    # a `use` symbol's slot is the stable id of the module it names
    slot: u32;
    # the module the symbol is defined in. a result outlives the operation that numbered the
    # modules, so it names modules by stable id and a reader numbers them through origin_of
    origin: mach.session.module.StableModuleId;
}
```

one binding a module's resolution knows: declared here, imported, or built in

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `SymKind` | what the binding is here, SYM_IMPORTED for an imported symbol |
| `definition_kind` | `SymKind` | the kind it is declared with where it is defined |
| `definition_file` | `mach.base.source.FileId` | the file it is defined in, nil when none is known |
| `generic_arity` | `u32` | how many type parameters its declaration takes |
| `has_comptime_params` | `bool` | whether its function declares a comptime parameter |
| `has_pack_param` | `bool` | whether its function declares a variadic pack parameter |
| `deprecation` | `mach.type.deprecation.Deprecation` | the `#[deprecated]` notice on its declaration or on the import binding it |
| `testing` | `bool` | whether its declaration or the import binding it carries `#[testing]` |
| `flags` | `u8` | SYM_FLAG_* bits |
| `name` | `mach.base.intern.StrId` | the name it is declared under here. an imported symbol has the name its module exports it under, and the name a `use` binds it to is its scope's |
| `canon` | `mach.base.intern.StrId` | the name it is declared under where it is defined |
| `decl` | `mach.front.ast.id.DeclId` | its declaration in this module's syntax, nil for one declared elsewhere |

### PublicSymbol

```mach
pub rec PublicSymbol {
    kind:                SymKind;
    name:                mach.base.intern.StrId;
    canon:               mach.base.intern.StrId;
    file:                mach.base.source.FileId;
    generic_arity:       u32;
    has_comptime_params: bool;
    has_pack_param:      bool;
    deprecation:         mach.type.deprecation.Deprecation;
    testing:             bool;
    # a `use` symbol's slot is the stable id of the module it names
    slot:   u32;
    origin: mach.session.module.StableModuleId;
}
```

one symbol a module exports, as an importer reads it

| Field | Type | |
| :--- | :--- | :--- |
| `kind` | `SymKind` | the kind it is declared with where it is defined |
| `name` | `mach.base.intern.StrId` | the name it is exported under |
| `canon` | `mach.base.intern.StrId` | the name it is declared under where it is defined |
| `file` | `mach.base.source.FileId` | the file it is defined in |
| `generic_arity` | `u32` | how many type parameters its declaration takes |
| `has_comptime_params` | `bool` | whether its function declares a comptime parameter |
| `has_pack_param` | `bool` | whether its function declares a variadic pack parameter |
| `deprecation` | `mach.type.deprecation.Deprecation` | the `#[deprecated]` notice it carries |
| `testing` | `bool` | whether it carries `#[testing]` |
| `origin` | `mach.session.module.StableModuleId` | the module it is defined in |

### ModuleExports

```mach
pub rec ModuleExports {
    path:    mach.base.intern.StrId;
    module:  mach.session.module.StableModuleId;
    symbols: *PublicSymbol;
    count:   u32;
    # `(name << 32) | index` of each symbol, ascending, which find_export searches
    by_name: *u64;
    # the module is refused, by its own `$error` or an import's: an importer is not analysed
    refused: bool;
    # the names its module-scope `$if` branches declare that the build does not select
    omitted:       *mach.front.omitted.Omitted;
    omitted_count: u32;
}
```

what a module exports to an importer, every module it names by stable id

### ExportConstant

```mach
pub rec ExportConstant {
    name:    mach.base.intern.StrId;
    present: bool;
    value:   mach.front.comptime.value.CTValue;
}
```

a constant an importer reads, whose per-tuple gate is the published declaration's, not this record's

### ParsedDefinition

```mach
pub rec ParsedDefinition {
    a:           *mach.front.ast.Ast;
    status:      mach.report.phase.PhaseStatus;
    owner:       mach.type.TypeOwner;
    incarnation: u64;
}
```

a parsed module as a definition reads it

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*mach.front.ast.Ast` | its syntax |
| `status` | `mach.report.phase.PhaseStatus` | how its parse ended |
| `owner` | `mach.type.TypeOwner` | the module and file that own the types it declares |
| `incarnation` | `u64` | the incarnation of the syntax, as `a` records it |

### ResolveDeps

```mach
pub rec ResolveDeps {
    entries:       *ModuleExports;
    count:         u32;
    bindings:      *mach.front.load.Binding;
    binding_count: u32;
}
```

what a module's resolve reads of the modules it imports

| Field | Type | |
| :--- | :--- | :--- |
| `entries` | `*ModuleExports` | the public surface of each module it may name |
| `bindings` | `*mach.front.load.Binding` | the load's record of each of its import declarations, which resolve binds from rather than reading their paths. a declaration with none is bound by its path |
| `binding_count` | `u32` | how many records `bindings` holds |

### Alternate

```mach
pub rec Alternate {
    arm:    mach.front.arms.ArmId;
    symbol: SymbolId;
}
```

one binding a name may have where a `$if` arm that is not decided yet binds it

| Field | Type | |
| :--- | :--- | :--- |
| `arm` | `mach.front.arms.ArmId` | the arm the binding stands in, ARM_NIL for the one the name has when no arm binds it |
| `symbol` | `SymbolId` | what the name means under it: a symbol, SYMBOL_NIL where it names none, as a field does, or a deferred sentinel where nothing binds the name |

### Alternates

```mach
pub rec Alternates {
    start: u32;
    len:   u32;
}
```

the bindings one name may have: a run of `Conditional.alternates`, tried in order, the first
whose arm is taken being the name's and the last standing in no arm

| Field | Type | |
| :--- | :--- | :--- |
| `start` | `u32` | the first of them |
| `len` | `u32` | how many, 0 for a name with one binding |

### Redeclared

```mach
pub rec Redeclared {
    decl:  mach.front.ast.id.DeclId;
    prior: SymbolId;
    arm:   mach.front.arms.ArmId;
}
```

a local that repeats a name its block already has, which is a duplicate only where the arms
both stand in are taken

| Field | Type | |
| :--- | :--- | :--- |
| `decl` | `mach.front.ast.id.DeclId` | the repeating declaration |
| `prior` | `SymbolId` | the symbol that has the name |
| `arm` | `mach.front.arms.ArmId` | the arm `prior` stands in, ARM_NIL for none |

### Conditional

```mach
pub rec Conditional {
    arms:       std.collections.vector.Vector[mach.front.arms.Arm];
    alternates: std.collections.vector.Vector[Alternate];
    exprs:      std.collections.map.Map[u32, Alternates];
    types:      std.collections.map.Map[u32, Alternates];
    redeclared: std.collections.vector.Vector[Redeclared];
}
```

what the `$if` arms name resolution cannot decide leave open, read with the frame that decides
them (see mach.front.sema.binding)

| Field | Type | |
| :--- | :--- | :--- |
| `arms` | `std.collections.vector.Vector[mach.front.arms.Arm]` | every arm bound without knowing whether it is taken |
| `alternates` | `std.collections.vector.Vector[Alternate]` | the bindings of each name that has several |
| `exprs` | `std.collections.map.Map[u32, Alternates]` | where an expression's are, by expression index |
| `types` | `std.collections.map.Map[u32, Alternates]` | where a type node's are, by type node index |
| `redeclared` | `std.collections.vector.Vector[Redeclared]` | the locals that repeat a name, by the order they are declared in |

### ResolveResult

```mach
pub rec ResolveResult {
    status:        mach.report.phase.PhaseStatus;
    alloc:         *std.allocator.Allocator;
    symbols:       *Symbol;
    symbol_count:  u32;
    pub_count:     u32;
    expr_resolved: *SymbolId;
    type_resolved: *SymbolId;
    decl_symbol:   *SymbolId;
    expr_count:    u32;
    type_count:    u32;
    decl_count:    u32;

    param_index: std.collections.map.Map[u64, SymbolId];
    # the record, union and tag symbols the module defines, by nominal_key (see own_nominal)
    nominals: std.collections.map.Map[u64, SymbolId];
    # every symbol the module declares at module scope, by nominal_key (see own_declared)
    declared: std.collections.map.Map[u64, SymbolId];

    public_constants:      *ExportConstant;
    public_constant_count: u32;

    # the constants resolve bound and the gates it decided, over the load's
    constants: mach.front.comptime.scope.Bindings;

    expr_choices:       *mach.front.ast.interpretation.Choice;
    expr_choices_count: usize;
    # how each literal head's path reads, `type_count` of them: as written, or as a type and the
    # tag case its last segment selects
    type_heads: *mach.front.ast.interpretation.Head;
    # how each type node reads a comptime local, `type_count` of them
    type_frames: *TypeFrame;

    # the local each `{name}` of an asm block binds
    asm_binds:   std.collections.vector.Vector[AsmBind];
    conditional: Conditional;
    # the names the module's module-scope `$if` branches declare that the build does not select,
    # in declaration order, which a failed lookup of one reports
    omitted: std.collections.vector.Vector[mach.front.omitted.Omitted];

    # why the module is refused, if it is: then nothing else of it was resolved
    refusal: mach.front.refusal.Refusal;
    # the module's syntax parsed without an error, so its module-scope `$error`s are evaluated
    syntax_clean: bool;
}
```

what resolving one module produced, owned by the result and released with result_dnit

| Field | Type | |
| :--- | :--- | :--- |
| `status` | `mach.report.phase.PhaseStatus` | whether resolution accepted the module, rejected it or failed internally |
| `alloc` | `*std.allocator.Allocator` | owns every table here |
| `symbols` | `*Symbol` | every symbol, the `pub_count` exported ones first, `symbol_count` in all |
| `expr_resolved` | `*SymbolId` | the symbol each expression names, `expr_count` of them, nil or a sentinel for none. of one with alternates, the first of them |
| `type_resolved` | `*SymbolId` | the symbol each type node names, `type_count` of them |
| `decl_symbol` | `*SymbolId` | the symbol each declaration binds, `decl_count` of them |
| `param_index` | `std.collections.map.Map[u64, SymbolId]` | each parameter's symbol, by declaration index in the high 32 bits and slot in the low |
| `public_constants` | `*ExportConstant` | each exported module `val` and its value when it has one, `public_constant_count` of them |
| `expr_choices` | `*mach.front.ast.interpretation.Choice` | how each expression reads, `expr_choices_count` of them |
| `conditional` | `Conditional` | the bindings `$if` arms not decided yet leave open |

### AsmBind

```mach
pub rec AsmBind {
    stmt:   mach.front.ast.id.StmtId;
    name:   mach.base.intern.StrId;
    symbol: SymbolId;
    arm:    mach.front.arms.ArmId;
}
```

one `{name}` of an asm block and the local it binds. a name that a `$if` arm not decided yet may
bind has one of these for each binding it may have, in the order they are tried

| Field | Type | |
| :--- | :--- | :--- |
| `stmt` | `mach.front.ast.id.StmtId` | the asm block |
| `name` | `mach.base.intern.StrId` | the name |
| `symbol` | `SymbolId` | the local or constant, SYMBOL_DEFERRED_NAME where the name has none |
| `arm` | `mach.front.arms.ArmId` | the arm the binding stands in, ARM_NIL for none |

### Exporters

```mach
pub rec Exporters {
    ctx:     ptr;
    count:   u32;
    exports: fun(ptr, mach.session.module.ModuleId, *std.allocator.Allocator) res[ModuleExports, mach.base.fail.Fail];
}
```

the modules an importer's resolution reads: how many are loaded, with ids below that count,
what each one exports, and the path it is imported by

| Field | Type | |
| :--- | :--- | :--- |
| `exports` | `fun(ptr, mach.session.module.ModuleId, *std.allocator.Allocator) res[ModuleExports, mach.base.fail.Fail]` | what a module exports to an importer, its symbols allocated from the allocator given. reading it is what makes the importer's resolution depend on the exporter's surface |

## Functions

### symbol_id

```mach
pub fun symbol_id(index: u32) SymbolId
```

the symbol id of slot `index`

### symbol_index

```mach
pub fun symbol_index(id: SymbolId) u32
```

the slot symbol id `id` names

### symbol_same

```mach
pub fun symbol_same(left: SymbolId, right: SymbolId) bool
```

whether two symbol ids are the same id

### symbol_is_sentinel

```mach
pub fun symbol_is_sentinel(id: SymbolId) bool
```

whether an id is one of the sentinels, which name no symbol

### symbol_is_nil

```mach
pub fun symbol_is_nil(id: SymbolId) bool
```

whether `id` is SYMBOL_NIL, a name bound to nothing

### symbol_is_rejected

```mach
pub fun symbol_is_rejected(id: SymbolId) bool
```

whether `id` marks a name resolution visited and rejected

### symbol_deferred

```mach
pub fun symbol_deferred(sid: SymbolId) bool
```

whether `sid` marks a name left for sema to report, in value or type position

### expr_alternates

```mach
pub fun expr_alternates(r: *ResolveResult, eid: mach.front.ast.id.ExprId) Alternates
```

the bindings expression `eid` may name, `len` 0 when it has the one `expr_resolved` holds

### type_alternates

```mach
pub fun type_alternates(r: *ResolveResult, tid: mach.front.ast.id.TypeId) Alternates
```

the bindings type node `tid` may name, `len` 0 when it has the one `type_resolved` holds

### expr_may_name

```mach
pub fun expr_may_name(r: *ResolveResult, eid: mach.front.ast.id.ExprId, target: SymbolId) bool
```

whether expression `eid` names `target` in some typing of it

### type_may_name

```mach
pub fun type_may_name(r: *ResolveResult, tid: mach.front.ast.id.TypeId, target: SymbolId) bool
```

whether type node `tid` names `target` in some typing of it

### expr_declared

```mach
pub fun expr_declared(r: *ResolveResult, eid: mach.front.ast.id.ExprId) SymbolId
```

the symbol expression `eid` names past every binding a `$if` arm may give it: the only one of
its bindings that can be a declaration of a module, since an arm binds locals alone

### type_declared

```mach
pub fun type_declared(r: *ResolveResult, tid: mach.front.ast.id.TypeId) SymbolId
```

the symbol type node `tid` names past every binding a `$if` arm may give it, as `expr_declared`
answers for an expression

### param_symbol

```mach
pub fun param_symbol(r: *ResolveResult, decl: mach.front.ast.id.DeclId, slot: u32) SymbolId
```

the symbol of parameter `slot` of function `decl`, SYMBOL_NIL when it has none

### own_nominal

```mach
pub fun own_nominal(r: *ResolveResult, kind: SymKind, canon: mach.base.intern.StrId) SymbolId
```

the symbol of the record, union or tag of `kind` the module defines under `canon`: SYMBOL_NIL
when it defines none, SYMBOL_AMBIGUOUS when more than one declaration does

### own_declared

```mach
pub fun own_declared(r: *ResolveResult, kind: SymKind, canon: mach.base.intern.StrId) SymbolId
```

the symbol of `kind` the module declares at module scope under `canon`, the last of them:
SYMBOL_NIL when it declares none, SYMBOL_AMBIGUOUS when more than one declaration does

### stable_of_module

```mach
pub fun stable_of_module(s: *mach.session.stores.Stores, mid: mach.session.module.ModuleId) mach.session.module.StableModuleId
```

the stable id of module `mid`, nil for a nil module or one with no name

### type_owner

```mach
pub fun type_owner(s: *mach.session.stores.Stores, mid: mach.session.module.ModuleId, file: mach.base.source.FileId) mach.type.TypeOwner
```

the owner the types module `mid` declares in `file` carry

### origin_of

```mach
pub fun origin_of(s: *mach.session.stores.Stores, sym: *Symbol) mach.session.module.ModuleId
```

the module a symbol is defined in, as the current operation numbers it

### foreign_to

```mach
pub fun foreign_to(sym: *Symbol, own: mach.session.module.StableModuleId) bool
```

whether `sym` names a binding a module other than the one `own` names declares: an import, or a
`fwd` of one, which carries the kind the binding is declared with there as its own

### use_target

```mach
pub fun use_target(s: *mach.session.stores.Stores, sym: *Symbol) mach.session.module.ModuleId
```

the module a `use` symbol names, as the current operation numbers it

### use_stable

```mach
pub fun use_stable(sym: *Symbol) mach.session.module.StableModuleId
```

the stable id of the module a `use` symbol names, nil for any other symbol

### result_exports

```mach
pub fun result_exports(alloc: *std.allocator.Allocator, rr: *ResolveResult, stable: mach.session.module.StableModuleId) res[ModuleExports, mach.base.fail.Fail]
```

what a finished resolution of module `stable` exports to an importer, under no path:
`exports_copy` gives each importer its own

| Parameter | |
| :--- | :--- |
| `alloc` | owns the returned symbols, released with the ModuleExports they are in |
| `rr` | the module's resolution, nil when it has none |
| `stable` | the module |
| **returns** | the exports, or the failure of copying them |

### exports_copy

```mach
pub fun exports_copy(alloc: *std.allocator.Allocator, from: *ModuleExports, path: mach.base.intern.StrId, stable: mach.session.module.StableModuleId) res[ModuleExports, mach.base.fail.Fail]
```

an importer's own copy of `from`, under the importer's path for it

| Parameter | |
| :--- | :--- |
| `alloc` | owns the copy, released with exports_dnit |

### exports_dnit

```mach
pub fun exports_dnit(alloc: *std.allocator.Allocator, mx: *ModuleExports)
```

release what an exports record owns

### deps_of

```mach
pub fun deps_of(alloc: *std.allocator.Allocator, s: *mach.session.stores.Stores, l: *mach.front.load.Loader, m: *mach.front.load.Module, from: *Exporters) res[ResolveDeps, mach.base.fail.Fail]
```

the exports module `m` of loader `l` reads: each loaded module it imports and every module a
reached one re-exports, each once, allocated from `alloc` and released with deps_dnit

### deps_dnit

```mach
pub fun deps_dnit(alloc: *std.allocator.Allocator, deps: *ResolveDeps)
```

release what deps_of allocated. a list it left empty owns nothing

### result_dnit

```mach
pub fun result_dnit(r: *ResolveResult)
```

release a resolution. a nil result holds nothing

### result_copy

```mach
pub fun result_copy(r: *ResolveResult, alloc: *std.allocator.Allocator) res[ResolveResult, mach.base.fail.Fail]
```

an owned copy of `r` from `alloc`, every entry at the id it has in `r`

### resolve

```mach
pub fun resolve(
    s: *mach.session.stores.Stores,
    a: *mach.front.ast.Ast,
    deps: *ResolveDeps,
    load: *mach.front.comptime.scope.ComptimeCtx,
    own_module: mach.session.module.ModuleId,
    own_stable: mach.session.module.StableModuleId,
    syntax_clean: bool,
    diags: *mach.base.diagnostic.DiagnosticStore) res[ResolveResult, mach.base.fail.Fail]
```

resolve a module's names in a scope over the load's, `load`, whose constants and gate decisions
resolve reads and never writes. what resolve binds is its result's

### attributes_deprecation

```mach
pub fun attributes_deprecation(c: *mach.front.comptime.scope.ComptimeCtx, a: *mach.front.ast.Ast, start: u32, len: u32) res[mach.type.deprecation.Deprecation, mach.base.fail.Fail]
```

the message is the string the argument evaluates to. one that is not a
constant string is reported by type checking and leaves the notice bare

### declaration_testing

```mach
pub fun declaration_testing(a: *mach.front.ast.Ast, did: mach.front.ast.id.DeclId) bool
```

whether a declaration carries `#[testing]`, which confines every reference to it to test code

### testing_regions

```mach
pub fun testing_regions(a: *mach.front.ast.Ast, decls: *std.collections.vector.Vector[mach.front.ast.id.DeclId], regions: *std.collections.vector.Vector[mach.base.source.Span]) err[std.allocator.Error]
```

the source ranges only tests run: the test bodies and the `#[testing]` declarations of `decls`

| Parameter | |
| :--- | :--- |
| `a` | the module's syntax |
| `decls` | its declarations at module scope, in source order |
| `regions` | an empty list, which takes the ranges, sorted and disjoint |
| **returns** | ok, or the allocator's refusal |

### in_testing_region

```mach
pub fun in_testing_region(regions: *std.collections.vector.Vector[mach.base.source.Span], offset: usize) bool
```

whether a source offset lies inside one of the ranges `testing_regions` listed

| Parameter | |
| :--- | :--- |
| `regions` | the ranges, sorted and disjoint |
| `offset` | the offset |
| **returns** | true where only tests run the code there |

### asm_constant

```mach
pub fun asm_constant(sym: *Symbol) bool
```

whether `sym` may name a compile-time constant an asm block binds: a module `val` or a comptime parameter, whose
value lowering reads

### asm_names

```mach
pub fun asm_names(r: *ResolveResult, sid: mach.front.ast.id.StmtId, sym: SymbolId) bool
```

whether the asm block `sid` may bind the local `sym`

### symbol_is_runtime

```mach
pub fun symbol_is_runtime(sym: *Symbol) bool
```

whether `sym` is a runtime binding: a local `val` or `var` or a parameter, none of them comptime

### symbol_is_instance_bound

```mach
pub fun symbol_is_instance_bound(sym: *Symbol) bool
```

a comptime parameter or a variadic pack, whose value or count each instance of its function binds

### symbol_is_comptime_local

```mach
pub fun symbol_is_comptime_local(sym: *Symbol) bool
```

a comptime parameter or `$each` loop variable, whose value a frame binds by name

### symbol_name_kind

```mach
pub fun symbol_name_kind(sym: *Symbol) mach.front.comptime.capability.NameKind
```

what a comptime evaluation reads a name resolved to `sym` as

### expression

```mach
pub fun expression(rr: *ResolveResult, a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) res[mach.front.ast.expr.Expr, mach.base.fail.Fail]
```

expression `eid` of `a` as name resolution read it

| Parameter | |
| :--- | :--- |
| `rr` | the module's resolution |
| `a` | the module's syntax |
| `eid` | the expression |
| **returns** | the expression, or a failure for a nil resolution, choices that do not match the syntax, or an id outside it |

### type_node

```mach
pub fun type_node(rr: *ResolveResult, a: *mach.front.ast.Ast, source: str, tid: mach.front.ast.id.TypeId) res[mach.front.ast.type.Type, mach.base.fail.Fail]
```

the type node `tid` of `a`, whose text is `source`, as name resolution read it: a literal head
it split names the type by its path's prefix and the case by the last segment

### unknown_catalog

```mach
pub fun unknown_catalog(s: *mach.session.stores.Stores, catalog: str, tag: u32) mach.base.fail.Fail
```

the internal failure naming a member its catalog lacks. the text belongs to
the session interner, not a resolver candidate

