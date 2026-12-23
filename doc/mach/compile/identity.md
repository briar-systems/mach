[mach](../README.md) / [compile](README.md) / **identity**

# mach.compile.identity

source identity: what a merged definition was made from, independent of how
it was compiled (mink.model.merged)

a module's identity folds its fully qualified name, the digest of its
template source (compile/surface: its tokens without the bodies of tests and
of functions that are not templates, free of comments, layout, paths and
positions), the digests of the files it embeds and the identities of the
modules it imports, so it covers every declaration and every template body an
instance of it can read, transitively.

an instance's identity has the parts mink.model.merged states: its source, a
digest of its symbol and the identities of the modules its typing reads
(sema_instance.reads), then the float relaxations the build permits and
the digest of the build's closed instruction set selection mirl makes of
every merged definition (mirl.target.basis.selection_digest), the two
settings that change what a copy computes or where it runs, apart so a
refusal can say which differed. the compiler, the optimisation setting, the
run-time checks, debug information and every path stay out, so two libraries
built from the same source under any of those settings hold copies that
merge. a build fact the source reads, such as
`$bin.name`, is in no part of its own: it is in the instance's symbol
(compile/facts), so copies that read it differently never meet

the parts are digests cut to 32 and 16 bits: ample against accident, and no
authentication. an object made by hand that copies an identity onto other
code merges with the copies it imitates

Source: [`src/compile/identity.mach`](../../../src/compile/identity.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.compile.project`](project.md), [`mach.front.sema.instance`](../front/sema/instance.md), [`mach.session.module`](../session/module.md), [`mach.session.query`](../session/query.md), [`mach.session.stores`](../session/stores.md).

| Functions | |
| :--- | :--- |
| [`of_module`](#of_module) | the source identity of module `mid` |
| [`of_instance`](#of_instance) | the identity of the instance `item` of symbol `name`, its modules' identities read through `reads` and its types and name in `s`, the stores the reader works |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `SOURCE_IDENTITY` | `mach.session.query.Kind` | `query.Kind{...}` | a module's source identity, keyed by its stable id |

## Functions

### of_module

```mach
pub fun of_module(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId, out: *[32]u8) err[mach.base.fail.Fail]
```

the source identity of module `mid`

| Parameter | |
| :--- | :--- |
| `p` | the project, loaded |
| `mid` | the module |
| `out` | receives the digest |
| **returns** | ok, or why it could not be made |

### of_instance

```mach
pub fun of_instance(p: *mach.compile.project.Project, s: *mach.session.stores.Stores, reads: *mach.session.query.Reads, item: *mach.front.sema.instance.Instance, name: mach.base.intern.StrId) res[u64, mach.base.fail.Fail]
```

the identity of the instance `item` of symbol `name`, its modules' identities read through `reads` and
its types and name in `s`, the stores the reader works

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `s` | the stores the reader works |
| `reads` | reads the identities of the modules it is made from |
| `item` | the instance |
| `name` | its symbol |
| **returns** | the identity its copies carry, or why it could not be made |

