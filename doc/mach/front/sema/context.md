[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **context**

# mach.front.sema.context

the state of one sema walk: the module typing it shares, the module it reads, the
instance it types and its own walk state, with the reads and reports every check makes

Source: [`src/front/sema/context.mach`](../../../../src/front/sema/context.mach)

Uses types from [`mach.base.diagnostic`](../../base/diagnostic.md), [`mach.base.diagnostic.kind`](../../base/diagnostic/kind.md), [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast`](../ast.md), [`mach.front.ast.decl`](../ast/decl.md), [`mach.front.ast.expr`](../ast/expr.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.ast.type`](../ast/type.md), [`mach.front.comptime.capability`](../comptime/capability.md), [`mach.front.comptime.deep`](../comptime/deep.md), [`mach.front.comptime.failure`](../comptime/failure.md), [`mach.front.comptime.scope`](../comptime/scope.md), [`mach.front.comptime.value`](../comptime/value.md), [`mach.front.refusal`](../refusal.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.binding`](binding.md), [`mach.front.sema.growth`](growth.md), [`mach.front.sema.instance`](instance.md), [`mach.front.sema.interface`](interface.md), [`mach.front.sema.product`](product.md), [`mach.report.phase`](../../report/phase.md), [`mach.session.module`](../../session/module.md), [`mach.session.stores`](../../session/stores.md), [`mach.type`](../../type.md), [`mach.type.field`](../../type/field.md), [`mach.type.kind`](../../type/kind.md), [`mach.type.query`](../../type/query.md), [`mach.type.query.extent`](../../type/query/extent.md), [`mach.type.scan`](../../type/scan.md).

| Type | | |
| :--- | :--- | :--- |
| [`InstWorklist`](#instworklist) | `rec` | the instances a typing asks for, in the order they were first asked for: a module's, published with its result, or an instance's, its own set headed by the instance |
| [`UniReports`](#unireports) | `rec` | the union types a report has already gone out for, so each is reported once |
| [`SecrecyWalk`](#secrecywalk) | `rec` | the walk the union-secrecy checks of every annotation in one scope share, under the one substitution the scope is typed with, so a type several annotations reach is walked once |
| [`Guard`](#guard) | `rec` | one lexical payload guard: the tag place and the case it is known to hold |
| [`Hold`](#hold) | `tag` | what a payload access finds among the open guards |
| [`Offer`](#offer) | `rec` | a fix an error offers: `close` at `tail`, and with `open` set, `open` at `head` too, as one fix labelled `label` |
| [`Typing`](#typing) | `rec` | the typing of one module that every walk of it shares: the instances it asks for, its growing cycles, and the reports each instance would otherwise repeat |
| [`ModuleView`](#moduleview) | `rec` | the module a walk reads and the typing tables it writes: the module being typed, or the declaring module of an instance |
| [`Instance`](#instance) | `rec` | the instance a walk types, or none |
| [`Walk`](#walk) | `rec` | the state of one walk over syntax, fresh at each body and scoped to the construct that sets it |
| [`Expansion`](#expansion) | `rec` | an alias whose definition a walk is resolving, and the one whose definition named it |
| [`SemaContext`](#semacontext) | `rec` | one sema walk |

| Functions | |
| :--- | :--- |
| [`foreign`](#foreign) | whether `sym` names a binding a module other than this view's declares |
| [`imported_definition`](#imported_definition) | the definition another module publishes for `sym`, acquired at `phase` through the walk's deps |
| [`symbol_definition`](#symbol_definition) | the definition `sym` names: this view's own module for its own symbols, acquired from the declaring module for a foreign one |
| [`uni_report_mark`](#uni_report_mark) | whether a report about `key` goes out: the first time it is marked, or always with no record |
| [`init`](#init) | the one way a walk is made: over `view`, typing `instance`, sharing `typing`, with a fresh walk |
| [`walk_make`](#walk_make) | a fresh walk state, with no callee and no write place |
| [`walk_begin`](#walk_begin) | a construct that sets walk state opens the walk and closes it on the way out, which undoes everything the construct set |
| [`walk_end`](#walk_end) | close a walk opened by walk_begin, restoring `outer` and keeping the counts of deferred names and waiting signatures met |
| [`instance_none`](#instance_none) | outside any instance: typing the template, recording into its frame |
| [`report_deferred_name`](#report_deferred_name) | a name resolve left for the arm sema selects, reported once at the name itself whichever instantiation walks it, and never for an arm sema discards |
| [`report_deferred_type`](#report_deferred_type) | report every deferred name anywhere inside type node `ast_tid`, each once at the name itself |
| [`resolved_type_of`](#resolved_type_of) | the type type node `ast_tid` resolves to, under the instance's substitution |
| [`type_frame_of`](#type_frame_of) | how the type node `tid` reads a comptime parameter, a `$each` loop variable or a name an undecided `$if` arm may bind |
| [`awaits_frame`](#awaits_frame) | whether type node `tid` waits for a frame this walk does not open: the template walk, and the one that types annotations ahead of the bodies, bind no comptime parameter, no `$each` variable and no type parameter, and outside a body no `$if` arm is decided |
| [`decl_value_sized`](#decl_value_sized) | whether the function `did` declares spells a type its comptime parameters, its pack's count or the layout of its type parameters size, or a name a `$if` they decide may bind, so each instance types its body afresh and reports what it finds there |
| [`expression`](#expression) | expression `eid` as name resolution read it |
| [`comptime_expression`](#comptime_expression) | expression `eid` of syntax `a` for a comptime evaluation, as name resolution read it |
| [`type_node`](#type_node) | the type node `tid` as name resolution read it, a literal head it split naming the type by its path's prefix and the case by the last segment |
| [`comptime_head`](#comptime_head) | type node `tid` of syntax `a` for a comptime evaluation, as name resolution read it |
| [`is_case_literal`](#is_case_literal) | whether the literal `eid` constructs a tag case, its head read as name resolution read it |
| [`apply_subst`](#apply_subst) | `tid` with the instance's type arguments substituted for its parameters, unchanged outside an instance |
| [`awaits_instance`](#awaits_instance) | true while a type still names a type parameter: no operand predicate has an answer for it, and every question about it waits for an instantiation |
| [`record_instance`](#record_instance) | an instance the walk asks for at `eid`: added to the module's set when new, and noted as what `eid` names in the walk's frame |
| [`inst_worklist_init`](#inst_worklist_init) | a new empty instance worklist |
| [`inst_worklist_take`](#inst_worklist_take) | the set a worklist collected, handed to `into`, and the worklist released |
| [`inst_worklist_dnit`](#inst_worklist_dnit) | release the walk's instance worklist and clear it from the typing |
| [`expr_type_set`](#expr_type_set) | the type the walk gives expression `eid`, recorded in its frame when the frame is not the module's own typing |
| [`guard_case_set`](#guard_case_set) | the case `code` (`sema_instance.case_code`) a live guard fixes of the tag place `eid` read whole, recorded in the walk's frame where the frame records its typing, and otherwise in the module's own table on the module's own walk |
| [`decl_type_set`](#decl_type_set) | the type the walk gives declaration `did`, recorded in its frame when the frame is not the module's own typing |
| [`walk_binds_values`](#walk_binds_values) | the walk is typing a value or pack instance, so the comptime parameters or the pack count of the function it instantiates are bound |
| [`walk_binds_pack`](#walk_binds_pack) | the walk is typing a pack instance, so the pack's element types are bound |
| [`gate_set`](#gate_set) | the verdict the walk gives a comptime gate in its frame |
| [`foreign_scalar`](#foreign_scalar) | the public type of the foreign `val` `sym` with the scalar its module bound it to, none for one whose module publishes no scalar for it: an array, record or case constant, and one with no compile-time value |
| [`element_type_for`](#element_type_for) | the type the open frame gives a `$each` variable that stands for an element, of a pack or of a constant array |
| [`decl_type_for`](#decl_type_for) | the type of the binding `sym` names: a parameter's, a type parameter's, this module's declaration's, or the public type a foreign one's module publishes |
| [`expr_in_view`](#expr_in_view) | whether expression `eid` lies in this view's syntax |
| [`decl_in_view`](#decl_in_view) | whether declaration `did` lies in this view's syntax |
| [`reading`](#reading) | the frame a walk reads the bindings `$if` arms leave open in |
| [`expr_symbol`](#expr_symbol) | the symbol id expression `eid` names in the walk's frame, or the sentinel resolution left for it: SYMBOL_NIL for a view with no resolution and an expression outside it |
| [`type_symbol`](#type_symbol) | the symbol id type node `tid` names in the walk's frame, as `expr_symbol` answers for an expression |
| [`symbol_for_expr`](#symbol_for_expr) | the symbol an expression names, none when it names none |
| [`comptime_ident_kind`](#comptime_ident_kind) | what expression `eid` names, as a comptime evaluation reads it: no symbol, a binding that only has a value at run time, a comptime parameter or `$each` loop variable, or a declaration |
| [`symbol_for_type`](#symbol_for_type) | the symbol a type names, none when it names none |
| [`laying_of`](#laying_of) | what the build lays its types out by, nil where it opened no target |
| [`report`](#report) | a diagnostic of kind `k` |
| [`refuse_nesting`](#refuse_nesting) | the walkers recurse as deep as the input nests, on frames larger than the parser's, so each asks for stack before it descends and refuses the node it stands on |
| [`refuse`](#refuse) | a failure a walker without a diagnostic store returned, reported against `span`: a refusal of the input under its own kind, any other failure as internal |
| [`check_handle_in_array`](#check_handle_in_array) | report a handle held as an array element of `ty`, unless a pointer chain over the handle already draws its own diagnostic |
| [`report_internal`](#report_internal) | fail the phase internally with `f`, a defect met at `span` of the syntax in view |
| [`report_note`](#report_note) | a diagnostic of kind `k` with a note attached, nothing in a silent walk |
| [`report_related`](#report_related) | a diagnostic of kind `k` that points at the related place `at` under `label`, nothing in a silent walk |
| [`text`](#text) | `fmt` formatted with `args`, owned by the caller and released with `text_free` |
| [`text_free`](#text_free) | release a text that `text` returned |
| [`reportf`](#reportf) | a diagnostic whose message is `fmt` formatted with `args` |
| [`field_table_stage`](#field_table_stage) | reserve room for `additional` entries in the type store's staged field table |
| [`field_table_stage_push_entry`](#field_table_stage_push_entry) | push one entry onto the type store's staged field table |
| [`field_table_publish`](#field_table_publish) | publish `fields_len` staged entries from `fields_start` as the field table of type `ty` |
| [`field_table_for`](#field_table_for) | the field table published for type `ty`, none when it has none |
| [`field_lookup`](#field_lookup) | the type of field `name` of type `ty` |
| [`field_index`](#field_index) | the position of field `name` in table `ft`, looked for from position `from` on and then from the first: a literal mostly names its fields in declaration order |
| [`type_store`](#type_store) | the type store a comptime evaluation inside this walk reads |
| [`resolve_type_comparison_operand`](#resolve_type_comparison_operand) | the type of an operand of a type comparison, none when the walk has no typing of it |
| [`resolve_module_member_const`](#resolve_module_member_const) | the value of a module member constant an expression names, none when it names none or the walk has no resolution |
| [`own_nominal_declaration`](#own_nominal_declaration) | the declaration of a record, union or tag type that this view's module declares |
| [`declared_interface`](#declared_interface) | what module `origin` declares, as typing its signatures left it: each declaration with its flags and parameters, and no constant's value |
| [`valued_interface`](#valued_interface) | the interface module `origin` published once its bodies were typed, which holds what its constants are worth |
| [`declaration_named`](#declaration_named) | the declaration of the foreign symbol `sym` in its module's interface |
| [`each_set`](#each_set) | the constant array the `$each` at `sid` reads in the walk's frame |
| [`definition_ast`](#definition_ast) | the syntax of module `origin`, nil when it cannot be had, the reason recorded in the status |
| [`generic_owner_of_decl`](#generic_owner_of_decl) | the identity a declaration's type parameters carry (type.TypeGenericParam owner fields): the one key both interning a parameter and substituting for it use |
| [`generic_param_type_for`](#generic_param_type_for) | the type parameter `sym` names, under the instance's substitution |
| [`inferred_len_of`](#inferred_len_of) | the length inferred for the `[_]` array of type node `tid` |
| [`set_inferred_len`](#set_inferred_len) | record `len` as the length inferred for the `[_]` array of type node `tid`, nothing when the view keeps no lengths |
| [`record_embed_path`](#record_embed_path) | record `path_id` among the paths the module embeds, once each |
| [`query_of`](#query_of) | a question to the type store whose internal failures land in this context |
| [`holds_secret`](#holds_secret) | whether a value of type `ty` holds a secret, which gives it no compile-time value |
| [`recover`](#recover) | the answer of a query asked where nothing is reported, or `recovery` once it failed |
| [`recover_at`](#recover_at) | the answer of a query asked at `span`, or `recovery` once it failed: a refusal of the input is reported there, and any other failure fails the phase as internal |
| [`record_at`](#record_at) | the outcome of a query asked at `span` that answers nothing, reported as recover_at reports it |
| [`query_settle`](#query_settle) | a query built by query_of whose walk refused the input, reported at `span` |
| [`record_eval_result`](#record_eval_result) | fail the phase as internal when a comptime evaluation failed internally, nothing otherwise |
| [`attribute_string_arg`](#attribute_string_arg) | the string argument `ord` of an attribute evaluates to |
| [`require_constant_arg`](#require_constant_arg) | an integer argument that is not a constant expression is refused as one |
| [`attribute_arg_span`](#attribute_arg_span) | the span of attribute argument `eid`, or `fallback` when it cannot be read |
| [`source_text_of`](#source_text_of) | the source text of the module `a` was parsed from |
| [`is_global_binding`](#is_global_binding) | whether `kind` is a module `val` or `var` |
| [`is_fun_or_global`](#is_fun_or_global) | whether `kind` is a function or a module `val` or `var` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TYPE_MEMO_NONE` | `u8` | `0` | the node has not been resolved |
| `TYPE_MEMO_RESOLVED` | `u8` | `1` | its type is recorded |
| `TYPE_MEMO_ACTIVE` | `u8` | `2` | it is being resolved, so meeting it again is a cycle |
| `LAYOUT_PENDING` | `u8` | `0` | the field table is not built |
| `LAYOUT_ACTIVE` | `u8` | `1` | it is being built, so meeting it again is a cycle |
| `LAYOUT_READY` | `u8` | `2` | it is built |
| `LAYOUT_FAILED` | `u8` | `3` | it was refused |
| `ARM_DECIDED` | `u8` | `0` | which walk reports a `$error` a comptime arm reaches, as `Walk.arm` |
| `ARM_DEFERRED` | `u8` | `1` |  |
| `ARM_SELECTED` | `u8` | `2` |  |

## Types

### InstWorklist

```mach
pub rec InstWorklist {
    set:   mach.front.sema.instance.Set;
    alloc: *std.allocator.Allocator;
}
```

the instances a typing asks for, in the order they were first asked for: a module's, published
with its result, or an instance's, its own set headed by the instance

### UniReports

```mach
pub rec UniReports {
    seen: [UNI_REPORT_CAP]mach.type.kind.TypeId;
    len:  u32;
}
```

the union types a report has already gone out for, so each is reported once

| Field | Type | |
| :--- | :--- | :--- |
| `seen` | `[UNI_REPORT_CAP]mach.type.kind.TypeId` | the types marked so far, the first `len` of them |
| `len` | `u32` | how many are marked, at most UNI_REPORT_CAP |

### SecrecyWalk

```mach
pub rec SecrecyWalk {
    nominals: mach.type.scan.Scan;
    walked:   mach.type.scan.Pair;
    open:     bool;
    visits:   u32;
}
```

the walk the union-secrecy checks of every annotation in one scope share, under the one
substitution the scope is typed with, so a type several annotations reach is walked once

| Field | Type | |
| :--- | :--- | :--- |
| `nominals` | `mach.type.scan.Scan` | the nominals already walked, each by the instantiation that keys it |
| `walked` | `mach.type.scan.Pair` | the types already walked, each paired with the nominal instantiation whose arguments it was walked under, or nil for the scope's own substitution |
| `visits` | `u32` | how many types the walk has visited |

### Guard

```mach
pub rec Guard {
    place:     mach.front.ast.id.ExprId;
    case_name: mach.base.intern.StrId;
    ended:     bool;
    hidden_by: mach.front.ast.id.StmtId;
    prev:      *Guard;
}
```

one lexical payload guard: the tag place and the case it is known to hold. frames live on the
walker's stack and chain through `prev`. `ended` is set where an assignment moves the place's
spelling onto storage nothing tested, and holds for the rest of the region. `hidden_by` is the
`fin` whose body is being walked when the rest of that fin's block ends the guard, STMT_NIL
otherwise

### Hold

```mach
pub tag Hold: u8 {
    none;
    held;
    ended;
}
```

what a payload access finds among the open guards

### Offer

```mach
pub rec Offer {
    label: str;
    head:  mach.base.source.Span;
    open:  str;
    tail:  mach.base.source.Span;
    close: str;
}
```

a fix an error offers: `close` at `tail`, and with `open` set, `open` at
`head` too, as one fix labelled `label`

### Typing

```mach
pub rec Typing {
    deps:           *mach.front.sema.product.SemaDeps;
    caps:           mach.front.comptime.capability.PhaseCapabilities[SemaContext];
    type_caps:      mach.front.comptime.capability.PhaseCapabilities[SemaContext];
    insts:          *InstWorklist;
    growth:         *mach.front.sema.growth.Analysis;
    collect_insts:  bool;
    uni_reports:    *UniReports;
    handle_reports: *UniReports;
    # the module's tests typed so far, by name
    tests: *std.collections.map.Map[u32, u32];
    # the symbols the module's definitions state so far, each by name, to the offset of
    # the declaration stating it
    symbols: *std.collections.map.Map[u32, u64];
    # the functions of the module that state a symbol, an `ext fun`'s or a definition's, each
    # by the symbol to the first declaration stating it
    functions: *std.collections.map.Map[u32, mach.front.ast.id.DeclId];
    # the types a logical-addressing target was asked to declare, each judged once
    logical_seen:        *std.collections.map.Map[mach.type.kind.TypeId, bool];
    has_secret:          bool;
    subst_fn:            fun(*mach.type.TypeInterner, *mach.type.query.Facts, mach.type.kind.TypeId, *mach.type.GenericOwner, *mach.type.kind.TypeId, u32) res[mach.type.kind.TypeId, mach.base.fail.Fail];
    annotation_check_fn: fun(*SemaContext, mach.front.ast.id.TypeId);
    infer_fn:            fun(*SemaContext, mach.front.ast.id.ExprId) mach.type.kind.TypeId;
    type_fn:             fun(*SemaContext, mach.front.ast.id.TypeId) mach.type.kind.TypeId;
    module:              mach.session.module.StableModuleId;
    values:              *mach.front.comptime.deep.Store;
    # why the module being typed is refused, if it is. nil in an instance's typing
    refusal: *mach.front.refusal.Refusal;
}
```

the typing of one module that every walk of it shares: the instances it asks for, its
growing cycles, and the reports each instance would otherwise repeat

| Field | Type | |
| :--- | :--- | :--- |
| `caps` | `mach.front.comptime.capability.PhaseCapabilities[SemaContext]` | what a comptime evaluation in the walk may ask of sema now |
| `type_caps` | `mach.front.comptime.capability.PhaseCapabilities[SemaContext]` | the whole semantic set, which a module constant is always evaluated with |
| `collect_insts` | `bool` | whether the walk records the instances it asks for |
| `subst_fn` | `fun(*mach.type.TypeInterner, *mach.type.query.Facts, mach.type.kind.TypeId, *mach.type.GenericOwner, *mach.type.kind.TypeId, u32) res[mach.type.kind.TypeId, mach.base.fail.Fail]` | substitutes an instance's type arguments into a type |
| `annotation_check_fn` | `fun(*SemaContext, mach.front.ast.id.TypeId)` | the per-instance checks over one type annotation, run as each is resolved |
| `infer_fn` | `fun(*SemaContext, mach.front.ast.id.ExprId) mach.type.kind.TypeId` | types one expression, as an array length is before it is evaluated |
| `type_fn` | `fun(*SemaContext, mach.front.ast.id.TypeId) mach.type.kind.TypeId` | resolves one type node, as one the type prepass has yet to reach is where an expression reads it |
| `module` | `mach.session.module.StableModuleId` | the stable id of the module being typed |
| `values` | `*mach.front.comptime.deep.Store` | the store the module's constant values are built in, which its interface publishes a walk outside a module's typing, as a check of one construct is, leaves the parts it does without nil, and each reads as absent: with no `deps` no imported surface is acquired, with no `insts` the walk records no instance or frame and types the template, with no `logical_seen` no type is refused for a logical-addressing target, and with no `uni_reports` every report goes out |

### ModuleView

```mach
pub rec ModuleView {
    a:          *mach.front.ast.Ast;
    rr:         *mach.front.resolve.ResolveResult;
    ctx:        *mach.front.comptime.scope.ComptimeCtx;
    own_module: mach.session.module.ModuleId;
    own_stable: mach.session.module.StableModuleId;
    source:     str;

    expr_type:        *mach.type.kind.TypeId;
    type_resolved_ty: *mach.type.kind.TypeId;
    decl_type:        *mach.type.kind.TypeId;
    # the case a live guard fixes of each tag place read whole, by expression index, as
    # `sema_instance.case_code` encodes it. nil in a view of another module
    guard_case:         *u32;
    type_resolved_memo: *u8;
    layout_state:       *u8;
    # how far each module `val` is bound, and the node of its value in the module's store once
    # built (see sema.constant). nil in a view of another module
    constant_state: *u8;
    constant_node:  *mach.front.comptime.deep.Node;
    # the length of each `[_]` type node (see sema_product.SemaResult), written as the module is typed
    inferred_len:   *std.collections.map.Map[u32, u64];
    embed_paths:    *mach.base.intern.StrId;
    embed_path_len: u32;
    embed_path_cap: u32;
}
```

the module a walk reads and the typing tables it writes: the module being typed, or the
declaring module of an instance. a walk over one construct, as a check is, may leave a table
it does without nil: with no `rr` no name is resolved and no deferred name is reported, and a
typing table nil is not written and a read of it answers as unrecorded, with the error or nil
type, no state or no operand type, except a type read through `resolved_type_of`, which also
records the failure. `layout_state`, `type_resolved_memo` and the
constant tables are the module's own and nil in a view of another module

### Instance

```mach
pub rec Instance {
    depth:       u32;
    parent:      u32;
    frame:       u32;
    pack_types:  *mach.type.kind.TypeId;
    pack_len:    u32;
    quiet:       bool;
    site:        mach.base.source.Span;
    site_file:   mach.base.source.FileId;
    site_set:    bool;
    subst:       *mach.type.kind.TypeId;
    subst_len:   u32;
    subst_owner: mach.type.GenericOwner;
    secrecy:     *SecrecyWalk;
    handles:     *mach.type.scan.Scan;
    lengths:     *mach.type.scan.Scan;
}
```

the instance a walk types, or none

| Field | Type | |
| :--- | :--- | :--- |
| `depth` | `u32` | how deep the chain of instances that asked for this one runs |
| `parent` | `u32` | the instance being typed, INST_NONE outside one |
| `frame` | `u32` | the typing frame the walk records into (see sema_instance.Frame) |
| `pack_types` | `*mach.type.kind.TypeId` | the element types of the pack the instance binds, `pack_len` of them. nil outside a pack instance |
| `quiet` | `bool` | a value or non-generic pack instance retypes what its template already checked, so it reports only what the template could not decide: its comptime arguments, and the bodies of an `$each` over its pack |
| `site` | `mach.base.source.Span` | where the instance was asked for, while `site_set` |
| `subst` | `*mach.type.kind.TypeId` | the type arguments that replace the parameters of `subst_owner`, position for position. a parameter of any other declaration is left alone |
| `secrecy` | `*SecrecyWalk` | the union-secrecy walk the instance's annotations share. nil outside one |
| `handles` | `*mach.type.scan.Scan` | the types the handle checks of the instance's annotations have walked. nil outside one |

### Walk

```mach
pub rec Walk {
    silent:           bool;
    type_prepass:     bool;
    deferred_hits:    u32;
    waiting_hits:     u32;
    offer:            *Offer;
    arm:              u8;
    callee_eid:       mach.front.ast.id.ExprId;
    write_place:      mach.front.ast.id.ExprId;
    in_comptime_gate: bool;
    in_fin:           bool;
    loop_depth:       u32;
    in_body:          bool;
    in_test:          bool;
    naked:            bool;
    timed:            u8;
    ret_written:      mach.front.ast.id.TypeId;
    guards:           *Guard;
    block:            mach.base.source.Span;
    each_copy:        bool;
    expanding:        *Expansion;
}
```

the state of one walk over syntax, fresh at each body and scoped to the construct that
sets it

| Field | Type | |
| :--- | :--- | :--- |
| `type_prepass` | `bool` | resolving every type node up front, before any arm is selected |
| `deferred_hits` | `u32` | how many deferred names type resolution has met, so a consumer can tell a type that failed on one from a type that failed on its own |
| `waiting_hits` | `u32` | how many signatures were read while a type in them was being resolved, so an array length can tell that it reads a function whose type waits for that length |
| `offer` | `*Offer` | a fix the next error raised offers, set by a check that knows one and cleared by it once the check is done. nil offers none |
| `arm` | `u8` | which walk reports a `$error` the comptime arm walked reaches, as `ARM_*` |
| `write_place` | `mach.front.ast.id.ExprId` | the place under a store or an address-of, whose root is written or addressed rather than read |
| `loop_depth` | `u32` | the loops entered since the body a jump cannot leave began, a function's or a `fin`'s, so a `brk` or `cnt` at 0 has no loop to target |
| `in_body` | `bool` | inside the body of a function or a `test`, whose walk decides its `$if` arms as it meets them |
| `in_test` | `bool` | inside a `test` body, where a `ret` value is a status in 0..255 |
| `naked` | `bool` | inside a `#[naked]` function's body, which has no frame for an asm block to bind from |
| `timed` | `u8` | the constant-time mode of the function whose body is walked, `mach.type.TIMED_NONE` outside one |
| `ret_written` | `mach.front.ast.id.TypeId` | the return type the function whose body is walked writes, nil outside one |
| `block` | `mach.base.source.Span` | the innermost block statement walked, whose end is where a `fin` in it replays |
| `each_copy` | `bool` | the statement walked stands directly in a copy of a `$each` body, which is spliced into the block around the `$each` and so has no exit of its own for a `fin` to run at |
| `expanding` | `*Expansion` | the aliases whose definitions the walk is inside, innermost first, nil at none |

### Expansion

```mach
pub rec Expansion {
    decl:  mach.front.ast.id.DeclId;
    name:  mach.base.intern.StrId;
    outer: *Expansion;
}
```

an alias whose definition a walk is resolving, and the one whose definition named it

### SemaContext

```mach
pub rec SemaContext {
    s:        *mach.session.stores.Stores;
    diags:    *mach.base.diagnostic.DiagnosticStore;
    status:   mach.report.phase.PhaseStatus;
    typing:   Typing;
    view:     ModuleView;
    instance: Instance;
    walk:     Walk;
}
```

one sema walk

| Field | Type | |
| :--- | :--- | :--- |
| `s` | `*mach.session.stores.Stores` | the stores the walk types in |
| `diags` | `*mach.base.diagnostic.DiagnosticStore` | where the walk's diagnostics go |
| `status` | `mach.report.phase.PhaseStatus` | whether the walk has rejected the input or failed internally |
| `typing` | `Typing` | the module typing every walk of it shares |
| `view` | `ModuleView` | the module the walk reads and the tables it writes |
| `instance` | `Instance` | the instance the walk types, or none |
| `walk` | `Walk` | the walk's own syntax state |

## Functions

### foreign

```mach
pub fun foreign(sc: *SemaContext, sym: *mach.front.resolve.Symbol) bool
```

whether `sym` names a binding a module other than this view's declares

### imported_definition

```mach
pub fun imported_definition(sc: *SemaContext, sym: *mach.front.resolve.Symbol,
    phase: mach.front.sema.product.DefinitionPhase) res[mach.front.sema.product.DefinedSymbol, mach.base.fail.Fail]
```

the definition another module publishes for `sym`, acquired at `phase` through the walk's deps

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `sym` | a symbol another module declares |
| `phase` | how far the definition must be built |
| **returns** | the definition, or the failure: a reported one rejects the phase, any other fails it as internal, and a symbol of this module or a walk with no deps fails as internal |

### symbol_definition

```mach
pub fun symbol_definition(sc: *SemaContext, sym: *mach.front.resolve.Symbol) res[mach.front.sema.product.DefinedSymbol, mach.base.fail.Fail]
```

the definition `sym` names: this view's own module for its own symbols, acquired from the
declaring module for a foreign one

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `sym` | the symbol |
| **returns** | the definition, or the failure, which has already been recorded in the status |

### uni_report_mark

```mach
pub fun uni_report_mark(ur: *UniReports, key: mach.type.kind.TypeId) bool
```

whether a report about `key` goes out: the first time it is marked, or always with no record

### init

```mach
pub fun init(s: *mach.session.stores.Stores, diags: *mach.base.diagnostic.DiagnosticStore, typing: Typing, view: ModuleView,
    instance: Instance) SemaContext
```

the one way a walk is made: over `view`, typing `instance`, sharing `typing`, with a fresh walk

### walk_make

```mach
pub fun walk_make() Walk
```

a fresh walk state, with no callee and no write place

### walk_begin

```mach
pub fun walk_begin(sc: *SemaContext) Walk
```

a construct that sets walk state opens the walk and closes it on the way out, which
undoes everything the construct set. the counts of deferred names and waiting signatures met carry out

### walk_end

```mach
pub fun walk_end(sc: *SemaContext, outer: Walk)
```

close a walk opened by walk_begin, restoring `outer` and keeping the counts of deferred names and
waiting signatures met

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `outer` | what walk_begin returned |

### instance_none

```mach
pub fun instance_none() Instance
```

outside any instance: typing the template, recording into its frame

### report_deferred_name

```mach
pub fun report_deferred_name(sc: *SemaContext, k: mach.base.diagnostic.kind.Kind, span: mach.base.source.Span, prefix: str)
```

a name resolve left for the arm sema selects, reported once at the name itself
whichever instantiation walks it, and never for an arm sema discards

### report_deferred_type

```mach
pub fun report_deferred_type(sc: *SemaContext, ast_tid: mach.front.ast.id.TypeId)
```

report every deferred name anywhere inside type node `ast_tid`, each once at the name itself. a
node that hangs on the arms of a body is left to the body's own walk

### resolved_type_of

```mach
pub fun resolved_type_of(sc: *SemaContext, ast_tid: mach.front.ast.id.TypeId) mach.type.kind.TypeId
```

the type type node `ast_tid` resolves to, under the instance's substitution

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `ast_tid` | the type node, nil for none |
| **returns** | the type, TYPE_NIL for a nil node, or TYPE_ERROR when the view has no resolved type for it, which fails the phase as internal. deferred names inside it are reported, and in an instance the per-instance annotation checks run |

### type_frame_of

```mach
pub fun type_frame_of(sc: *SemaContext, tid: mach.front.ast.id.TypeId) mach.front.resolve.TypeFrame
```

how the type node `tid` reads a comptime parameter, a `$each` loop variable or a name an
undecided `$if` arm may bind

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `tid` | the type node |
| **returns** | the set of `TYPE_FRAME_*` it reads by, TYPE_FRAME_NONE for a type every frame shares |

### awaits_frame

```mach
pub fun awaits_frame(sc: *SemaContext, tid: mach.front.ast.id.TypeId) bool
```

whether type node `tid` waits for a frame this walk does not open: the template walk, and the
one that types annotations ahead of the bodies, bind no comptime parameter, no `$each` variable and
no type parameter, and outside a body no `$if` arm is decided

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `tid` | the type node |
| **returns** | true when only a frame another walk opens can type it |

### decl_value_sized

```mach
pub fun decl_value_sized(rr: *mach.front.resolve.ResolveResult, did: mach.front.ast.id.DeclId) bool
```

whether the function `did` declares spells a type its comptime parameters, its pack's count or the
layout of its type parameters size, or a name a `$if` they decide may bind, so each instance types
its body afresh and reports what it finds there

| Parameter | |
| :--- | :--- |
| `rr` | the module's resolution, nil for none |
| `did` | the declaration |
| **returns** | false for no resolution, or a declaration that is nil, unknown or names no symbol |

### expression

```mach
pub fun expression(sc: *SemaContext, eid: mach.front.ast.id.ExprId) res[mach.front.ast.expr.Expr, mach.base.fail.Fail]
```

expression `eid` as name resolution read it

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `eid` | the expression |
| **returns** | the expression, or the failure, which also fails the phase as internal |

### comptime_expression

```mach
pub fun comptime_expression(sc: *SemaContext, a: *mach.front.ast.Ast, eid: mach.front.ast.id.ExprId) res[mach.front.ast.expr.Expr, mach.front.comptime.failure.EvalFail]
```

expression `eid` of syntax `a` for a comptime evaluation, as name resolution read it

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `a` | the syntax the evaluation reads, which must be this view's |
| `eid` | the expression |
| **returns** | the expression, or an internal evaluation failure for another module's syntax or an unreadable node |

### type_node

```mach
pub fun type_node(sc: *SemaContext, tid: mach.front.ast.id.TypeId) opt[mach.front.ast.type.Type]
```

the type node `tid` as name resolution read it, a literal head it split naming the type by its
path's prefix and the case by the last segment. none, with the walk failed, when it cannot be read

### comptime_head

```mach
pub fun comptime_head(sc: *SemaContext, a: *mach.front.ast.Ast, tid: mach.front.ast.id.TypeId) res[mach.front.ast.type.Type, mach.front.comptime.failure.EvalFail]
```

type node `tid` of syntax `a` for a comptime evaluation, as name resolution read it

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `a` | the syntax the evaluation reads, which must be this view's |
| `tid` | the type node |
| **returns** | the node, or an internal evaluation failure for another module's syntax or an unreadable node |

### is_case_literal

```mach
pub fun is_case_literal(sc: *SemaContext, eid: mach.front.ast.id.ExprId) bool
```

whether the literal `eid` constructs a tag case, its head read as name resolution read it

### apply_subst

```mach
pub fun apply_subst(sc: *SemaContext, tid: mach.type.kind.TypeId) mach.type.kind.TypeId
```

`tid` with the instance's type arguments substituted for its parameters, unchanged outside an
instance

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `tid` | the type |
| **returns** | the substituted type, or TYPE_ERROR when the substitution fails: a refusal of the input is reported at the instance's site, any other failure fails the phase as internal |

### awaits_instance

```mach
pub fun awaits_instance(sc: *SemaContext, tid: mach.type.kind.TypeId) bool
```

true while a type still names a type parameter: no operand predicate has an answer
for it, and every question about it waits for an instantiation

### record_instance

```mach
pub fun record_instance(sc: *SemaContext, item: mach.front.sema.instance.Instance, eid: mach.front.ast.id.ExprId) err[mach.base.fail.Fail]
```

an instance the walk asks for at `eid`: added to the module's set when new, and noted as
what `eid` names in the walk's frame. an instance whose type arguments or pack still
mention a type parameter is the template under other names: nothing in its body is
settled until the caller is itself instantiated, and that caller's walk asks for the
closed instance. `item` carries the kind, the declaration, its arguments, name,
signature and site. the rest is the set's. whether it lies on a growing cycle is for the
demand that walks the set to ask: a constant an array length reads asks for its instances
before the module's growth is analyzed

### inst_worklist_init

```mach
pub fun inst_worklist_init(alloc: *std.allocator.Allocator) res[*InstWorklist, mach.base.fail.Fail]
```

a new empty instance worklist

| Parameter | |
| :--- | :--- |
| `alloc` | allocates the worklist and its set |
| **returns** | the worklist, owned by the caller and released with inst_worklist_take or inst_worklist_dnit, or the out-of-memory failure |

### inst_worklist_take

```mach
pub fun inst_worklist_take(wl: *InstWorklist, into: *mach.front.sema.instance.Set)
```

the set a worklist collected, handed to `into`, and the worklist released

### inst_worklist_dnit

```mach
pub fun inst_worklist_dnit(sc: *SemaContext)
```

release the walk's instance worklist and clear it from the typing

### expr_type_set

```mach
pub fun expr_type_set(sc: *SemaContext, eid: mach.front.ast.id.ExprId, ty: mach.type.kind.TypeId)
```

the type the walk gives expression `eid`, recorded in its frame when the frame is not
the module's own typing

### guard_case_set

```mach
pub fun guard_case_set(sc: *SemaContext, eid: mach.front.ast.id.ExprId, code: u32)
```

the case `code` (`sema_instance.case_code`) a live guard fixes of the tag place `eid` read
whole, recorded in the walk's frame where the frame records its typing, and otherwise in the
module's own table on the module's own walk. a walk of an instance whose frame records
nothing records nothing, and the lowering reads such an instance as knowing no case

### decl_type_set

```mach
pub fun decl_type_set(sc: *SemaContext, did: mach.front.ast.id.DeclId, ty: mach.type.kind.TypeId)
```

the type the walk gives declaration `did`, recorded in its frame when the frame is not the
module's own typing. a binding's or function's type is checked against a logical-addressing target

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `did` | the declaration |
| `ty` | its type |

### walk_binds_values

```mach
pub fun walk_binds_values(sc: *SemaContext) bool
```

the walk is typing a value or pack instance, so the comptime parameters or the pack count of
the function it instantiates are bound

### walk_binds_pack

```mach
pub fun walk_binds_pack(sc: *SemaContext) bool
```

the walk is typing a pack instance, so the pack's element types are bound

### gate_set

```mach
pub fun gate_set(sc: *SemaContext, cond: mach.front.ast.id.ExprId, active: bool)
```

the verdict the walk gives a comptime gate in its frame

### foreign_scalar

```mach
pub fun foreign_scalar(sc: *SemaContext, sym: *mach.front.resolve.Symbol) opt[mach.front.sema.product.TypeExport]
```

the public type of the foreign `val` `sym` with the scalar its module bound it to, none for one
whose module publishes no scalar for it: an array, record or case constant, and one with no
compile-time value

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `sym` | a module-level `val` another module declares |
| **returns** | its public type and constant, none when it holds no scalar |

### element_type_for

```mach
pub fun element_type_for(sc: *SemaContext, sym: *mach.front.resolve.Symbol) mach.type.kind.TypeId
```

the type the open frame gives a `$each` variable that stands for an element, of a pack or of a
constant array

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `sym` | the symbol |
| **returns** | the element's type, TYPE_NIL for any other symbol, a field or case descriptor among them, and for a variable no frame has bound |

### decl_type_for

```mach
pub fun decl_type_for(sc: *SemaContext, sym: *mach.front.resolve.Symbol) mach.type.kind.TypeId
```

the type of the binding `sym` names: a parameter's, a type parameter's, this module's
declaration's, or the public type a foreign one's module publishes

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `sym` | the symbol |
| **returns** | the type, or TYPE_ERROR when none can be had, which fails the phase as internal |

### expr_in_view

```mach
pub fun expr_in_view(sc: *SemaContext, eid: mach.front.ast.id.ExprId) bool
```

whether expression `eid` lies in this view's syntax. one past it records an internal failure

### decl_in_view

```mach
pub fun decl_in_view(sc: *SemaContext, did: mach.front.ast.id.DeclId) bool
```

whether declaration `did` lies in this view's syntax. one past it records an internal failure

### reading

```mach
pub fun reading(sc: *SemaContext) mach.front.sema.binding.Reading
```

the frame a walk reads the bindings `$if` arms leave open in. outside a body nothing has decided
its arms, and a name reads as if none bound it

### expr_symbol

```mach
pub fun expr_symbol(sc: *SemaContext, eid: mach.front.ast.id.ExprId) mach.front.resolve.SymbolId
```

the symbol id expression `eid` names in the walk's frame, or the sentinel resolution left for
it: SYMBOL_NIL for a view with no resolution and an expression outside it

### type_symbol

```mach
pub fun type_symbol(sc: *SemaContext, tid: mach.front.ast.id.TypeId) mach.front.resolve.SymbolId
```

the symbol id type node `tid` names in the walk's frame, as `expr_symbol` answers for an expression

### symbol_for_expr

```mach
pub fun symbol_for_expr(sc: *SemaContext, eid: mach.front.ast.id.ExprId) opt[*mach.front.resolve.Symbol]
```

the symbol an expression names, none when it names none

### comptime_ident_kind

```mach
pub fun comptime_ident_kind(sc: *SemaContext, eid: mach.front.ast.id.ExprId) mach.front.comptime.capability.NameKind
```

what expression `eid` names, as a comptime evaluation reads it: no symbol, a binding that only
has a value at run time, a comptime parameter or `$each` loop variable, or a declaration

| Parameter | |
| :--- | :--- |
| `sc` | the walk, nil for none |
| `eid` | the expression |
| **returns** | NAME_NONE for no walk, a nil expression or one that names nothing, else its kind |

### symbol_for_type

```mach
pub fun symbol_for_type(sc: *SemaContext, tid: mach.front.ast.id.TypeId) opt[*mach.front.resolve.Symbol]
```

the symbol a type names, none when it names none

### laying_of

```mach
pub fun laying_of(sc: *SemaContext) *mach.type.query.extent.Laying
```

what the build lays its types out by, nil where it opened no target

### report

```mach
pub fun report(sc: *SemaContext, k: mach.base.diagnostic.kind.Kind, span: mach.base.source.Span, message: str)
```

a diagnostic of kind `k`. only an error rejects the module, a warning leaves it accepted

### refuse_nesting

```mach
pub fun refuse_nesting(sc: *SemaContext, span: mach.base.source.Span)
```

the walkers recurse as deep as the input nests, on frames larger than the parser's, so
each asks for stack before it descends and refuses the node it stands on. a silent walk
refuses aloud too: the nesting stops every walk alike, so no probe may read it as an answer

### refuse

```mach
pub fun refuse(sc: *SemaContext, span: mach.base.source.Span, f: mach.base.fail.Fail)
```

a failure a walker without a diagnostic store returned, reported against `span`: a
refusal of the input under its own kind, any other failure as internal

### check_handle_in_array

```mach
pub fun check_handle_in_array(sc: *SemaContext, ty: mach.type.kind.TypeId, span: mach.base.source.Span)
```

report a handle held as an array element of `ty`, unless a pointer chain over the handle
already draws its own diagnostic

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `ty` | the type checked |
| `span` | where the error is reported |

### report_internal

```mach
pub fun report_internal(sc: *SemaContext, span: mach.base.source.Span, f: mach.base.fail.Fail)
```

fail the phase internally with `f`, a defect met at `span` of the syntax in view. a failure
that names a place of its own keeps it

### report_note

```mach
pub fun report_note(sc: *SemaContext, k: mach.base.diagnostic.kind.Kind, span: mach.base.source.Span, message: str, note: str)
```

a diagnostic of kind `k` with a note attached, nothing in a silent walk. only an error
rejects the module

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `k` | the diagnostic kind |
| `span` | where it is reported |
| `message` | its message |
| `note` | the note attached, nil for none |

### report_related

```mach
pub fun report_related(sc: *SemaContext, k: mach.base.diagnostic.kind.Kind, span: mach.base.source.Span, message: str, at: mach.base.source.Location, label: str)
```

a diagnostic of kind `k` that points at the related place `at` under `label`, nothing in a
silent walk. only an error rejects the module

### text

```mach
pub fun text(sc: *SemaContext, fmt: str, args: ...) opt[str]
```

`fmt` formatted with `args`, owned by the caller and released with `text_free`. a refused
format fails the phase as an internal failure and gives none

### text_free

```mach
pub fun text_free(sc: *SemaContext, t: str)
```

release a text that `text` returned

### reportf

```mach
pub fun reportf(sc: *SemaContext, k: mach.base.diagnostic.kind.Kind, span: mach.base.source.Span, fmt: str, args: ...)
```

a diagnostic whose message is `fmt` formatted with `args`. a refused format fails the
phase as an internal failure, here and nowhere else

### field_table_stage

```mach
pub fun field_table_stage(sc: *SemaContext, additional: u32) res[u32, mach.base.fail.Fail]
```

reserve room for `additional` entries in the type store's staged field table

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `additional` | how many entries are about to be pushed |
| **returns** | the index the staged entries start at, or the failure |

### field_table_stage_push_entry

```mach
pub fun field_table_stage_push_entry(sc: *SemaContext, entry: mach.type.field.Entry) err[mach.base.fail.Fail]
```

push one entry onto the type store's staged field table

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `entry` | the field entry |
| **returns** | the failure when the push cannot be made |

### field_table_publish

```mach
pub fun field_table_publish(sc: *SemaContext, ty: mach.type.kind.TypeId, fields_start: u32, fields_len: u32) err[mach.base.fail.Fail]
```

publish `fields_len` staged entries from `fields_start` as the field table of type `ty`

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `ty` | the record, union or tag type |
| `fields_start` | the first staged entry |
| `fields_len` | how many entries |
| **returns** | the failure when the table cannot be published |

### field_table_for

```mach
pub fun field_table_for(sc: *SemaContext, ty: mach.type.kind.TypeId) opt[*FieldTable]
```

the field table published for type `ty`, none when it has none

### field_lookup

```mach
pub fun field_lookup(sc: *SemaContext, ty: mach.type.kind.TypeId, name: mach.base.intern.StrId) opt[mach.type.kind.TypeId]
```

the type of field `name` of type `ty`

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `ty` | the record, union or tag type |
| `name` | the field or case name |
| **returns** | the field's type, nil for a case with no payload, none when `ty` has no field table or no such field |

### field_index

```mach
pub fun field_index(sc: *SemaContext, ft: *FieldTable, name: mach.base.intern.StrId, from: u32) opt[u32]
```

the position of field `name` in table `ft`, looked for from position `from` on and then from
the first: a literal mostly names its fields in declaration order

### type_store

```mach
pub fun type_store(sc: *SemaContext) *mach.type.TypeInterner
```

the type store a comptime evaluation inside this walk reads

### resolve_type_comparison_operand

```mach
pub fun resolve_type_comparison_operand(sc: *SemaContext, eid: mach.front.ast.id.ExprId) res[opt[u32], mach.front.comptime.failure.EvalFail]
```

the type of an operand of a type comparison, none when the walk has no typing of it

### resolve_module_member_const

```mach
pub fun resolve_module_member_const(sc: *SemaContext, eid: mach.front.ast.id.ExprId) res[opt[mach.front.comptime.value.CTValue], mach.front.comptime.failure.EvalFail]
```

the value of a module member constant an expression names, none when it names none or the walk
has no resolution

### own_nominal_declaration

```mach
pub fun own_nominal_declaration(sc: *SemaContext, nominal: *mach.type.Type) res[mach.front.ast.id.DeclId, mach.base.fail.Fail]
```

the declaration of a record, union or tag type that this view's module declares

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `nominal` | the nominal type |
| **returns** | the declaration, or a failure when the walk has no resolution, the type belongs to another module or file, or its name is absent or ambiguous in this module |

### declared_interface

```mach
pub fun declared_interface(sc: *SemaContext, origin: mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail]
```

what module `origin` declares, as typing its signatures left it: each declaration with its flags
and parameters, and no constant's value

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `origin` | the module |
| **returns** | its interface, or the failure to read it, already recorded in the status |

### valued_interface

```mach
pub fun valued_interface(sc: *SemaContext, origin: mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail]
```

the interface module `origin` published once its bodies were typed, which holds what its
constants are worth

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `origin` | the module |
| **returns** | its interface, or the failure to read it, already recorded in the status |

### declaration_named

```mach
pub fun declaration_named(sc: *SemaContext, iface: *mach.front.sema.interface.Interface, sym: *mach.front.resolve.Symbol) res[*mach.front.sema.interface.Declaration, mach.base.fail.Fail]
```

the declaration of the foreign symbol `sym` in its module's interface

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `iface` | the interface of the module that declares it |
| `sym` | the symbol |
| **returns** | its declaration there, or the failure to find it, already recorded in the status |

### each_set

```mach
pub fun each_set(sc: *SemaContext, sid: mach.front.ast.id.StmtId, array: mach.front.comptime.value.CTValue)
```

the constant array the `$each` at `sid` reads in the walk's frame

### definition_ast

```mach
pub fun definition_ast(sc: *SemaContext, origin: mach.session.module.ModuleId) *mach.front.ast.Ast
```

the syntax of module `origin`, nil when it cannot be had, the reason recorded in the status

### generic_owner_of_decl

```mach
pub fun generic_owner_of_decl(s: *mach.session.stores.Stores, a: *mach.front.ast.Ast, origin: mach.session.module.ModuleId,
    decl_id: mach.front.ast.id.DeclId) res[mach.type.GenericOwner, mach.base.fail.Fail]
```

the identity a declaration's type parameters carry (type.TypeGenericParam owner
fields): the one key both interning a parameter and substituting for it use

### generic_param_type_for

```mach
pub fun generic_param_type_for(sc: *SemaContext, sym: *mach.front.resolve.Symbol) mach.type.kind.TypeId
```

the type parameter `sym` names, under the instance's substitution

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `sym` | a type parameter symbol |
| **returns** | the parameter type, or what the instance binds it to, or TYPE_ERROR when its declaring syntax or owner cannot be had, which is recorded in the status |

### inferred_len_of

```mach
pub fun inferred_len_of(sc: *SemaContext, tid: mach.front.ast.id.TypeId) u64
```

the length inferred for the `[_]` array of type node `tid`

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `tid` | the type node |
| **returns** | the length, or INFERRED_LEN_NONE when none was inferred or the view keeps no lengths |

### set_inferred_len

```mach
pub fun set_inferred_len(sc: *SemaContext, tid: mach.front.ast.id.TypeId, len: u64)
```

record `len` as the length inferred for the `[_]` array of type node `tid`, nothing when the
view keeps no lengths. running out of memory fails the phase as internal

### record_embed_path

```mach
pub fun record_embed_path(sc: *SemaContext, path_id: mach.base.intern.StrId) err[mach.base.fail.Fail]
```

record `path_id` among the paths the module embeds, once each

| Parameter | |
| :--- | :--- |
| `sc` | the walk |
| `path_id` | the interned path |
| **returns** | the out-of-memory failure, which also fails the phase as internal |

### query_of

```mach
pub fun query_of(sc: *SemaContext) mach.type.query.Query
```

a question to the type store whose internal failures land in this context

### holds_secret

```mach
pub fun holds_secret(sc: *SemaContext, ty: mach.type.kind.TypeId) bool
```

whether a value of type `ty` holds a secret, which gives it no compile-time value

### recover

```mach
pub fun recover[T](sc: *SemaContext, r: res[T, mach.base.fail.Fail], recovery: T) T
```

the answer of a query asked where nothing is reported, or `recovery` once it failed. a refusal of
the input is one the annotation spelling the type reports, so it refuses the phase and says nothing,
and any other failure fails the phase as internal

### recover_at

```mach
pub fun recover_at[T](sc: *SemaContext, span: mach.base.source.Span, r: res[T, mach.base.fail.Fail], recovery: T) T
```

the answer of a query asked at `span`, or `recovery` once it failed: a refusal of the input
is reported there, and any other failure fails the phase as internal

### record_at

```mach
pub fun record_at(sc: *SemaContext, span: mach.base.source.Span, r: err[mach.base.fail.Fail])
```

the outcome of a query asked at `span` that answers nothing, reported as recover_at reports it

### query_settle

```mach
pub fun query_settle(sc: *SemaContext, q: *mach.type.query.Query, span: mach.base.source.Span)
```

a query built by query_of whose walk refused the input, reported at `span`. its internal failure
is this context's already

### record_eval_result

```mach
pub fun record_eval_result(sc: *SemaContext, r: res[mach.front.comptime.value.CTValue, mach.front.comptime.failure.EvalFail])
```

fail the phase as internal when a comptime evaluation failed internally, nothing otherwise

### attribute_string_arg

```mach
pub fun attribute_string_arg(sc: *SemaContext, attr: *mach.front.ast.decl.Attribute, ord: u32, kind: mach.base.diagnostic.kind.Kind, kind_msg: str) opt[str]
```

the string argument `ord` of an attribute evaluates to. one that is
not a constant expression is refused with `attribute.not_constant`, naming
the attribute, and a constant that is no string with `kind` and `kind_msg`

### require_constant_arg

```mach
pub fun require_constant_arg(sc: *SemaContext, attr: *mach.front.ast.decl.Attribute, ord: u32)
```

an integer argument that is not a constant expression is refused as one.
a question only a later phase answers, a layout or an instance, is left to it

### attribute_arg_span

```mach
pub fun attribute_arg_span(sc: *SemaContext, eid: mach.front.ast.id.ExprId, fallback: mach.base.source.Span) mach.base.source.Span
```

the span of attribute argument `eid`, or `fallback` when it cannot be read

### source_text_of

```mach
pub fun source_text_of(s: *mach.session.stores.Stores, a: *mach.front.ast.Ast) res[str, mach.base.fail.Fail]
```

the source text of the module `a` was parsed from

| Parameter | |
| :--- | :--- |
| `s` | the stores holding the sources |
| `a` | the syntax |
| **returns** | the text, which the session owns, or a failure when the source is not registered |

### is_global_binding

```mach
pub fun is_global_binding(kind: mach.front.ast.decl.DeclKind) bool
```

whether `kind` is a module `val` or `var`

### is_fun_or_global

```mach
pub fun is_fun_or_global(kind: mach.front.ast.decl.DeclKind) bool
```

whether `kind` is a function or a module `val` or `var`

