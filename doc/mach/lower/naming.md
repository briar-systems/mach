[mach](../README.md) / [lower](README.md) / **naming**

# mach.lower.naming

which code may name a function mach lowers (mirl.ir.linkage.Naming), as its definition and every declaration of it
state it alike

a function code mach does not compile may name is foreign: an `ext`, and one whose decorators fix its name, let a
definition elsewhere replace it, place it by section or offset or make it a shader's entry
(decorator.named_outside). every other `pub` function is program: other modules name it by its mangled name. a
private function is unit, named only by its own module's object and the pieces of that object's offer, unless code
lowered in another object may name it, which is program:
- a body lowered wherever its instances are reached, a generic's, one with comptime parameters or a pack's, names it
- a module-level `val` or `var` initializer names it, whose constant another module may fold in
- something names it other than as the callee of a call, so its address is a value, which comptime code may carry
  into a constant of another module
the reading is of the module's own tree alone, so a module's object depends on its own source alone. a test object
reads the same tree and lowers its own local copy of every unit function (gather_defined skips them), since the
normal object may have erased the one it compiled.

Source: [`src/lower/naming.mach`](../../../src/lower/naming.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.front.ast.decl`](../front/ast/decl.md), [`mach.front.ast.id`](../front/ast/id.md), [`mach.lower.context`](context.md).

| Functions | |
| :--- | :--- |
| [`defined`](#defined) | the naming of the function `d` the scope's module defines, declared as `did` |
| [`exposed`](#exposed) | whether code lowered outside its unit may name the private function `did` of the scope's module |

---

## Functions

### defined

```mach
pub fun defined(ctx: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId, d: *mach.front.ast.decl.Decl) res[Naming, mach.base.fail.Fail]
```

the naming of the function `d` the scope's module defines, declared as `did`

### exposed

```mach
pub fun exposed(ctx: *mach.lower.context.LowerContext, did: mach.front.ast.id.DeclId) res[bool, mach.base.fail.Fail]
```

whether code lowered outside its unit may name the private function `did` of the scope's module

