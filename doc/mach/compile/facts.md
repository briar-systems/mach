[mach](../README.md) / [compile](README.md) / **facts**

# mach.compile.facts

the build facts each module's templates read, worked out over every loaded module before any is keyed

an instance is a merged definition: the link keeps one copy of those its objects hold under one name. two builds
of one source can link into one image and still read a comptime path differently, as two static libraries read
`$bin.name`, so copies of an instance that reads such a path are different code. they are told apart by name: an
instance is named for the facts of the modules it reads (lower/mangle), so each library keeps its own copy.

a module's facts are one digest over every path of its template source (compile/surface: its source without the bodies
of tests and of functions that are not templates) that front/comptime/path marks as varying, with the value it has in
this build, and over the facts of every module it imports, so it covers each folded constant, gate and
template an instance's code can hold. zero is a module that reads none, whose instances keep their plain names.

what the names tell apart is instances alone. a definition that is no instance has one symbol an image, so an
instance that calls a plain function or loads a module-level binding reaches the one definition the link chose.

the fact is an over-approximation: a module that reads a path in one template names every instance of its others for
it too, which costs a link of differing builds a copy and never merges two that differ.

Source: [`src/compile/facts.mach`](../../../src/compile/facts.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.project`](project.md), [`mach.session.query`](../session/query.md).

| Functions | |
| :--- | :--- |
| [`gather`](#gather) | work out the facts of every loaded module into the session's module registry |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `FACTS` | `mach.session.query.Kind` | `query.Kind{...}` | the query input of a module's facts, keyed by its stable index: their digest, which the names of the instances its code reaches read |

## Functions

### gather

```mach
pub fun gather(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

work out the facts of every loaded module into the session's module registry

| Parameter | |
| :--- | :--- |
| `p` | the project, its load walk finished and its comptime scopes frozen |
| **returns** | ok, or the allocator's refusal |

