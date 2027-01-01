[mach](../README.md) / [lower](README.md) / **symbol**

# mach.lower.symbol

what the object means by each symbol: its linkage and naming, the one function or global that holds it,
and the refusal of a symbol that would mean two things

Source: [`src/lower/symbol.mach`](../../../src/lower/symbol.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.front.sema.interface`](../front/sema/interface.md), [`mach.lower.context`](context.md), [`mach.session.module`](../session/module.md).

| Functions | |
| :--- | :--- |
| [`unit_refers`](#unit_refers) | the module `origin` noted among those the unit's code refers to, kept ascending |
| [`view_text`](#view_text) | the bytes of the interned `name` |
| [`symbol_name`](#symbol_name) | the handle of the symbol name `name` in the module's names, interned once, by which its function or global is declared |
| [`external_linkage`](#external_linkage) | the linkage of a symbol another module defines, or a definition every module sees |
| [`image_linkage`](#image_linkage) | the linkage of a definition every module of the image may reach and no other image sees, `pub` or not, unless `#[export]` says so, and of a reference to a private declaration, which an instance another module lowers reaches |
| [`instance_reference_linkage`](#instance_reference_linkage) | the linkage of a reference to an instance another object may define: seen across the image and named only by mach's code |
| [`internal_visibility`](#internal_visibility) | the visibility that keeps a definition inside its image: hidden, or the default where the format exports only what its export directives name and states no visibility, as PE does |
| [`function_named`](#function_named) | the function of the module named `name`, none when no function is |
| [`global_named`](#global_named) | the global of the module named `name`, none when no global is |
| [`hold_signature`](#hold_signature) | the unit holds one function for a symbol, so the `ext fun`s and the definition its modules state the symbol `name` with, as the function `d` declared by `did` does, state one signature |
| [`symbol_twice`](#symbol_twice) | the refusal of a second function or global of the module holding the symbol `shown`, which only a `#[symbol]` or `#[weak]` name can make, at `span`, or at the node the lowering stands on for a reference |
| [`hold_definition`](#hold_definition) | the object defines the symbol `name` as `what`, from the declaration whose name the module or template in scope writes at `span` |
| [`hold_reference`](#hold_reference) | the object refers, at the node the lowering stands on, to the declaration `decl` of the module `origin` by the symbol `name` |
| [`bytes_name`](#bytes_name) | the symbol of the bytes the string `val` linked as `name` points at, which the val's module defines beside it |
| [`declared_naming`](#declared_naming) | which code may name a function, or a private module binding, another object defines, by the flags its interface publishes: foreign for an `ext` and one whose attributes let code mach does not compile name it, program for every other (mach.lower.naming) |
| [`reference_linkage`](#reference_linkage) | the linkage of a reference to a function another object defines, as its definition is seen: one foreign code may name, as an exported one, may be another image's, and one only mach's code names is this image's own |
| [`function_reference_linkage`](#function_reference_linkage) | the linkage of a declaration of the function `decl` of `origin`, which that module defines (`reference_linkage`), named as its interface publishes |
| [`convention_of`](#convention_of) | the convention the function `decl` of module `origin` is called by, as its module's interface publishes it |

---

## Functions

### unit_refers

```mach
pub fun unit_refers(u: *mach.lower.context.Unit, origin: mach.session.module.ModuleId) err[std.allocator.Error]
```

the module `origin` noted among those the unit's code refers to, kept ascending

| Parameter | |
| :--- | :--- |
| `u` | the unit's facts |
| `origin` | the module that defines what the code names |
| **returns** | ok, or the allocator's refusal |

### view_text

```mach
pub fun view_text(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId) View
```

the bytes of the interned `name`

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the interned name |
| **returns** | its bytes, borrowed from the interner |

### symbol_name

```mach
pub fun symbol_name(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId) Id[Name]
```

the handle of the symbol name `name` in the module's names, interned once, by which its
function or global is declared. a refusal faults the builder, which the declaration reports

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the symbol |
| **returns** | the handle |

### external_linkage

```mach
pub fun external_linkage() Linkage
```

the linkage of a symbol another module defines, or a definition every module sees

| Parameter | |
| :--- | :--- |
| **returns** | the linkage |

### image_linkage

```mach
pub fun image_linkage(lc: *mach.lower.context.LowerContext) Linkage
```

the linkage of a definition every module of the image may reach and no other image sees,
`pub` or not, unless `#[export]` says so, and of a reference to a private declaration, which an
instance another module lowers reaches

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the linkage |

### instance_reference_linkage

```mach
pub fun instance_reference_linkage(lc: *mach.lower.context.LowerContext) Linkage
```

the linkage of a reference to an instance another object may define: seen across the image and named only by
mach's code

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the linkage |

### internal_visibility

```mach
pub fun internal_visibility(lc: *mach.lower.context.LowerContext) *mink.model.symbol.Visibility
```

the visibility that keeps a definition inside its image: hidden, or the default where the
format exports only what its export directives name and states no visibility, as PE does

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| **returns** | the visibility |

### function_named

```mach
pub fun function_named(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId) opt[u32]
```

the function of the module named `name`, none when no function is

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the function's symbol |
| **returns** | the function's index |

### global_named

```mach
pub fun global_named(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId) opt[u32]
```

the global of the module named `name`, none when no global is

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the global's symbol |
| **returns** | the global's index |

### hold_signature

```mach
pub fun hold_signature(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId, did: mach.front.ast.id.DeclId, d: *mach.front.ast.decl.Decl) err[mach.base.fail.Fail]
```

the unit holds one function for a symbol, so the `ext fun`s and the definition its modules state
the symbol `name` with, as the function `d` declared by `did` does, state one signature. sema holds
each module to this alone, and this holds the modules of a unit that takes several

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the symbol |
| `did` | the declaration |
| `d` | its syntax |
| **returns** | nothing, or the refusal of a second signature |

### symbol_twice

```mach
pub fun symbol_twice(lc: *mach.lower.context.LowerContext, shown: View, span: opt[mach.base.source.Span]) mach.base.fail.Fail
```

the refusal of a second function or global of the module holding the symbol `shown`, which
only a `#[symbol]` or `#[weak]` name can make, at `span`, or at the node the lowering stands
on for a reference

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `shown` | the symbol's bytes |
| `span` | where to report it, none for the node the lowering stands on |
| **returns** | the phase failure the walk returns |

### hold_definition

```mach
pub fun hold_definition(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId, span: mach.base.source.Span, what: mach.lower.context.Defines) err[mach.base.fail.Fail]
```

the object defines the symbol `name` as `what`, from the declaration whose name the module or
template in scope writes at `span`. one symbol means one thing in a module, so a reference the
object made under it to another module's declaration is refused. a second definition is
object.define_function's and object.define_global's to refuse

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the symbol |
| `span` | where the declaration's name is written |
| `what` | what the object makes of the declaration |
| **returns** | nothing, or the refusal of a clash with a reference |

### hold_reference

```mach
pub fun hold_reference(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId) err[mach.base.fail.Fail]
```

the object refers, at the node the lowering stands on, to the declaration `decl` of the module
`origin` by the symbol `name`. a declaration of a module the object compiles is its own, and
the symbol of any other means what the link binds it to, which the object's own definition of
the symbol would stand in for, so that pair is refused whichever of the two comes first. a
`#[weak]` default of another module is replaced at link by the definition that meets it, so a
reference to one takes no part

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the symbol |
| `origin` | the module referred to |
| `decl` | the declaration there |
| **returns** | nothing, or the refusal of a clash with a definition |

### bytes_name

```mach
pub fun bytes_name(lc: *mach.lower.context.LowerContext, name: mach.base.intern.StrId) res[mach.base.intern.StrId, mach.base.fail.Fail]
```

the symbol of the bytes the string `val` linked as `name` points at, which the val's module defines beside it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `name` | the `val`'s linkage name |
| **returns** | the name with `.bytes` after it |

### declared_naming

```mach
pub fun declared_naming(flags: mach.front.sema.interface.DeclarationFlags) Naming
```

which code may name a function, or a private module binding, another object defines, by the flags its interface
publishes: foreign for an `ext` and one whose attributes let code mach does not compile name it, program for every
other (mach.lower.naming)

| Parameter | |
| :--- | :--- |
| `flags` | the declaration's interface flags |
| **returns** | the naming |

### reference_linkage

```mach
pub fun reference_linkage(lc: *mach.lower.context.LowerContext, named: Naming) Linkage
```

the linkage of a reference to a function another object defines, as its definition is seen: one foreign code may name, as
an exported one, may be another image's, and one only mach's code names is this image's own

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `named` | which code may name it |
| **returns** | the linkage |

### function_reference_linkage

```mach
pub fun function_reference_linkage(lc: *mach.lower.context.LowerContext, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId) res[Linkage, mach.base.fail.Fail]
```

the linkage of a declaration of the function `decl` of `origin`, which that module defines (`reference_linkage`),
named as its interface publishes

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `decl` | the declaration there |
| **returns** | the linkage, or the failure to find the declaration |

### convention_of

```mach
pub fun convention_of(lc: *mach.lower.context.LowerContext, origin: mach.session.module.ModuleId, decl: mach.front.ast.id.DeclId) res[u8, mach.base.fail.Fail]
```

the convention the function `decl` of module `origin` is called by, as its module's interface publishes it

| Parameter | |
| :--- | :--- |
| `lc` | the lowering context |
| `origin` | the declaring module |
| `decl` | the declaration there |
| **returns** | the convention, or the failure to find the declaration |

