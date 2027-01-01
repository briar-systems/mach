[mach](../../README.md) / [front](../README.md) / [sema](README.md) / **interface**

# mach.front.sema.interface

what a module publishes for the lowering of every module that imports it, in place of
its syntax tree: the facts of each module-level function and binding, the deep value of
each module constant, and the public surface a `fwd` re-exports. it owns everything it
holds and points into no syntax tree, scope or other product

Source: [`src/front/sema/interface.mach`](../../../../src/front/sema/interface.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.base.intern`](../../base/intern.md), [`mach.base.source`](../../base/source.md), [`mach.front.ast.id`](../ast/id.md), [`mach.front.attribute`](../attribute.md), [`mach.front.comptime.deep`](../comptime/deep.md), [`mach.front.resolve`](../resolve.md), [`mach.front.sema.template`](template.md), [`mach.session.module`](../../session/module.md), [`mach.type.remap`](../../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`DeclarationFlags`](#declarationflags) | `def` | the facts a declaration's interface entry states, one bit each |
| [`Native`](#native) | `rec` | an instruction of the selected target's catalog |
| [`Operation`](#operation) | `rec` | one of mirl's operations with the options its `#[intrinsic]` states after its name |
| [`Intrinsic`](#intrinsic) | `tag` | what an `#[intrinsic]` of the build makes a call of its function |
| [`Declaration`](#declaration) | `rec` | one module-level function, `val` or `var` |
| [`Param`](#param) | `rec` | one parameter of a declared function, as an importer's lowering needs it |
| [`Exported`](#exported) | `rec` | one symbol on the module's public surface, as an importer of it names it |
| [`Interface`](#interface) | `rec` | the interface of one module, which owns every table it holds |
| [`Reader`](#reader) | `rec` | how a lowering reads the interface another module published |

| Functions | |
| :--- | :--- |
| [`init`](#init) | an empty interface with no template part |
| [`dnit`](#dnit) | release an interface; a nil one, or one never made, holds nothing |
| [`remap`](#remap) | the ids `iface` holds rewritten to where a merge put them |
| [`declaration_add`](#declaration_add) | adds `d` with the parameters `params[0 .. params_len]`; a second declaration of one kind and canonical name leaves that name ambiguous, which a lookup by name refuses |
| [`declaration_at`](#declaration_at) | the declaration `decl` of the module, none for one the interface does not describe |
| [`declaration_for`](#declaration_for) | the one declaration of `kind` the module defines under `canon` |
| [`param_at`](#param_at) | the parameter `ord` of the declaration `d`, none past its last |
| [`declaration_has_comptime_param`](#declaration_has_comptime_param) | whether any parameter of `d` is a comptime parameter |
| [`declaration_has_instances`](#declaration_has_instances) | a generic, comptime-parameter or pack function has instances in place of one definition |
| [`template_of`](#template_of) | the template part, none for a module with no generic, comptime-parameter or pack function |
| [`exported_add`](#exported_add) | adds `e` to the module's public surface |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NONE` | `u32` | `0xFFFFFFFF` |  |
| `DECLARATION_EXT` | `DeclarationFlags` | `1` |  |
| `DECLARATION_BODY` | `DeclarationFlags` | `2` |  |
| `DECLARATION_PACK` | `DeclarationFlags` | `4` |  |
| `DECLARATION_THREAD` | `DeclarationFlags` | `8` | a `#[thread]` var: each thread holds its own copy, which every reference reaches through the thread |
| `DECLARATION_SOFT` | `DeclarationFlags` | `16` | a function declared `#[constant_time("soft")]` or `#[constant_time("hard")]`: what a constant-time caller may trust of it, from its declaration alone |
| `DECLARATION_HARD` | `DeclarationFlags` | `32` |  |
| `DECLARATION_WEAK` | `DeclarationFlags` | `64` | a `#[weak]` function, a link-time default another definition may replace |
| `DECLARATION_NORETURN` | `DeclarationFlags` | `128` | a `#[noreturn]` function, a call to which ends its block |
| `DECLARATION_PLACED` | `DeclarationFlags` | `256` | a var `#[at]` places, at the address its author states, so no convention's floor holds of it |
| `DECLARATION_FOREIGN` | `DeclarationFlags` | `512` | a function code mach does not compile may name (attribute.named_outside), so every reference to it keeps to what foreign code expects of it |
| `DECLARATION_COLD` | `DeclarationFlags` | `1024` | a `#[cold]` function, rarely called: a call of it is laid out apart, a `#[weak]` default's included |
| `DECLARATION_PURE` | `DeclarationFlags` | `2048` | a `#[pure]` ext function: a call of it reads and writes no memory past its frame, trusted from its declaration |

## Types

### DeclarationFlags

```mach
pub def DeclarationFlags: u16
```

the facts a declaration's interface entry states, one bit each

### Native

```mach
pub rec Native {
    set:  mach.base.intern.StrId;
    name: mach.base.intern.StrId;
}
```

an instruction of the selected target's catalog

| Field | Type | |
| :--- | :--- | :--- |
| `set` | `mach.base.intern.StrId` | its instruction set |
| `name` | `mach.base.intern.StrId` | its name in the set |

### Operation

```mach
pub rec Operation {
    code:      Opcode;
    orderings: [3]Ordering;
    count:     u32;
}
```

one of mirl's operations with the options its `#[intrinsic]` states after its name

| Field | Type | |
| :--- | :--- | :--- |
| `code` | `Opcode` | the operation |
| `orderings` | `[3]Ordering` | the ordering of each of its row's ordering slots, in slot order, `count` of them |

### Intrinsic

```mach
pub tag Intrinsic: u8 {
    none;
    native:    Native;
    operation: Operation;
}
```

what an `#[intrinsic]` of the build makes a call of its function

| Case | Payload | |
| :--- | :--- | :--- |
| `none` |  | no intrinsic of the build, so a call is of the function itself |
| `native` | `Native` | the instruction of the selected target's catalog |
| `operation` | `Operation` | mirl's own operation, on every target |

### Declaration

```mach
pub rec Declaration {
    kind:         mach.front.resolve.SymKind;
    canon:        mach.base.intern.StrId;
    decl:         mach.front.ast.id.DeclId;
    at:           mach.base.source.Location;
    flags:        DeclarationFlags;
    generics:     u32;
    params_start: u32;
    params_len:   u32;
    intrinsic:    Intrinsic;
    value:        mach.front.comptime.deep.Node;
    align:        u32;
    convention:   u8;
    promised:     u8;
}
```

one module-level function, `val` or `var`

| Field | Type | |
| :--- | :--- | :--- |
| `decl` | `mach.front.ast.id.DeclId` | the declaration in its module, which keys the session's tables of it |
| `at` | `mach.base.source.Location` | where its name is written |
| `generics` | `u32` | how many type parameters a function declares |
| `params_start` | `u32` | where a function's parameters start in `params` |
| `intrinsic` | `Intrinsic` | what an `#[intrinsic]` of the build makes a call of the function |
| `value` | `mach.front.comptime.deep.Node` | the node in `values` of a `val`'s constant value, or of the value a `var`'s initializer gives it, comptime_deep.NONE when it has none |
| `align` | `u32` | the alignment a `var`'s `#[align]` states, 0 for none |
| `convention` | `u8` | the calling convention a function is called by, one of `mach.type.CONVENTION_*` |
| `promised` | `u8` | the facts a function's `#[result]` promises of its result, `mach.front.attribute.Facts` |

### Param

```mach
pub rec Param {
    comptime: bool;
    fact:     mach.front.attribute.ParamFact;
}
```

one parameter of a declared function, as an importer's lowering needs it

| Field | Type | |
| :--- | :--- | :--- |
| `comptime` | `bool` | whether the parameter is a `$` comptime parameter |
| `fact` | `mach.front.attribute.ParamFact` | what its `#[param]` promises of it (`mach.front.attribute.param_fact`) |

### Exported

```mach
pub rec Exported {
    kind:                mach.front.resolve.SymKind;
    name:                mach.base.intern.StrId;
    canon:               mach.base.intern.StrId;
    origin:              mach.session.module.StableModuleId;
    module:              mach.session.module.StableModuleId;
    generic_arity:       u32;
    has_comptime_params: bool;
    has_pack_param:      bool;
}
```

one symbol on the module's public surface, as an importer of it names it

| Field | Type | |
| :--- | :--- | :--- |
| `origin` | `mach.session.module.StableModuleId` | the module that declares it, which may be one this module re-exports |
| `module` | `mach.session.module.StableModuleId` | the module a `fwd` names, for a module symbol |

### Interface

```mach
pub rec Interface {
    alloc:        *std.allocator.Allocator;
    declarations: std.collections.vector.Vector[Declaration];
    params:       std.collections.vector.Vector[Param];
    surface:      std.collections.vector.Vector[Exported];
    by_decl:      std.collections.map.Map[u32, u32];
    by_canon:     std.collections.map.Map[u64, u32];
    # the deep value of each of the module's constants, and of each array a `$each` of its
    # typing reads
    values: mach.front.comptime.deep.Store;
    # what an importer emits the module's instances from
    template: mach.front.sema.template.Template;
}
```

the interface of one module, which owns every table it holds

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*std.allocator.Allocator` | the allocator every table is held in, nil once released |
| `declarations` | `std.collections.vector.Vector[Declaration]` | each module-level function, `val` and `var` |
| `params` | `std.collections.vector.Vector[Param]` | the parameters of every declaration, each declaration's run in order |
| `surface` | `std.collections.vector.Vector[Exported]` | the symbols on the module's public surface |
| `by_decl` | `std.collections.map.Map[u32, u32]` | the index in `declarations` of each declaration id |
| `by_canon` | `std.collections.map.Map[u64, u32]` | the index of each kind and canonical name, `NONE` when the name is ambiguous |

### Reader

```mach
pub rec Reader {
    ctx:  ptr;
    read: fun(ptr, mach.session.module.ModuleId) res[*Interface, mach.base.fail.Fail];
}
```

how a lowering reads the interface another module published

## Functions

### init

```mach
pub fun init(alloc: *std.allocator.Allocator) Interface
```

an empty interface with no template part

| Parameter | |
| :--- | :--- |
| `alloc` | the allocator its tables are held in |
| **returns** | the interface, released with `dnit` |

### dnit

```mach
pub fun dnit(iface: *Interface)
```

release an interface; a nil one, or one never made, holds nothing

### remap

```mach
pub fun remap(iface: *Interface, r: *mach.type.remap.Remap) err[mach.base.fail.Fail]
```

the ids `iface` holds rewritten to where a merge put them. its declarations and surface go by the
names resolution gave them, which are older than any layer

| Parameter | |
| :--- | :--- |
| `iface` | the interface |
| `r` | where the merged layer's ids landed |
| **returns** | ok, or the refused allocation, after which the interface is only released |

### declaration_add

```mach
pub fun declaration_add(iface: *Interface, d: Declaration, params: *Param, params_len: u32) err[mach.base.fail.Fail]
```

adds `d` with the parameters `params[0 .. params_len]`; a second declaration of one kind and
canonical name leaves that name ambiguous, which a lookup by name refuses

### declaration_at

```mach
pub fun declaration_at(iface: *Interface, decl: mach.front.ast.id.DeclId) opt[*Declaration]
```

the declaration `decl` of the module, none for one the interface does not describe

### declaration_for

```mach
pub fun declaration_for(iface: *Interface, kind: mach.front.resolve.SymKind, canon: mach.base.intern.StrId) res[*Declaration, mach.base.fail.Fail]
```

the one declaration of `kind` the module defines under `canon`

### param_at

```mach
pub fun param_at(iface: *Interface, d: *Declaration, ord: u32) opt[Param]
```

the parameter `ord` of the declaration `d`, none past its last

| Parameter | |
| :--- | :--- |
| `iface` | the interface holding `d` |
| `d` | a declaration of `iface` |
| `ord` | the parameter's position |
| **returns** | the parameter, or none when `d` has fewer than `ord + 1` |

### declaration_has_comptime_param

```mach
pub fun declaration_has_comptime_param(iface: *Interface, d: *Declaration) bool
```

whether any parameter of `d` is a comptime parameter

| Parameter | |
| :--- | :--- |
| `iface` | the interface holding `d` |
| `d` | a declaration of `iface` |
| **returns** | true when one parameter is comptime |

### declaration_has_instances

```mach
pub fun declaration_has_instances(iface: *Interface, d: *Declaration) bool
```

a generic, comptime-parameter or pack function has instances in place of one definition

### template_of

```mach
pub fun template_of(iface: *Interface) opt[*mach.front.sema.template.Template]
```

the template part, none for a module with no generic, comptime-parameter or pack function

### exported_add

```mach
pub fun exported_add(iface: *Interface, e: Exported) err[mach.base.fail.Fail]
```

adds `e` to the module's public surface

| Parameter | |
| :--- | :--- |
| `iface` | the interface to add to |
| `e` | the exported symbol |
| **returns** | ok, or the failure of the allocation |

