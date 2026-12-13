[mach](../README.md) / [compile](README.md) / **named**

# mach.compile.named

which `pub` functions code outside their module may name, worked out over every loaded module before any is keyed

a `pub` function is program (mirl.ir.linkage.Naming) so that other objects may name it by its mangled name. where
no other module's code can name it, its module lowers it unit (mach.lower.naming), so mirl may expand its one call in
place and erase it. the fact is read from what every module has at keying, its parse and its text, since a module
whose object is restored skips its front end, so it holds before resolve and holds whether or not a module's object
is reused:
- a module B can name a function of module M only through a `use` or `fwd` of M, or of a module that forwards M,
  so B can name M's functions where M is among B's imports, `#[testing]` ones included, or among the imports of a
  module B can reach through modules that declare a `fwd`, transitively
- B names M's function `f` only through a path holding it past a `.`: `M.f` in a `use` or `fwd` of it, or `alias.f`
  for an alias of M or of a module forwarding it, as a member or as a type's path. so `f` is named outside M where a
  module that can name M's functions writes `f` there, whatever the `.` follows
so the fact is an over-approximation, a field or another module's function of the same name counting too: it never
calls unit a function another module names. code another module lowers from M's own text, a template's body or a
module-level initializer, and an address M takes of its function, are M's own reading (naming.exposed). every module the load holds is read, those only tests reach included, so a
test build and a plain build of one artifact key and lower each module alike.

each module's fact goes into its object key (compile/cache, key_module) and is a query input its lowering reads
(OUTSIDE), so a module rebuilds when another starts or stops naming one of its functions.

Source: [`src/compile/named.mach`](../../../src/compile/named.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.project`](project.md), [`mach.session.query`](../session/query.md).

| Functions | |
| :--- | :--- |
| [`gather`](#gather) | work out every loaded module's fact into its `outside` and publish it as the module's OUTSIDE input |
| [`outside`](#outside) | whether module m's declaration `decl`, a `pub` function, may be named by code outside m |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OUTSIDE` | `mach.session.query.Kind` | `query.Kind{name: "named outside", role: query.INPUT, owner: query.KEY_MODULE}` | the query input of a module's fact, keyed by its stable index: the outside flags of its declarations |

## Functions

### gather

```mach
pub fun gather(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

work out every loaded module's fact into its `outside` and publish it as the module's OUTSIDE input

### outside

```mach
pub fun outside(m: *mach.compile.project.ModuleEntry, decl: u32) bool
```

whether module m's declaration `decl`, a `pub` function, may be named by code outside m

