[mach](../README.md) / [lower](README.md) / **naming**

# mach.lower.naming

which code may name a function or a module `val` or `var` mach lowers (mirl.ir.linkage.Naming), as its definition and
every declaration of it state it alike

a function code mach does not compile may name is foreign: an `ext`, and one whose attributes fix its name, let a
definition elsewhere replace it, place it by section or offset, or make it a shader's entry or a binding of a shader's
interface (attribute.named_outside). a `pub` function another module may name is program: that module names it by its mangled
name. where the build links its objects into one image whole, a `pub` function no other module names
(compile/named) is read as a private one. a private function is unit, named only by its own module's object and the
pieces of that object's offer, unless code lowered in another object may name it, which is program:
- a body lowered wherever its instances are reached, a generic's, one with comptime parameters or a pack's, names it
- a module-level `val` or `var` initializer names it, whose constant another module may fold in
- something names it other than as the callee of a call, so its address is a value, which comptime code may carry
  into a constant of another module
a module `val` or `var` is named alike, its address a value where `?` takes it or a place within it. a `var` and a
string `val` are program wherever anything names them, since every reference of theirs reads one storage: a test
object shares a `var`'s state with the normal object, and a string `val` is read as the address of its bytes. a
`pub` binding is foreign, as is one an `ext` or its attributes let foreign code name, since compile/named reads
functions alone.
the reading is of the module's own tree alone, so a module's object depends on its own source alone. a test object
reads the same tree and lowers its own local copy of every unit function and binding (gather_defined skips them),
since the normal object may have erased the one it compiled.

naming then follows the offer: once the module's offer is decided, mirl widens to program every unit function and
global an offered body names, transitively (mirl.opt.offer), so a private helper, an `inline("never")` one among
them, never keeps its caller out of the offer.

Source: [`src/lower/naming.mach`](../../../src/lower/naming.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.lower.context`](context.md).

| Functions | |
| :--- | :--- |
| [`defined`](#defined) | the naming of the function `d` the scope's module defines, declared as `did` |
| [`bound`](#bound) | the naming of the module `val` or `var` `d` the scope's module defines, declared as `did` |
| [`exposed`](#exposed) | whether code lowered outside its unit may name the function or module binding `did` of the scope's module, by its own reading |

---

## Functions

### defined

```mach
pub fun defined(ctx: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId, d: *mach.front.ast.decl.Decl) res[Naming, mach.base.fail.Fail]
```

the naming of the function `d` the scope's module defines, declared as `did`

### bound

```mach
pub fun bound(ctx: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId, d: *mach.front.ast.decl.Decl) res[Naming, mach.base.fail.Fail]
```

the naming of the module `val` or `var` `d` the scope's module defines, declared as `did`

### exposed

```mach
pub fun exposed(ctx: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId) res[bool, mach.base.fail.Fail]
```

whether code lowered outside its unit may name the function or module binding `did` of the scope's module, by its
own reading

