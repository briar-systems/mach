[mach](../README.md) / [lower](README.md) / **context**

# mach.lower.context

the state of one lowering, and the questions about it that every lowering walk asks

a `LowerContext` holds what its requests gave, the mirl module being built, the scope of the module
or template being read, the walk's locals, loops and `fin` blocks, and what the object has described,
means by its symbols and still has to lower. this module answers what is read from that state: the
scope entered and left, the walk's own stacks and exits, the source types of expressions and
declarations, what an imported module publishes, and the refusals. `mach.lower.setup` makes a context
and releases it, and the modules beside this one build on it

Source: [`src/lower/context.mach`](../../../src/lower/context.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md), [`mach.base.fail`](../base/fail.md), [`mach.base.float`](../base/float.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast`](../front/ast.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.comptime.capability`](../front/comptime/capability.md), [`mach.front.comptime.deep`](../front/comptime/deep.md), [`mach.front.comptime.scope`](../front/comptime/scope.md), [`mach.front.comptime.value`](../front/comptime/value.md), [`mach.front.resolve`](../front/resolve.md), [`mach.front.sema.binding`](../front/sema/binding.md), [`mach.front.sema.instance`](../front/sema/instance.md), [`mach.front.sema.interface`](../front/sema/interface.md), [`mach.front.sema.product`](../front/sema/product.md), [`mach.front.sema.template`](../front/sema/template.md), [`mach.lower.builder`](builder.md), [`mach.lower.linkage`](linkage.md), [`mach.lower.value`](value.md), [`mach.report.phase`](../report/phase.md), [`mach.session.module`](../session/module.md), [`mach.session.stores`](../session/stores.md), [`mach.target.assembled`](../target/assembled.md), [`mach.target.facts`](../target/facts.md), [`mach.type`](../type.md), [`mach.type.kind`](../type/kind.md), [`mach.type.query.extent`](../type/query/extent.md).

