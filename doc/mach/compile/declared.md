[mach](../README.md) / [compile](README.md) / **declared**

# mach.compile.declared

what the loaded modules declare for the phases after the load: each
declaration's export and import link names, the strings its attributes
evaluate to, the files it embeds, the functions other modules may name
(compile/named) and the build facts its templates read (compile/facts),
recorded once the load walk has bound every constant a live declaration can
name

Source: [`src/compile/declared.mach`](../../../src/compile/declared.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.project`](project.md), [`mach.session.module`](../session/module.md).

| Type | | |
| :--- | :--- | :--- |
| [`Embedded`](#embedded) | `rec` | one file a module embeds |

| Functions | |
| :--- | :--- |
| [`gather`](#gather) | record what every loaded module declares for the phases after the load, in the order each reads the one before: the strings its attributes evaluate to, the link names its declarations take, the files it embeds, the functions other modules may name and the build facts its templates read |
| [`register_import_libraries`](#register_import_libraries) | bind each `#[library]` attributed ext import of the emitted modules to its library |
| [`module_embeds`](#module_embeds) | the files the live declarations of module mid embed, each path owned by the caller in p.s.alloc |

---

## Types

### Embedded

```mach
pub rec Embedded {
    path:  str;
    align: u32;
}
```

one file a module embeds

| Field | Type | |
| :--- | :--- | :--- |
| `path` | `str` | its resolved path, owned by the caller in p.s.alloc |
| `align` | `u32` | the alignment its bytes are placed at, the word of the output it names, 1 otherwise |

## Functions

### gather

```mach
pub fun gather(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

record what every loaded module declares for the phases after the load, in the order each reads the one before: the
strings its attributes evaluate to, the link names its declarations take, the files it embeds, the functions other
modules may name and the build facts its templates read

| Parameter | |
| :--- | :--- |
| `p` | project whose load walk is finished and whose modules are registered |
| **returns** | ok, or the first failure |

### register_import_libraries

```mach
pub fun register_import_libraries(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

bind each `#[library]` attributed ext import of the emitted modules to its library

| Parameter | |
| :--- | :--- |
| `p` | project whose emitted modules are walked in emit order |
| **returns** | ok, or a failure naming both declarations when two attribute one import to different libraries, an attributed import with no link name, or the failure of interning or registering a name |

### module_embeds

```mach
pub fun module_embeds(p: *mach.compile.project.Project, mid: mach.session.module.ModuleId, paths: *std.collections.vector.Vector[Embedded]) err[mach.base.fail.Fail]
```

the files the live declarations of module mid embed, each path owned by the caller in p.s.alloc

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `mid` | the module |
| `paths` | the list the files are appended to |
| **returns** | ok, or the failure |