| Type | | |
| :--- | :--- | :--- |
| [`LoopFrame`](#loopframe) | `rec` | a loop the walk is inside, which `brk` and `cnt` branch out of |
| [`Machine`](#machine) | `rec` | the target lowering builds for: the tuple its modules are named for, the target mirl assembled from it, and the context the build's selection opened, none for a target with no baseline |
| [`FnInfo`](#fninfo) | `rec` | what the driver reads of a lowered module beside its mirl module: its name and, for each function of the module by index, what mach declared it as |
| [`Unit`](#unit) | `rec` | what mach keeps of a lowered module once its mirl module is compiled and gone: its name, the facts of its functions and the modules whose declarations its code refers to, ascending and each once, whose offers its compile may bind (compile/offer) |
| [`NormalObject`](#normalobject) | `rec` | a module's test object holds its tests and `#[testing]` declarations beside its normal object, which it never changes |
| [`Signed`](#signed) | `rec` | the function that stated a symbol of the unit first: an `ext fun` or a definition, its syntax and its declaration |
| [`Defines`](#defines) | `tag` | what the object defines under a symbol, from a declaration written where its name is |
| [`Definition`](#definition) | `rec` | the object's own definition of a symbol |
| [`Referral`](#referral) | `rec` | the object's first reference under a symbol to a declaration of a module it does not compile |
| [`Meaning`](#meaning) | `rec` | what the object means by a symbol: its own definition, or what another module declares |
| [`ModuleScope`](#modulescope) | `rec` | the module or template a lowering reads code from |
| [`Exposure`](#exposure) | `rec` | which private functions of one module code outside the module's unit may name (mach.lower.naming) |
| [`ForeignScope`](#foreignscope) | `rec` | the comptime scope this lowering reads another module's code in, kept one per module |
| [`SpecClaim`](#specclaim) | `rec` | the `#[gpu.spec]` var that claims a specialization id: the module that declares it, its declaration there and its qualified name |
| [`EachElement`](#eachelement) | `rec` | the element of a constant array a `$each` loop variable names: the array's expression and the element's index in it, where the element is stored |
| [`Fin`](#fin) | `rec` | an open `fin` block and the `$each` copy it was opened in |
| [`ScopeMark`](#scopemark) | `rec` | what scope_enter hands back for the matching scope_leave |
| [`ClassCopy`](#classcopy) | `rec` | a copy of a function whose pointer parameters take the classes its call sites pass, lowered into this module once the module's own declarations are |
| [`Entry`](#entry) | `rec` | an entry of a function under the other convention, made for a function named across the convention line, its body a call of the function, lowered into this module once the module's own declarations are |
| [`Defining`](#defining) | `tag` | how an instance's definition is bound in an object that holds it |
| [`Held`](#held) | `tag` | where the definition of an instance the object's code reaches is |
| [`Reached`](#reached) | `rec` | an instance the object's code reaches, as a set being read names it: the set and its id there |
| [`InstanceReader`](#instancereader) | `rec` | how lowering reads an instance: the instance product of the instance a set names, which the reader's owner keeps alive for the lowering's life, and where its definition is when no constant-time code calls it |
| [`LowerRequest`](#lowerrequest) | `rec` | what one lowering of a module is asked to do and what it reads, made by request |
| [`Pointee`](#pointee) | `rec` | what a debug pointer declared in the module points at, described once every value is |
| [`Described`](#described) | `rec` | the debug types the object describes, kept by `mach.lower.debug` |
| [`Symbols`](#symbols) | `rec` | what the object knows each symbol by |
| [`Queued`](#queued) | `rec` | what the walks asked to have lowered after the modules' own declarations, each in the order asked |
| [`FunctionState`](#functionstate) | `rec` | reset by value at every function boundary |
| [`FunctionBuffers`](#functionbuffers) | `rec` | per-function collections retain capacity across the unit |
| [`LowerContext`](#lowercontext) | `rec` | the state of one lowering: what its request gave, the mirl module and its builder, the scope being read, and the walk's locals, loops, `fin` blocks and per-function state |
| [`Declared`](#declared) | `rec` | a module-level declaration as the interface of its module describes it |
| [`Waiting`](#waiting) | `rec` | a local declared with no initializer, lowered as its declaration at the statement `at`, the assignment `NAME = init` that is the first statement of its block to name it |

| Functions | |
| :--- | :--- |
| [`machine_of`](#machine_of) | the machine of a target the owners assembled, borrowing it |
| [`unit_init`](#unit_init) | an empty unit named `name`, its facts held in `a` |
| [`unit_dnit`](#unit_dnit) | release a unit's facts |
| [`module_init`](#module_init) | an empty mirl module in `a`, built for the machine's target and stated as mach's |
| [`fn_info`](#fn_info) | the facts of function `f` of a unit, none past its functions |
| [`normal_defines`](#normal_defines) | lowering the test object, which declares `name` because the normal object defines it |
| [`function_state`](#function_state) | the state of a function about to be built |
| [`scope_nil`](#scope_nil) | the scope of no module, which a lowering holds before it enters one |
| [`module_scope`](#module_scope) | the scope of a module lowered from its own syntax tree and sema's results |
| [`origin_scope`](#origin_scope) | the scope another module's template is read in: the copy its interface publishes, with a comptime scope over its constants that this lowering owns, so what an instance binds stays here |
| [`request`](#request) | a lowering request for one module, checked for every reader and table it needs |
| [`scope_enter`](#scope_enter) | read code from `next` until the matching scope_leave, keeping the current scope |
| [`scope_leave`](#scope_leave) | return to the scope the matching scope_enter left |
| [`each_element_of`](#each_element_of) | the element the innermost `$each` loop variable `name` names |
| [`pack_elem_ordinal`](#pack_elem_ordinal) | the ordinal of the pack element a `$each` loop variable `sid` names, none for any other symbol |
| [`is_pointer_type`](#is_pointer_type) | whether `tid` is a pointer, typed or not |
| [`member_base_type`](#member_base_type) | the record, union or tag a member of the object `obj_eid` is a member of: the object's type, or what it points at, its secret qualifier stripped |
| [`interface_of`](#interface_of) | the interface of the module `origin`: the one the lowering module published, or an import's |
| [`foreign`](#foreign) | whether `sym` names a binding a module other than the one in scope declares |
| [`declared_at`](#declared_at) | the declaration `decl` of module `origin`, as its module's interface describes it |
| [`declared`](#declared-1) | the declaration `sym` names: one of the module in scope by its id, or another module's by its kind and canonical name |
| [`declared_named`](#declared_named) | the one declaration of `kind` the module `origin` defines under `canon` |
| [`declared_scalar`](#declared_scalar) | the scalar a module `val` holds, none when it holds no constant or an aggregate |
| [`internal`](#internal) | fail the lowering internally with `f`, a defect met at the node the lowering stands on |
| [`report_gate`](#report_gate) | reject the input with a diagnostic at `span` of the module in scope |
| [`refuse_nesting`](#refuse_nesting) | the lowering recurses as deep as the input nests, on frames far larger than the checks before it, so each walk asks for stack before it descends and refuses the node it stands on |
| [`refuse_type_nesting`](#refuse_type_nesting) | the same refusal of a walk over a type, which has no place of its own, at the node the lowering stands on |
| [`refuse`](#refuse) | a failure a walk with no place of its own returned: a refusal of the input is reported under its own kind at the node the lowering stands on |
| [`refuse_at`](#refuse_at) | the same at `span`, the declaration whose walk returned it |
| [`report_here`](#report_here) | report `message` as `k` at the node the lowering stands on, and give the failure of the phase |
| [`host_space`](#host_space) | the address space a value's layout is read in where the program asks of it |
| [`begin_function`](#begin_function) | reuse the buffers and start a fresh function |
| [`bind_local`](#bind_local) | bind a local to `v`, the stack slot it lives in, in place of any direct binding |
| [`binds_direct`](#binds_direct) | whether a local of source type `tid`, held in `ir`, is bound to its value and has no slot: a scalar that holds no secret, or an aggregate held whole, which nothing stores to, takes the address of or names in an asm block, and, for an aggregate, whose parts nothing writes or takes the address of |
| [`holds_whole`](#holds_whole) | whether a value of source type `tid`, held in the aggregate `ir`, is held whole, a mirl value with no storage: a record, tag or union of at most two pointer widths that holds no secret, is neither volatile nor coherent and has no array or vector in it, so each of its members is reached by a constant path, on a target whose memory a value's bytes can be reinterpreted in |
| [`returns_whole`](#returns_whole) | whether the function being lowered returns an aggregate held whole, which its returns pass to its one exit as the exit's parameter |
| [`bind_direct`](#bind_direct) | bind a local to the value it is |
| [`lookup_direct`](#lookup_direct) | the value a local bound by bind_direct is |
| [`lookup_local`](#lookup_local) | the stack slot a local bound by bind_local lives in |
| [`push_loop`](#push_loop) | enter a loop whose `cnt` branches to `header` and `brk` to `exit` |
| [`pop_loop`](#pop_loop) | leave the innermost loop, nothing when none is open |
| [`current_loop`](#current_loop) | the innermost loop |
| [`push_fin`](#push_fin) | open a `fin` block where the walk stands, run when the walk leaves its enclosing block |
| [`fin_count`](#fin_count) | how many `fin` blocks are open |
| [`fin_at`](#fin_at) | the `fin` block opened `i`th, counting from the outermost |
| [`pop_fins_to`](#pop_fins_to) | close every `fin` block opened after `mark` |
| [`wait_for`](#wait_for) | hold the declaration `w` until its assignment is lowered |
| [`waiting_at`](#waiting_at) | the declaration waiting for the statement `sid`, no longer waiting once given |
| [`mark_zeroed`](#mark_zeroed) | note that the pointer local `slot` holds the `nil` its declaration wrote |
| [`zeroed`](#zeroed) | whether `slot` is a pointer local that holds the `nil` its declaration wrote |
| [`scope_count`](#scope_count) | how many locals' storage has begun and not ended |
| [`end_scopes_from`](#end_scopes_from) | the storage of each local begun since `mark` ended, the latest first, where control still reaches |
| [`pop_scopes_to`](#pop_scopes_to) | forget every local begun after `mark`, whose storage its block's exits have ended |
| [`ptr_or_none`](#ptr_or_none) | the pointer type, which every address is held in |
| [`builder_state`](#builder_state) | the first refusal the builder met, which every builder call after it skips |
| [`storage_align`](#storage_align) | the alignment a value held in `ir` is stored at: the target's layout of `ir`, which states a decorated record's alignment and packing |
| [`leave`](#leave) | return `v` from the function, none for no value |
| [`emit_exit`](#emit_exit) | write the one exit the function's returns branch to, where it has one |
| [`guard_case_of`](#guard_case_of) | the case sema found a live guard fixes of the tag place `eid` read whole (`sema.guard.record_case`), in the frame the code is read through: an instance's or an iteration's frame records its own, and the module's own code is read from the module's table |
| [`result_slot`](#result_slot) | the slot an aggregate result of the function being lowered is built in and returned from: one for every return, so the result is built where the caller receives it, made on first ask |
| [`block_terminated`](#block_terminated) | whether the block being built already ends |
| [`is_void_ir`](#is_void_ir) | whether the mirl type `tid` is no type, as a function with no result returns |
| [`expr_type_of`](#expr_type_of) | an expression's type as the frame the code is read through decided it, else the template's under the instance's substitution, so inside an instance it is never the template's own |
| [`expr_float_format`](#expr_float_format) | the float format of expression `eid`'s type, a secret one's base |
| [`expr_expected`](#expr_expected) | what the source type of an expression reads it at when comptime evaluates it |
| [`type_float_format`](#type_float_format) | the float format of the source type `tid`, a secret one's base, FORMAT_NONE for a type that is no float |
| [`expr_is_secret`](#expr_is_secret) | whether expression `eid`'s type is outermost secret |
| [`type_is_secret`](#type_is_secret) | whether the source type `tid` is outermost secret |
| [`type_contains_secret`](#type_contains_secret) | whether a value of the source type `tid` holds a secret in any of its own bytes |
| [`substitute_type`](#substitute_type) | a template's type as the instance being lowered holds it, applied once where a type is read from sema's tables, so every type the lowering passes on is already the instance's |
| [`type_resolved_of`](#type_resolved_of) | the source type the type node `tid` names where the code is read: a frame's own where its comptime bindings size the node, else the template's under the instance's substitution |
| [`decl_type_of`](#decl_type_of) | the source type of declaration `did`, as the frame the code is read through decided it, else the template's under the instance's substitution |
| [`instance_id_of_call`](#instance_id_of_call) | the index in the set being read of the instance sema decided the call or generic reference `eid` names, in the frame the code is read through |
| [`instance_link_name`](#instance_link_name) | the symbol an instance is emitted and referenced under |
| [`gate_of`](#gate_of) | the verdict sema gave a statement gate in the frame the code is read through |
| [`each_array`](#each_array) | the published value of the array sema typed the `$each` at `stmt` over, in the frame the code is read through |
| [`iteration_frame`](#iteration_frame) | the frame of iteration `index` of the `$each` at `stmt` under the current frame |
| [`reading`](#reading) | the frame the code in scope is read through, which decides the bindings `$if` arms leave open |
| [`expr_symbol_of`](#expr_symbol_of) | the symbol name resolution bound expression `eid` to, rejecting the phase for a rejected one |
| [`module_source`](#module_source) | the source of the module in scope, read when the scope was made |
| [`symbol_of`](#symbol_of) | the symbol `sid` of the module in scope |
| [`named_by_others`](#named_by_others) | whether code outside the module in scope may name its `pub` function `did`: so unless the request lowering that module carries the build's reading of every module (compile/named) and it finds no other module naming it |
| [`lowers_own_scope`](#lowers_own_scope) | whether the module in scope is one this lowering defines, so its private functions are this unit's own |
| [`building_constant_time`](#building_constant_time) | the function being built requires constant time |

---

## Types

### LoopFrame

```mach
pub rec LoopFrame {
    header:      mirl.ir.id.Block;
    exit:        mirl.ir.id.Block;
    fin_depth:   u32;
    scope_depth: u32;
    temps:       usize;
}
```

a loop the walk is inside, which `brk` and `cnt` branch out of

| Field | Type | |
| :--- | :--- | :--- |
| `header` | `mirl.ir.id.Block` | the block `cnt` branches to |
| `exit` | `mirl.ir.id.Block` | the block `brk` branches to |
| `fin_depth` | `u32` | the `fin` blocks open when the loop began, which a jump out of it runs down to |
| `scope_depth` | `u32` | the locals whose storage had begun when the loop began, whose storage a jump out of it does not end |
| `temps` | `usize` | the temporaries begun when the loop began, whose storage a jump out of it does not end |

### Machine

```mach
pub rec Machine {
    tuple:    mirl.ir.module.Tuple;
    added:    Slice[str];
    target:   *mirl.target.record.Target;
    ctx:      opt[*masc.core.state.Context];
    slots:    u32;
    directed: bool;
    sealed:   *mink.model.symbol.Visibility;
    merges:   bool;
}
```

the target lowering builds for: the tuple its modules are named for, the target mirl
assembled from it, and the context the build's selection opened, none for a target with
no baseline

| Field | Type | |
| :--- | :--- | :--- |
| `tuple` | `mirl.ir.module.Tuple` | what its modules are named for |
| `added` | `Slice[str]` | the extensions the build adds over the tuple's instruction set, which its modules state |
| `target` | `*mirl.target.record.Target` | the target mirl assembled |
| `ctx` | `opt[*masc.core.state.Context]` | the context the build's selection opened, none for a target with no baseline |
| `slots` | `u32` | the address space the target's frame slots live in |
| `directed` | `bool` | the format exports only what export directives name |
| `sealed` | `*mink.model.symbol.Visibility` | the visibility an exported definition no load may preempt takes |
| `merges` | `bool` | the target's objects hold merged definitions (mink.model.merged) |

### FnInfo

```mach
pub rec FnInfo {
    name:     mach.base.intern.StrId;
    line:     u32;
    test:     bool;
    noreturn: bool;
    defined:  bool;
    at:       mach.base.source.Location;
}
```

what the driver reads of a lowered module beside its mirl module: its name and, for
each function of the module by index, what mach declared it as

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the function's name |
| `line` | `u32` | its source line, 0 where none is stated |
| `test` | `bool` | a test, run by the dispatcher under `name` |
| `noreturn` | `bool` | it never returns, so falling off its end is unreachable |
| `defined` | `bool` | the module gives it a body |
| `at` | `mach.base.source.Location` | where the module defines it, its name in the source declaring it, which an instance's generic is, nowhere for one the module only declares |

### Unit

```mach
pub rec Unit {
    name:     mach.base.intern.StrId;
    fns:      std.collections.vector.Vector[FnInfo];
    referred: std.collections.vector.Vector[mach.session.module.ModuleId];
}
```

what mach keeps of a lowered module once its mirl module is compiled and gone: its name, the facts of its functions
and the modules whose declarations its code refers to, ascending and each once, whose offers its compile may bind
(compile/offer). an instance's code may refer to a module the unit does not import

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the module's name |
| `fns` | `std.collections.vector.Vector[FnInfo]` | the facts of its functions, by index |
| `referred` | `std.collections.vector.Vector[mach.session.module.ModuleId]` | the modules whose declarations its code refers to |

### NormalObject

```mach
pub rec NormalObject {
    defined: std.collections.map.Map[mach.base.intern.StrId, bool];
}
```

a module's test object holds its tests and `#[testing]` declarations beside its
normal object, which it never changes. every definition the normal object already
holds is declared in the test object instead, so each symbol has one definition

| Field | Type | |
| :--- | :--- | :--- |
| `defined` | `std.collections.map.Map[mach.base.intern.StrId, bool]` | the global symbols the normal object defines |

### Signed

```mach
pub rec Signed {
    a:    *mach.front.ast.Ast;
    decl: mach.front.ast.id.DeclId;
    sem:  mach.type.kind.TypeId;
}
```

the function that stated a symbol of the unit first: an `ext fun` or a definition, its syntax
and its declaration

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*mach.front.ast.Ast` | the syntax that declares it |
| `decl` | `mach.front.ast.id.DeclId` | its declaration |
| `sem` | `mach.type.kind.TypeId` | its function type |

### Defines

```mach
pub tag Defines: u8 {
    declaration;
    default;
    instance;
    copy;
    testing;
}
```

what the object defines under a symbol, from a declaration written where its name is. a `#[weak]` default is
replaced at link by the definition another module gives, so it is not the module's meaning of the symbol

| Case | Payload | |
| :--- | :--- | :--- |
| `declaration` |  | the declaration itself |
| `default` |  | a `#[weak]` default |
| `instance` |  | an instance of it |
| `copy` |  | a class copy of it |
| `testing` |  | a test |

### Definition

```mach
pub rec Definition {
    at:     mach.base.source.Location;
    module: mach.base.intern.StrId;
    what:   Defines;
}
```

the object's own definition of a symbol

| Field | Type | |
| :--- | :--- | :--- |
| `at` | `mach.base.source.Location` | where the declaration it is made from writes its name |
| `module` | `mach.base.intern.StrId` | the qualified name of the module that writes it |
| `what` | `Defines` | what the object makes of the declaration |

### Referral

```mach
pub rec Referral {
    at:     mach.base.source.Location;
    origin: mach.session.module.ModuleId;
    decl:   mach.front.ast.id.DeclId;
}
```

the object's first reference under a symbol to a declaration of a module it does not compile

| Field | Type | |
| :--- | :--- | :--- |
| `at` | `mach.base.source.Location` | where the reference is |
| `origin` | `mach.session.module.ModuleId` | the module that declares it |
| `decl` | `mach.front.ast.id.DeclId` | the declaration |

### Meaning

```mach
pub rec Meaning {
    defined:  opt[Definition];
    referred: opt[Referral];
}
```

what the object means by a symbol: its own definition, or what another module declares

| Field | Type | |
| :--- | :--- | :--- |
| `defined` | `opt[Definition]` | the object's own definition |
| `referred` | `opt[Referral]` | its first reference to another module's declaration |

### ModuleScope

```mach
pub rec ModuleScope {
    a:           *mach.front.ast.Ast;
    source:      str;
    fqn:         mach.base.intern.StrId;
    own_module:  mach.session.module.ModuleId;
    own_stable:  mach.session.module.StableModuleId;
    typing:      mach.front.sema.template.Typing;
    iface:       *mach.front.sema.interface.Interface;
    rr:          *mach.front.resolve.ResolveResult;
    env:         mach.front.comptime.scope.ComptimeEnv;
    ctx:         *mach.front.comptime.scope.ComptimeCtx;
    subst:       *mach.type.kind.TypeId;
    subst_len:   u32;
    subst_owner: mach.type.GenericOwner;
    instances:   *mach.front.sema.instance.Set;
    # the typing frame of the instance set its code is read through: a module's own typing,
    # an instance's, or one of their iterations. NONE for another module's code read outside
    # an instance or a class copy
    frame: u32;
}
```

the module or template a lowering reads code from

| Field | Type | |
| :--- | :--- | :--- |
| `a` | `*mach.front.ast.Ast` | its syntax tree |
| `source` | `str` | its source text |
| `fqn` | `mach.base.intern.StrId` | its qualified name |
| `own_module` | `mach.session.module.ModuleId` | its module id |
| `own_stable` | `mach.session.module.StableModuleId` | its stable module id |
| `typing` | `mach.front.sema.template.Typing` | sema's types of its expressions, type nodes and declarations |
| `iface` | `*mach.front.sema.interface.Interface` | the interface it publishes |
| `rr` | `*mach.front.resolve.ResolveResult` | its name resolution |
| `env` | `mach.front.comptime.scope.ComptimeEnv` | the comptime environment its constants are read in |
| `ctx` | `*mach.front.comptime.scope.ComptimeCtx` | its comptime context |
| `subst` | `*mach.type.kind.TypeId` | the type arguments an instance substitutes, nil for none |
| `subst_len` | `u32` | how many there are |
| `subst_owner` | `mach.type.GenericOwner` | the generic whose parameters they stand for |
| `instances` | `*mach.front.sema.instance.Set` | the instance set holding the frames of its own typing, frame 0 the module's |
| `frame` | `u32` | the typing frame, described in place |

### Exposure

```mach
pub rec Exposure {
    module:  mach.session.module.ModuleId;
    exposed: std.collections.vector.Vector[bool];
}
```

which private functions of one module code outside the module's unit may name (mach.lower.naming)

| Field | Type | |
| :--- | :--- | :--- |
| `module` | `mach.session.module.ModuleId` | the module |
| `exposed` | `std.collections.vector.Vector[bool]` | per declaration of its tree, by index, whether code outside its unit may name it |

### ForeignScope

```mach
pub rec ForeignScope {
    origin: mach.session.module.ModuleId;
    ctx:    *mach.front.comptime.scope.ComptimeCtx;
}
```

the comptime scope this lowering reads another module's code in, kept one per module

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.ModuleId` | the module |
| `ctx` | `*mach.front.comptime.scope.ComptimeCtx` | its comptime context |

### SpecClaim

```mach
pub rec SpecClaim {
    origin: mach.session.module.ModuleId;
    decl:   mach.front.ast.id.DeclId;
    name:   str;
}
```

the `#[gpu.spec]` var that claims a specialization id: the module that declares it, its
declaration there and its qualified name

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.ModuleId` | the module that declares the var |
| `decl` | `mach.front.ast.id.DeclId` | its declaration there |
| `name` | `str` | its qualified name |

### EachElement

```mach
pub rec EachElement {
    name:  mach.base.intern.StrId;
    array: mach.front.ast.id.ExprId;
    index: u32;
}
```

the element of a constant array a `$each` loop variable names: the array's expression and the
element's index in it, where the element is stored

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `mach.base.intern.StrId` | the loop variable's name |
| `array` | `mach.front.ast.id.ExprId` | the array's expression |
| `index` | `u32` | the element's index in it |

### Fin

```mach
pub rec Fin {
    body:     mach.front.ast.id.StmtId;
    frame:    u32;
    bindings: u32;
    elements: usize;
    scope:    opt[mirl.ir.debug.record.Scope];
}
```

an open `fin` block and the `$each` copy it was opened in. an exit from a copy further in runs it too, where its body
still reads the loop variables of its own copy

| Field | Type | |
| :--- | :--- | :--- |
| `body` | `mach.front.ast.id.StmtId` | the block's statement |
| `frame` | `u32` | the frame sema typed the copy in |
| `bindings` | `u32` | how many comptime bindings the copy sees |
| `elements` | `usize` | how many `$each` array elements the copy sees |
| `scope` | `opt[mirl.ir.debug.record.Scope]` | the debug scope of the source block that opened it |

### ScopeMark

```mach
pub rec ScopeMark {
    owner:      ptr;
    depth:      u32;
    generation: u64;
    parent:     u64;
}
```

what scope_enter hands back for the matching scope_leave

| Field | Type | |
| :--- | :--- | :--- |
| `owner` | `ptr` | the context that made it |
| `depth` | `u32` | the scope stack's depth after the enter |
| `generation` | `u64` | the enter's generation, unique within the context |
| `parent` | `u64` | the generation of the enclosing enter, 0 for none |

### ClassCopy

```mach
pub rec ClassCopy {
    origin:   mach.session.module.ModuleId;
    decl:     mach.front.ast.id.DeclId;
    name:     mach.base.intern.StrId;
    sig:      Type;
    instance: u32;
    set:      *mach.front.sema.instance.Set;
}
```

a copy of a function whose pointer parameters take the classes its call sites pass,
lowered into this module once the module's own declarations are

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.ModuleId` | the module that declares the function |
| `decl` | `mach.front.ast.id.DeclId` | its declaration there |
| `name` | `mach.base.intern.StrId` | the copy's linkage name, the function's own with the classes it takes |
| `sig` | `Type` | the copy's signature |
| `instance` | `u32` | the instance of `set` the copy is of, sema_instance.NONE for a plain function |
| `set` | `*mach.front.sema.instance.Set` | the instance set whose frames the code asking for the copy was read through |

### Entry

```mach
pub rec Entry {
    function: u32;
    callee:   mach.lower.value.Value;
    sig:      Type;
}
```

an entry of a function under the other convention, made for a function named across the convention line, its
body a call of the function, lowered into this module once the module's own declarations are

| Field | Type | |
| :--- | :--- | :--- |
| `function` | `u32` | the entry, a function of the module |
| `callee` | `mach.lower.value.Value` | the function it calls, as the call names it |
| `sig` | `Type` | the function's own signature, the call's |

### Defining

```mach
pub tag Defining: u8 {
    local;
    instance;
    merged: u64;
    shared: u64;
}
```

how an instance's definition is bound in an object that holds it

| Case | Payload | |
| :--- | :--- | :--- |
| `local` |  | the copy constant-time code of this object calls, local to it |
| `instance` |  | weak, every definition of its name equivalent, for a target whose objects hold no merged definitions |
| `merged` | `u64` | a merged definition of this source identity (mink.model.merged), every copy of its name and identity made from the same source |
| `shared` | `u64` | the same, which the build's other objects refer to in place of copies of their own, so this object keeps it whether or not it names it |

### Held

```mach
pub tag Held: u8 {
    here:      Defining;
    elsewhere: mach.session.module.ModuleId;
}
```

where the definition of an instance the object's code reaches is

| Case | Payload | |
| :--- | :--- | :--- |
| `here` | `Defining` | in the object, bound so |
| `elsewhere` | `mach.session.module.ModuleId` | in the object of this module, which the object refers to |

### Reached

```mach
pub rec Reached {
    set:   *mach.front.sema.instance.Set;
    id:    u32;
    name:  mach.base.intern.StrId;
    local: bool;
}
```

an instance the object's code reaches, as a set being read names it: the set and its id there. the code lowered for
it is read through the instance's own typing, which the request's reader gives

| Field | Type | |
| :--- | :--- | :--- |
| `set` | `*mach.front.sema.instance.Set` | the set being read where it was reached |
| `id` | `u32` | its id there |
| `name` | `mach.base.intern.StrId` | the symbol the object's code names it by |
| `local` | `bool` | it is the copy the object's constant-time code calls |

### InstanceReader

```mach
pub rec InstanceReader {
    ctx:   ptr;
    read:  fun(ptr, *mach.front.sema.instance.Instance) res[*mach.front.sema.product.InstanceResult, mach.base.fail.Fail];
    bind:  fun(ptr, *mach.front.sema.instance.Instance) res[Held, mach.base.fail.Fail];
    set:   *mach.front.sema.instance.Set;
    owned: Slice[u32];
}
```

how lowering reads an instance: the instance product of the instance a set names, which the
reader's owner keeps alive for the lowering's life, and where its definition is when no
constant-time code calls it

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | what `read` and `bind` are given |
| `read` | `fun(ptr, *mach.front.sema.instance.Instance) res[*mach.front.sema.product.InstanceResult, mach.base.fail.Fail]` | the instance product of an instance |
| `bind` | `fun(ptr, *mach.front.sema.instance.Instance) res[Held, mach.base.fail.Fail]` | where its definition is, when no constant-time code calls it |
| `set` | `*mach.front.sema.instance.Set` | the set `owned` names instances of |
| `owned` | `Slice[u32]` | the instances the object defines for the build's others, whether or not its own code reaches them |

### LowerRequest

```mach
pub rec LowerRequest {
    linkage:         *mach.lower.linkage.Linkage;
    named:           *mach.lower.linkage.Named;
    interfaces:      mach.front.sema.interface.Reader;
    typed:           InstanceReader;
    diags:           *mach.base.diagnostic.DiagnosticStore;
    s:               *mach.session.stores.Stores;
    facts:           *mach.target.facts.Facts;
    machine:         *Machine;
    laying:          *mach.type.query.extent.Laying;
    malloc:          *std.allocator.Allocator;
    module:          ModuleScope;
    normal_object:   *NormalObject;
    outside:         *std.collections.vector.Vector[bool];
    shared_artifact: bool;
    debug:           bool;
    optimise:        bool;
    remarks:         bool;
    directory:       mach.base.intern.StrId;
    standalone:      bool;
    checks:          bool;
}
```

what one lowering of a module is asked to do and what it reads, made by request

| Field | Type | |
| :--- | :--- | :--- |
| `linkage` | `*mach.lower.linkage.Linkage` | the declarations' export names, the project's |
| `named` | `*mach.lower.linkage.Named` | the names the lowering's declarations link under, kept as it names them |
| `interfaces` | `mach.front.sema.interface.Reader` | the reader of imported modules' interfaces |
| `typed` | `InstanceReader` | the reader of typed instances |
| `diags` | `*mach.base.diagnostic.DiagnosticStore` | the store diagnostics are reported to |
| `s` | `*mach.session.stores.Stores` | the stores |
| `facts` | `*mach.target.facts.Facts` | the target's facts |
| `machine` | `*Machine` | the target lowering builds for |
| `laying` | `*mach.type.query.extent.Laying` | what the build lays its types out by, which places a tag's cases for sema and lowering |
| `malloc` | `*std.allocator.Allocator` | the allocator the unit's facts are held in |
| `module` | `ModuleScope` | the scope of the module lowered |
| `normal_object` | `*NormalObject` | what the module's normal object defines when lowering its test object, else nil |
| `outside` | `*std.collections.vector.Vector[bool]` | per declaration of the module, whether it is a `pub` function code outside the module may name (compile/named), nil where the build's objects are not linked into an image whole, an archive's members or objects for a later link, whose `pub` functions all stay program (mach.lower.naming) |
| `shared_artifact` | `bool` | the artifact fed is a shared library, so a `fwd` that exports nothing is worth a warning |
| `debug` | `bool` | whether debug information is kept |
| `optimise` | `bool` | whether mirl optimises the unit, so a parameter its body only reads takes no slot (`param_home`) |
| `remarks` | `bool` | whether the build asks mirl for remarks, so every instruction carries its source location and every parameter of a function its source name, which a remark names a parameter by |
| `directory` | `mach.base.intern.StrId` | the directory the build runs in, which debug information names as the unit's compilation directory |
| `standalone` | `bool` | the objects are an archive's members, which a link takes only some of, so each describes every type it names (see debug.debug_describe) |
| `checks` | `bool` | whether the run-time checks are emitted, as the build request composes it |

### Pointee

```mach
pub rec Pointee {
    type:    mach.type.kind.TypeId;
    routine: bool;
}
```

what a debug pointer declared in the module points at, described once every value is

| Field | Type | |
| :--- | :--- | :--- |
| `type` | `mach.type.kind.TypeId` | the pointee, or with `routine` the function type whose values point at code |
| `routine` | `bool` | the pointee is a function of type `type`, not a value of it |

### Described

```mach
pub rec Described {
    types:    std.collections.map.Map[mach.type.kind.TypeId, mirl.ir.debug.record.Type];
    pointees: std.collections.vector.Vector[Pointee];
    owns:     std.collections.vector.Vector[mach.type.kind.TypeId];
    owned:    std.collections.map.Map[mach.type.kind.TypeId, bool];
    owned_at: mach.base.source.Span;
}
```

the debug types the object describes, kept by `mach.lower.debug`

| Field | Type | |
| :--- | :--- | :--- |
| `types` | `std.collections.map.Map[mach.type.kind.TypeId, mirl.ir.debug.record.Type]` | by the substituted source type each describes |
| `pointees` | `std.collections.vector.Vector[Pointee]` | the pointees the types name by key, described once every other type is |
| `owns` | `std.collections.vector.Vector[mach.type.kind.TypeId]` | the records, unions and tags this object describes for every other, in the order the module declares them (see debug.debug_own_types) |
| `owned` | `std.collections.map.Map[mach.type.kind.TypeId, bool]` | each of those by its type |
| `owned_at` | `mach.base.source.Span` | where the first of them is declared, which states the module's file to an object whose code states none |

### Symbols

```mach
pub rec Symbols {
    signed:   std.collections.map.Map[mach.base.intern.StrId, Signed];
    meanings: std.collections.map.Map[mach.base.intern.StrId, Meaning];
}
```

what the object knows each symbol by

| Field | Type | |
| :--- | :--- | :--- |
| `signed` | `std.collections.map.Map[mach.base.intern.StrId, Signed]` | the first function each symbol is stated by, where the unit takes several modules |
| `meanings` | `std.collections.map.Map[mach.base.intern.StrId, Meaning]` | what the object means by each symbol it defines or refers to another module's declaration by |

### Queued

```mach
pub rec Queued {
    copies:       std.collections.vector.Vector[ClassCopy];
    copies_done:  usize;
    entries:      std.collections.vector.Vector[Entry];
    reached:      std.collections.vector.Vector[Reached];
    reached_done: usize;
    reached_at:   std.collections.map.Map[mach.base.intern.StrId, u32];
}
```

what the walks asked to have lowered after the modules' own declarations, each in the order asked

| Field | Type | |
| :--- | :--- | :--- |
| `copies` | `std.collections.vector.Vector[ClassCopy]` | the class copies the calls asked for |
| `copies_done` | `usize` | how many of them, from the first, are lowered |
| `entries` | `std.collections.vector.Vector[Entry]` | the entries the references across the convention line asked for |
| `reached` | `std.collections.vector.Vector[Reached]` | the instances the object's code reaches or defines for the build's others |
| `reached_done` | `usize` | how many of them, from the first, are lowered or left to the object that defines them |
| `reached_at` | `std.collections.map.Map[mach.base.intern.StrId, u32]` | each instance's place in `reached`, by the symbol it is named by |

### FunctionState

```mach
pub rec FunctionState {
    index:         u32;
    ir_result:     Type;
    source_result: mach.type.kind.TypeId;
    # the signature of the function being built, whose pointer parameters a copy of a
    # function takes in the classes its call sites pass
    signature: Type;
    # the function being built is `#[naked]`, its body asm that binds no local
    naked: bool;

    # the pack of the instance being built, its element types and the slot each element is homed in, nil for a
    # function of no pack and a naked one
    pack_slots: *mach.lower.value.Value;
    pack_types: *mach.type.kind.TypeId;
    pack_len:   u32;

    # the slot every return of the function being lowered hands an aggregate back from, made
    # at the first return
    ret_slot:     mach.lower.value.Value;
    ret_slot_set: bool;
    # the statements of the list being lowered after the one being lowered, from `rest_start`
    # to `rest_end` of the statement id table, which a local's declaration reads its scope from
    rest_start: u32;
    rest_end:   u32;
    # the function's one exit, made at its first return (see leave)
    exit:     mirl.ir.id.Block;
    exit_set: bool;
    # the expression statement being lowered, whose value nothing reads
    discard_eid: mach.front.ast.id.ExprId;
    # the block whose locals a debugger reads beside the parameters: the function's body, or nil where a local of the
    # body takes a parameter's name
    beside: mach.front.ast.id.StmtId;
}
```

reset by value at every function boundary

### FunctionBuffers

```mach
pub rec FunctionBuffers {
    loops:  std.collections.vector.Vector[LoopFrame];
    fins:   std.collections.vector.Vector[Fin];
    locals: std.collections.map.Map[mach.front.resolve.SymbolId, mach.lower.value.Value];
    # the locals bound to their value, which have no slot (see binds_direct)
    values: std.collections.map.Map[mach.front.resolve.SymbolId, mach.lower.value.Value];

    # the slots of the locals whose storage has begun and not yet ended, innermost last
    scoped: std.collections.vector.Vector[mach.lower.value.Value];
    # the declarations waiting for the assignment each is lowered at, latest last
    waiting: std.collections.vector.Vector[Waiting];
    # the slots of the pointer locals on a target whose pointers have classes that hold the `nil` their declaration
    # wrote, having no initializer
    zeroed: std.collections.vector.Vector[mirl.ir.id.Value];
}
```

per-function collections retain capacity across the unit

### LowerContext

```mach
pub rec LowerContext {
    current: FunctionState;
    buffers: FunctionBuffers;

    interfaces: mach.front.sema.interface.Reader;
    # the scopes another module's templates are lowered in, one per module, which this
    # lowering owns and binds in
    foreign:          std.collections.vector.Vector[ForeignScope];
    diags:            *mach.base.diagnostic.DiagnosticStore;
    status:           mach.report.phase.PhaseStatus;
    s:                *mach.session.stores.Stores;
    linkage:          *mach.lower.linkage.Linkage;
    named:            *mach.lower.linkage.Named;
    facts:            *mach.target.facts.Facts;
    machine:          *Machine;
    laying:           *mach.type.query.extent.Laying;
    scope:            ModuleScope;
    scopes:           *ModuleScope;
    scope_len:        u32;
    scope_cap:        u32;
    scope_generation: u64;
    scope_top:        u64;
    caps:             mach.front.comptime.capability.PhaseCapabilities[LowerContext];
    shared_artifact:  bool;
    debug:            bool;
    optimise:         bool;
    remarks:          bool;
    standalone:       bool;
    # whether the run-time checks are emitted, as the build request composes it
    checks:    bool;
    unit:      *Unit;
    m:         *mirl.ir.module.Module;
    builder:   mach.lower.builder.Builder;
    described: Described;
    symbols:   Symbols;
    queued:    Queued;
    # whether each type holds a secret in its own storage, asked once per type: 1 when
    # it does, 2 when it does not
    held: std.collections.map.Map[mach.type.kind.TypeId, u8];
    # the mirl type of each aggregate source type, by the substituted type: lowered once
    lowered: std.collections.map.Map[mach.type.kind.TypeId, Type];
    # the declaration a call through a value of each function type marked constant time states its callee keeps,
    # stated once per type
    stated: std.collections.map.Map[mach.type.kind.TypeId, mirl.ir.id.Stated];
    # the requests of the modules the unit lowers into its one object, several for an artifact
    # compiled whole, and how many
    requests:    *LowerRequest;
    request_len: usize;
    # the read-only global holding each string's bytes, by its text: one per module
    strings: std.collections.map.Map[mach.base.intern.StrId, mach.lower.value.Value];
    # the instance set whose frames the code being lowered is read through: the module's own,
    # or the set of the instance being lowered, and the store that instance's constants are in
    instances:       *mach.front.sema.instance.Set;
    instance_values: *mach.front.comptime.deep.Store;
    typed:           InstanceReader;
    # the `$each` elements the statements being lowered bind, innermost last
    elements: std.collections.vector.Vector[EachElement];
    # per module whose functions this lowering names, which of its private functions code outside its unit may name
    # (mach.lower.naming), worked out once each
    exposures: std.collections.vector.Vector[Exposure];
    # the scratch store of the zeros an element literal's omitted fields hold, one tree per type
    # for the context's life
    zeros: mach.front.comptime.deep.Store;
    # the `#[gpu.spec]` var each specialization id the unit reads names, by the id
    specs: std.collections.map.Map[u32, SpecClaim];

    normal_object: *NormalObject;
}
```

the state of one lowering: what its request gave, the mirl module and its builder, the
scope being read, and the walk's locals, loops, `fin` blocks and per-function state.
`mach.lower.setup` makes and releases it, and its fields are described in place

### Declared

```mach
pub rec Declared {
    iface:       *mach.front.sema.interface.Interface;
    declaration: *mach.front.sema.interface.Declaration;
}
```

a module-level declaration as the interface of its module describes it

| Field | Type | |
| :--- | :--- | :--- |
| `iface` | `*mach.front.sema.interface.Interface` | the module's interface |
| `declaration` | `*mach.front.sema.interface.Declaration` | the declaration's entry in it |

### Waiting

```mach
pub rec Waiting {
    at:   mach.front.ast.id.StmtId;
    decl: mach.front.ast.id.DeclId;
    init: mach.front.ast.id.ExprId;
}
```

a local declared with no initializer, lowered as its declaration at the statement `at`, the assignment `NAME = init`
that is the first statement of its block to name it

| Field | Type | |
| :--- | :--- | :--- |
| `at` | `mach.front.ast.id.StmtId` | the assignment statement the declaration is lowered at |
| `decl` | `mach.front.ast.id.DeclId` | the declaration |
| `init` | `mach.front.ast.id.ExprId` | the assigned expression |

## Functions

### machine_of

```mach
pub fun machine_of(x: *mach.target.assembled.Assembled) res[Machine, mach.base.fail.Fail]
```

the machine of a target the owners assembled, borrowing it

| Parameter | |
| :--- | :--- |
| `x` | the assembled target |
| **returns** | the machine, or the refusal of a target that states no space for frame slots |

### unit_init

```mach
pub fun unit_init(a: *std.allocator.Allocator, name: mach.base.intern.StrId) Unit
```

an empty unit named `name`, its facts held in `a`

| Parameter | |
| :--- | :--- |
| `a` | allocator the facts are held in |
| `name` | the unit's name |
| **returns** | the unit |

### unit_dnit

```mach
pub fun unit_dnit(u: *Unit)
```

release a unit's facts

| Parameter | |
| :--- | :--- |
| `u` | the unit |

### module_init

```mach
pub fun module_init(a: *std.allocator.Allocator, machine: *Machine) res[mirl.ir.module.Module, mach.base.fail.Fail]
```

an empty mirl module in `a`, built for the machine's target and stated as mach's

| Parameter | |
| :--- | :--- |
| `a` | allocator of the module |
| `machine` | the machine it is built for |
| **returns** | the module, or the refusal of the tuple or of an extension |

### fn_info

```mach
pub fun fn_info(u: *Unit, f: u32) opt[*FnInfo]
```

the facts of function `f` of a unit, none past its functions

| Parameter | |
| :--- | :--- |
| `u` | the unit |
| `f` | the function's index |
| **returns** | its facts, borrowed from the unit |

### normal_defines

```mach
pub fun normal_defines(lc: *LowerContext, name: mach.base.intern.StrId) bool
```

lowering the test object, which declares `name` because the normal object defines it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the symbol |
| **returns** | true where the test object declares `name` |

### function_state

```mach
pub fun function_state(index: u32, result: Type) FunctionState
```

the state of a function about to be built

| Parameter | |
| :--- | :--- |
| `index` | its index in the unit |
| `result` | its mirl result type |
| **returns** | the state, with no source result and no return made yet |

### scope_nil

```mach
pub fun scope_nil() ModuleScope
```

the scope of no module, which a lowering holds before it enters one

| Parameter | |
| :--- | :--- |
| **returns** | the empty scope |

### module_scope

```mach
pub fun module_scope(
    s: *mach.session.stores.Stores,
    own_module: mach.session.module.ModuleId,
    a: *mach.front.ast.Ast,
    fqn: mach.base.intern.StrId,
    sema_result: *mach.front.sema.product.SemaResult,
    rr: *mach.front.resolve.ResolveResult,
    ctx: *mach.front.comptime.scope.ComptimeCtx) res[ModuleScope, mach.base.fail.Fail]
```

the scope of a module lowered from its own syntax tree and sema's results

| Parameter | |
| :--- | :--- |
| `s` | the stores |
| `own_module` | the module's id |
| `a` | its syntax tree |
| `fqn` | its qualified name |
| `sema_result` | sema's result for it |
| `rr` | its name resolution |
| `ctx` | its comptime context |
| **returns** | the scope, borrowing each piece, or the refusal of a missing piece or of pieces made from another tree or module |

### origin_scope

```mach
pub fun origin_scope(lc: *LowerContext, origin: mach.session.module.ModuleId) res[ModuleScope, mach.base.fail.Fail]
```

the scope another module's template is read in: the copy its interface publishes, with a
comptime scope over its constants that this lowering owns, so what an instance binds stays here

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| **returns** | that module's scope, the one in scope for its own, or the refusal of a module that publishes no template |

### request

```mach
pub fun request(
    s: *mach.session.stores.Stores,
    l: *mach.lower.linkage.Linkage,
    named: *mach.lower.linkage.Named,
    facts: *mach.target.facts.Facts,
    machine: *Machine,
    laying: *mach.type.query.extent.Laying,
    malloc: *std.allocator.Allocator,
    a: *mach.front.ast.Ast,
    fqn: mach.base.intern.StrId,
    own_module: mach.session.module.ModuleId,
    sema_result: *mach.front.sema.product.SemaResult,
    rr: *mach.front.resolve.ResolveResult,
    ctx: *mach.front.comptime.scope.ComptimeCtx,
    normal_object: *NormalObject,
    outside: *std.collections.vector.Vector[bool],
    shared_artifact: bool,
    debug: bool,
    optimise: bool,
    remarks: bool,
    directory: mach.base.intern.StrId,
    standalone: bool,
    checks: bool,
    diags: *mach.base.diagnostic.DiagnosticStore,
    interfaces: mach.front.sema.interface.Reader,
    typed: InstanceReader) res[LowerRequest, mach.base.fail.Fail]
```

a lowering request for one module, checked for every reader and table it needs

| Parameter | |
| :--- | :--- |
| `s` | the stores |
| `l` | the project's linkage |
| `named` | the memo of linkage names |
| `facts` | the target's facts |
| `machine` | the target lowering builds for |
| `laying` | what the build lays its types out by |
| `malloc` | allocator for the unit's facts |
| `a` | the module's syntax tree |
| `fqn` | its qualified name |
| `own_module` | its module id |
| `sema_result` | sema's result for it |
| `rr` | its name resolution |
| `ctx` | its comptime context |
| `normal_object` | nil for the normal object, what it defines for the test object |
| `outside` | which of its declarations code outside the module may name, or nil (`LowerRequest.outside`) |
| `shared_artifact` | whether the artifact fed is a shared library |
| `debug` | whether debug information is kept |
| `optimise` | whether mirl optimises the unit |
| `remarks` | whether the build asks mirl for remarks |
| `directory` | the directory the build runs in, absolute |
| `standalone` | whether the objects are an archive's members |
| `checks` | whether runtime checks are emitted |
| `diags` | the diagnostic store |
| `interfaces` | the reader of imported interfaces |
| `typed` | the reader of typed instances |
| **returns** | the request, borrowing what it is given, or the refusal of a missing piece |

### scope_enter

```mach
pub fun scope_enter(lc: *LowerContext, next: ModuleScope) res[ScopeMark, mach.base.fail.Fail]
```

read code from `next` until the matching scope_leave, keeping the current scope

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `next` | the scope to read from |
| **returns** | the mark scope_leave takes, or the refusal of a nil context, an exhausted generation, or a stack that cannot grow |

### scope_leave

```mach
pub fun scope_leave(lc: *LowerContext, mark: ScopeMark) err[mach.base.fail.Fail]
```

return to the scope the matching scope_enter left

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `mark` | the mark scope_enter handed back |
| **returns** | nothing, or the refusal of a mark of another context or out of order |

### each_element_of

```mach
pub fun each_element_of(lc: *LowerContext, name: mach.base.intern.StrId) opt[EachElement]
```

the element the innermost `$each` loop variable `name` names

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the loop variable's name |
| **returns** | the element, none for any other name |

### pack_elem_ordinal

```mach
pub fun pack_elem_ordinal(lc: *LowerContext, sid: mach.front.resolve.SymbolId) opt[u32]
```

the ordinal of the pack element a `$each` loop variable `sid` names, none for any other symbol

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sid` | the symbol |
| **returns** | the ordinal in the pack |

### is_pointer_type

```mach
pub fun is_pointer_type(lc: *LowerContext, tid: mach.type.kind.TypeId) bool
```

whether `tid` is a pointer, typed or not

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| **returns** | true for `ptr` and for a typed pointer |

### member_base_type

```mach
pub fun member_base_type(lc: *LowerContext, obj_eid: mach.front.ast.id.ExprId) mach.type.kind.TypeId
```

the record, union or tag a member of the object `obj_eid` is a member of: the object's type, or what it points
at, its secret qualifier stripped. TYPE_ERROR for a pointer that states no pointee

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `obj_eid` | the object's expression |
| **returns** | the type the member is of |

### interface_of

```mach
pub fun interface_of(lc: *LowerContext, origin: mach.session.module.ModuleId) res[*mach.front.sema.interface.Interface, mach.base.fail.Fail]
```

the interface of the module `origin`: the one the lowering module published, or an import's

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the module |
| **returns** | its interface, borrowed, or the failure to acquire it |

### foreign

```mach
pub fun foreign(lc: *LowerContext, sym: *mach.front.resolve.Symbol) bool
```

whether `sym` names a binding a module other than the one in scope declares

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the symbol |
| **returns** | true for a binding of another module |

### declared_at

```mach
pub fun declared_at(lc: *LowerContext, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId) res[Declared, mach.base.fail.Fail]
```

the declaration `decl` of module `origin`, as its module's interface describes it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `decl` | the declaration there |
| **returns** | the entry, or the failure of a module that describes none |

### declared

```mach
pub fun declared(lc: *LowerContext, sym: *mach.front.resolve.Symbol) res[Declared, mach.base.fail.Fail]
```

the declaration `sym` names: one of the module in scope by its id, or another module's by
its kind and canonical name

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the symbol |
| **returns** | the entry, or the failure to find one |

### declared_named

```mach
pub fun declared_named(lc: *LowerContext, origin: mach.session.module.ModuleId, kind: mach.front.resolve.SymKind, canon: mach.base.intern.StrId) res[Declared, mach.base.fail.Fail]
```

the one declaration of `kind` the module `origin` defines under `canon`

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `kind` | the declaration's symbol kind |
| `canon` | its canonical name |
| **returns** | the entry, or the failure to find one |

### declared_scalar

```mach
pub fun declared_scalar(d: Declared) opt[mach.front.comptime.value.CTValue]
```

the scalar a module `val` holds, none when it holds no constant or an aggregate

| Parameter | |
| :--- | :--- |
| `d` | the `val`'s entry |
| **returns** | the scalar |

### internal

```mach
pub fun internal(lc: *LowerContext, f: mach.base.fail.Fail)
```

fail the lowering internally with `f`, a defect met at the node the lowering stands on. a
failure that names a place of its own keeps it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `f` | the failure |

### report_gate

```mach
pub fun report_gate(lc: *LowerContext, k: mach.base.diagnostic.kind.Kind, span: mach.base.source.Span, message: str) mach.base.fail.Fail
```

reject the input with a diagnostic at `span` of the module in scope

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `k` | the diagnostic's kind |
| `span` | where it is reported |
| `message` | what it says |
| **returns** | the phase failure the walk returns |

### refuse_nesting

```mach
pub fun refuse_nesting(lc: *LowerContext, span: mach.base.source.Span) mach.base.fail.Fail
```

the lowering recurses as deep as the input nests, on frames far larger than the checks
before it, so each walk asks for stack before it descends and refuses the node it stands on

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `span` | the node the walk stands on |
| **returns** | the phase failure the walk returns |

### refuse_type_nesting

```mach
pub fun refuse_type_nesting(lc: *LowerContext) mach.base.fail.Fail
```

the same refusal of a walk over a type, which has no place of its own, at the node the
lowering stands on

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the phase failure the walk returns |

### refuse

```mach
pub fun refuse(lc: *LowerContext, f: mach.base.fail.Fail) mach.base.fail.Fail
```

a failure a walk with no place of its own returned: a refusal of the input is reported under
its own kind at the node the lowering stands on. any other failure is the lowering's own

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `f` | the walk's failure |
| **returns** | the failure the caller returns |

### refuse_at

```mach
pub fun refuse_at(lc: *LowerContext, span: mach.base.source.Span, f: mach.base.fail.Fail) mach.base.fail.Fail
```

the same at `span`, the declaration whose walk returned it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `span` | the declaration's place |
| `f` | the walk's failure |
| **returns** | the failure the caller returns |

### report_here

```mach
pub fun report_here(lc: *LowerContext, k: mach.base.diagnostic.kind.Kind, message: str) mach.base.fail.Fail
```

report `message` as `k` at the node the lowering stands on, and give the failure of the phase

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `k` | the diagnostic's kind |
| `message` | what it says |
| **returns** | the phase failure the walk returns |

### host_space

```mach
pub fun host_space(lc: *LowerContext) u32
```

the address space a value's layout is read in where the program asks of it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the address space |

### begin_function

```mach
pub fun begin_function(lc: *LowerContext, fn_index: u32, ret_type: Type)
```

reuse the buffers and start a fresh function

| Parameter | |
| :--- | :--- |
| `lc` | lowering context |
| `fn_index` | index in the unit |
| `ret_type` | result type in MIRL |

### bind_local

```mach
pub fun bind_local(lc: *LowerContext, sym: mach.front.resolve.SymbolId, v: mach.lower.value.Value) err[mach.base.fail.Fail]
```

bind a local to `v`, the stack slot it lives in, in place of any direct binding

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the local's symbol |
| `v` | its slot |
| **returns** | nothing, or the refusal when the map cannot grow |

### binds_direct

```mach
pub fun binds_direct(lc: *LowerContext, sym: mach.front.resolve.SymbolId, tid: mach.type.kind.TypeId, ir: Type) bool
```

whether a local of source type `tid`, held in `ir`, is bound to its value and has no slot:
a scalar that holds no secret, or an aggregate held whole, which nothing stores to, takes the
address of or names in an asm block, and, for an aggregate, whose parts nothing writes or
takes the address of. a `val` or a parameter is then the value it began as wherever it is read

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the local's symbol |
| `tid` | the local's source type |
| `ir` | the mirl type it is held in |
| **returns** | true where the local takes no slot |

### holds_whole

```mach
pub fun holds_whole(lc: *LowerContext, tid: mach.type.kind.TypeId, ir: Type) bool
```

whether a value of source type `tid`, held in the aggregate `ir`, is held whole, a mirl value
with no storage: a record, tag or union of at most two pointer widths that holds no secret,
is neither volatile nor coherent and has no array or vector in it, so each of its members is reached by a
constant path, on a target whose memory a value's bytes can be reinterpreted in

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| `ir` | the mirl type it is held in |
| **returns** | true where a value of it needs no storage |

### returns_whole

```mach
pub fun returns_whole(lc: *LowerContext) bool
```

whether the function being lowered returns an aggregate held whole, which its returns pass to
its one exit as the exit's parameter

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | true where the result passes to the exit as its parameter |

### bind_direct

```mach
pub fun bind_direct(lc: *LowerContext, sym: mach.front.resolve.SymbolId, v: mach.lower.value.Value) err[mach.base.fail.Fail]
```

bind a local to the value it is. a bool is read as its byte, since the test it came from
may stand in another block

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the local's symbol |
| `v` | the value it is |
| **returns** | nothing, or the refusal when the map cannot grow |

### lookup_direct

```mach
pub fun lookup_direct(lc: *LowerContext, sym: mach.front.resolve.SymbolId) opt[mach.lower.value.Value]
```

the value a local bound by bind_direct is

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the local's symbol |
| **returns** | the value, none when it is not bound directly |

### lookup_local

```mach
pub fun lookup_local(lc: *LowerContext, sym: mach.front.resolve.SymbolId) opt[mach.lower.value.Value]
```

the stack slot a local bound by bind_local lives in

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sym` | the local's symbol |
| **returns** | the slot, none when it is not bound to one |

### push_loop

```mach
pub fun push_loop(lc: *LowerContext, header: mirl.ir.id.Block, exit: mirl.ir.id.Block) err[mach.base.fail.Fail]
```

enter a loop whose `cnt` branches to `header` and `brk` to `exit`

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `header` | the loop's header block |
| `exit` | the block after it |
| **returns** | nothing, or the refusal when the stack cannot grow |

### pop_loop

```mach
pub fun pop_loop(lc: *LowerContext)
```

leave the innermost loop, nothing when none is open

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |

### current_loop

```mach
pub fun current_loop(lc: *LowerContext) *LoopFrame
```

the innermost loop

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | its frame, borrowed until the next push, or nil outside a loop |

### push_fin

```mach
pub fun push_fin(lc: *LowerContext, body: mach.front.ast.id.StmtId) err[mach.base.fail.Fail]
```

open a `fin` block where the walk stands, run when the walk leaves its enclosing block

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `body` | the block's statement |
| **returns** | nothing, or the refusal when the stack cannot grow |

### fin_count

```mach
pub fun fin_count(lc: *LowerContext) u32
```

how many `fin` blocks are open

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the count, a mark pop_fins_to takes |

### fin_at

```mach
pub fun fin_at(lc: *LowerContext, i: u32) opt[Fin]
```

the `fin` block opened `i`th, counting from the outermost

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `i` | its position |
| **returns** | the block and where it was opened, or none past the open ones |

### pop_fins_to

```mach
pub fun pop_fins_to(lc: *LowerContext, mark: u32)
```

close every `fin` block opened after `mark`

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `mark` | a count fin_count gave |

### wait_for

```mach
pub fun wait_for(lc: *LowerContext, w: Waiting) err[mach.base.fail.Fail]
```

hold the declaration `w` until its assignment is lowered

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `w` | the waiting declaration |
| **returns** | nothing, or the refusal when the list cannot grow |

### waiting_at

```mach
pub fun waiting_at(lc: *LowerContext, sid: mach.front.ast.id.StmtId) opt[Waiting]
```

the declaration waiting for the statement `sid`, no longer waiting once given

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sid` | the statement being lowered |
| **returns** | the declaration waiting for it |

### mark_zeroed

```mach
pub fun mark_zeroed(lc: *LowerContext, slot: mach.lower.value.Value) err[mach.base.fail.Fail]
```

note that the pointer local `slot` holds the `nil` its declaration wrote

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `slot` | the local's slot |
| **returns** | nothing, or the refusal when the list cannot grow |

### zeroed

```mach
pub fun zeroed(lc: *LowerContext, slot: mach.lower.value.Value) bool
```

whether `slot` is a pointer local that holds the `nil` its declaration wrote

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `slot` | the local's slot |
| **returns** | true where it was marked |

### scope_count

```mach
pub fun scope_count(lc: *LowerContext) u32
```

how many locals' storage has begun and not ended

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the count, a mark `end_scopes_from` and `pop_scopes_to` take |

### end_scopes_from

```mach
pub fun end_scopes_from(lc: *LowerContext, mark: u32) err[mach.base.fail.Fail]
```

the storage of each local begun since `mark` ended, the latest first, where control still reaches

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `mark` | a count scope_count gave |
| **returns** | nothing, or the failure mirl's builder kept |

### pop_scopes_to

```mach
pub fun pop_scopes_to(lc: *LowerContext, mark: u32)
```

forget every local begun after `mark`, whose storage its block's exits have ended

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `mark` | a count scope_count gave |

### ptr_or_none

```mach
pub fun ptr_or_none(lc: *LowerContext) Type
```

the pointer type, which every address is held in

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the pointer type |

### builder_state

```mach
pub fun builder_state(lc: *LowerContext) err[mach.base.fail.Fail]
```

the first refusal the builder met, which every builder call after it skips

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | nothing, or that refusal |

### storage_align

```mach
pub fun storage_align(lc: *LowerContext, ir: Type) u64
```

the alignment a value held in `ir` is stored at: the target's
layout of `ir`, which states a decorated record's alignment and packing

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `ir` | the mirl type held |
| **returns** | the alignment in bytes |

### leave

```mach
pub fun leave(lc: *LowerContext, v: mach.lower.value.Value) err[mach.base.fail.Fail]
```

return `v` from the function, none for no value. every return branches to one exit block,
which holds the function's only `ret`, so the frame is undone in one place however many
returns the source has. a scalar result travels as the exit's parameter

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `v` | the value returned |
| **returns** | nothing, or the builder's refusal |

### emit_exit

```mach
pub fun emit_exit(lc: *LowerContext) err[mach.base.fail.Fail]
```

write the one exit the function's returns branch to, where it has one

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | nothing, or the builder's refusal |

### guard_case_of

```mach
pub fun guard_case_of(lc: *LowerContext, eid: mach.front.ast.id.ExprId) opt[mach.base.intern.StrId]
```

the case sema found a live guard fixes of the tag place `eid` read whole (`sema.guard.record_case`), in the frame the
code is read through: an instance's or an iteration's frame records its own, and the module's own code is read from
the module's table. none where no guard fixes one, and none in a frame that recorded nothing of the place

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the place read |
| **returns** | the case's name |

### result_slot

```mach
pub fun result_slot(lc: *LowerContext) res[mach.lower.value.Value, mach.base.fail.Fail]
```

the slot an aggregate result of the function being lowered is built in and returned from:
one for every return, so the result is built where the caller receives it, made on first ask

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the slot, or the refusal to make it |

### block_terminated

```mach
pub fun block_terminated(lc: *LowerContext) bool
```

whether the block being built already ends

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | true once it has a terminator |

### is_void_ir

```mach
pub fun is_void_ir(tid: Type) bool
```

whether the mirl type `tid` is no type, as a function with no result returns

| Parameter | |
| :--- | :--- |
| `tid` | the mirl type |
| **returns** | true for irt.NONE |

### expr_type_of

```mach
pub fun expr_type_of(lc: *LowerContext, eid: mach.front.ast.id.ExprId) mach.type.kind.TypeId
```

an expression's type as the frame the code is read through decided it, else the template's
under the instance's substitution, so inside an instance it is never the template's own

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | its type, TYPE_NIL for a nil or unknown expression |

### expr_float_format

```mach
pub fun expr_float_format(lc: *LowerContext, eid: mach.front.ast.id.ExprId) mach.base.float.Format
```

the float format of expression `eid`'s type, a secret one's base

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | the format, FORMAT_NONE for a type that is no float |

### expr_expected

```mach
pub fun expr_expected(lc: *LowerContext, eid: mach.front.ast.id.ExprId) mach.front.comptime.value.Expected
```

what the source type of an expression reads it at when comptime evaluates it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | its integer type or float format, none for any other type |

### type_float_format

```mach
pub fun type_float_format(lc: *LowerContext, tid: mach.type.kind.TypeId) mach.base.float.Format
```

the float format of the source type `tid`, a secret one's base, FORMAT_NONE for a type that is no float

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the source type |
| **returns** | the format |

### expr_is_secret

```mach
pub fun expr_is_secret(lc: *LowerContext, eid: mach.front.ast.id.ExprId) bool
```

whether expression `eid`'s type is outermost secret

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | true for a `^` type |

### type_is_secret

```mach
pub fun type_is_secret(lc: *LowerContext, tid: mach.type.kind.TypeId) bool
```

whether the source type `tid` is outermost secret

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the type, nil reads as public |
| **returns** | true for a `^` type |

### type_contains_secret

```mach
pub fun type_contains_secret(lc: *LowerContext, tid: mach.type.kind.TypeId) bool
```

whether a value of the source type `tid` holds a secret in any of its own bytes

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the type, nil or error reads as public |
| **returns** | true when it does, or when the walk failed the lowering |

### substitute_type

```mach
pub fun substitute_type(lc: *LowerContext, tid: mach.type.kind.TypeId) mach.type.kind.TypeId
```

a template's type as the instance being lowered holds it, applied once where a type is read
from sema's tables, so every type the lowering passes on is already the instance's

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the template's type |
| **returns** | the instance's type, TYPE_ERROR where the substitution was refused |

### type_resolved_of

```mach
pub fun type_resolved_of(lc: *LowerContext, tid: mach.front.ast.id.TypeId) mach.type.kind.TypeId
```

the source type the type node `tid` names where the code is read: a frame's own where its
comptime bindings size the node, else the template's under the instance's substitution

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `tid` | the type node |
| **returns** | the type, TYPE_NIL for a nil or unknown node |

### decl_type_of

```mach
pub fun decl_type_of(lc: *LowerContext, did: mach.front.ast.id.DeclId) mach.type.kind.TypeId
```

the source type of declaration `did`, as the frame the code is read through decided it,
else the template's under the instance's substitution

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `did` | the declaration |
| **returns** | the type, TYPE_NIL for a nil or unknown declaration |

### instance_id_of_call

```mach
pub fun instance_id_of_call(lc: *LowerContext, eid: mach.front.ast.id.ExprId) res[u32, mach.base.fail.Fail]
```

the index in the set being read of the instance sema decided the call or generic reference
`eid` names, in the frame the code is read through

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the call or generic reference |
| **returns** | the id, or the failure where sema recorded none |

### instance_link_name

```mach
pub fun instance_link_name(lc: *LowerContext, item: *mach.front.sema.instance.Instance) res[mach.base.intern.StrId, mach.base.fail.Fail]
```

the symbol an instance is emitted and referenced under

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `item` | the instance |
| **returns** | the name, or the refusal to make it |

### gate_of

```mach
pub fun gate_of(lc: *LowerContext, cond: mach.front.ast.id.ExprId) opt[bool]
```

the verdict sema gave a statement gate in the frame the code is read through

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `cond` | the gate's condition |
| **returns** | the verdict, none where sema recorded none |

### each_array

```mach
pub fun each_array(lc: *LowerContext, stmt: mach.front.ast.id.StmtId) res[mach.front.comptime.value.CTValue, mach.base.fail.Fail]
```

the published value of the array sema typed the `$each` at `stmt` over, in the frame the code
is read through

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `stmt` | the `$each` statement |
| **returns** | the array, or the failure where sema recorded none |

### iteration_frame

```mach
pub fun iteration_frame(lc: *LowerContext, stmt: mach.front.ast.id.StmtId, index: u32) res[u32, mach.base.fail.Fail]
```

the frame of iteration `index` of the `$each` at `stmt` under the current frame

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `stmt` | the `$each` statement |
| `index` | the iteration |
| **returns** | the frame, sema_instance.NONE outside any typing frame |

### reading

```mach
pub fun reading(lc: *LowerContext) mach.front.sema.binding.Reading
```

the frame the code in scope is read through, which decides the bindings `$if` arms leave open

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the reading |

### expr_symbol_of

```mach
pub fun expr_symbol_of(lc: *LowerContext, eid: mach.front.ast.id.ExprId) mach.front.resolve.SymbolId
```

the symbol name resolution bound expression `eid` to, rejecting the phase for a rejected one

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `eid` | the expression |
| **returns** | the symbol, or SYMBOL_NIL for none or a rejected one |

### module_source

```mach
pub fun module_source(lc: *LowerContext) str
```

the source of the module in scope, read when the scope was made

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the source text |

### symbol_of

```mach
pub fun symbol_of(lc: *LowerContext, sid: mach.front.resolve.SymbolId) opt[*mach.front.resolve.Symbol]
```

the symbol `sid` of the module in scope

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `sid` | the symbol id |
| **returns** | the symbol, borrowed from name resolution, none for nil or out of range |

### named_by_others

```mach
pub fun named_by_others(lc: *LowerContext, did: mach.front.ast.id.DeclId) bool
```

whether code outside the module in scope may name its `pub` function `did`: so unless the request lowering that
module carries the build's reading of every module (compile/named) and it finds no other module naming it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `did` | the function |
| **returns** | true unless the build finds no other module naming it |

### lowers_own_scope

```mach
pub fun lowers_own_scope(lc: *LowerContext) bool
```

whether the module in scope is one this lowering defines, so its private functions are this unit's own

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | true where a request of the lowering is for it |

### building_constant_time

```mach
pub fun building_constant_time(lc: *LowerContext) bool
```

the function being built requires constant time

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | true where it does |

