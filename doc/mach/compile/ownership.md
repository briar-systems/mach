[mach](../README.md) / [compile](README.md) / **ownership**

# mach.compile.ownership

which unit of a build holds each instance two or more of its modules reach

a generic instance belongs to no module, so every object that reaches one could hold a copy, and the link keep one.
where the build links all its objects into one image, the instances more than one module reaches are shared instead:
the first module in the build's order whose code reaches one owns it and defines it, and every other object refers to
that definition. an instance one module reaches stays a copy of its object's.

what each module asks for is its finished demand (compile/demand), so the owners are settled once every module is
typed and before any is lowered, by one walk over the plain modules (project.Load) in their fixed order. the order
and the threads the modules were typed on decide nothing, and a test build settles what the artifact's build does.

any module whose code reaches a shared instance comes after its owner, so a unit never waits for a later one. a module
the walk did not see reach it, as through a constant holding the function's address, may come before the owner, and
then holds a copy as though nothing were shared. so may a module's tests. a copy and the shared definition are one
merged definition (mink.model.merged), so the link keeps either.

what a module holds and refers to is a query input its lowering and its codegen read (OWNERS) and part of what its
object's record is held to (compile/cache, owners_settled). it covers what each shared instance's code is made from
(cache.instance_key), since an object that holds no copy of one may still expand a call of it in place.

Source: [`src/compile/ownership.mach`](../../../src/compile/ownership.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.compile.project`](project.md), [`mach.session.module`](../session/module.md), [`mach.session.query`](../session/query.md).

| Type | | |
| :--- | :--- | :--- |
| [`Holding`](#holding) | `tag` | how an object holds an instance its code reaches |

| Functions | |
| :--- | :--- |
| [`one_image`](#one_image) | whether the build links all its objects into one image, so a symbol one of them leaves out is another's to define |
| [`applies`](#applies) | whether the build shares instances: it links one image of objects that hold merged definitions, each of one module |
| [`holding`](#holding-1) | how the object of the module at `place` in the order holds the instance `name` |
| [`settle`](#settle) | settle the owners of the build's shared instances, each module's `place` and `owned` and the digest of its summary, and publish the digests |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `OWNERS` | `mach.session.query.Kind` | `query.Kind{...}` | the query input of what a module holds and refers to, keyed by its stable index: the digest of its summary |

## Types

### Holding

```mach
pub tag Holding: u8 {
    copy;
    owned;
    elsewhere: mach.session.module.ModuleId;
}
```

how an object holds an instance its code reaches

| Case | Payload | |
| :--- | :--- | :--- |
| `copy` |  | a copy of its own, which the link merges with every other |
| `owned` |  | the definition the build's other objects refer to |
| `elsewhere` | `mach.session.module.ModuleId` | a reference to the definition of the module that owns it |

## Functions

### one_image

```mach
pub fun one_image(p: *mach.compile.project.Project) bool
```

whether the build links all its objects into one image, so a symbol one of them leaves out is another's to define. an
archive's members, of which a later link takes only some, and objects for a later link are not. a test build lowers
the objects as the artifact's build does

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | true when it does |

### applies

```mach
pub fun applies(p: *mach.compile.project.Project) bool
```

whether the build shares instances: it links one image of objects that hold merged definitions, each of one module

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | true when it does |

### holding

```mach
pub fun holding(p: *mach.compile.project.Project, name: mach.base.intern.StrId, place: u32, test_object: bool) Holding
```

how the object of the module at `place` in the order holds the instance `name`

| Parameter | |
| :--- | :--- |
| `p` | the project, its owners settled |
| `name` | the instance's symbol |
| `place` | the module's place |
| `test_object` | the object is the module's test object, which defines nothing for another |
| **returns** | how it holds it |

### settle

```mach
pub fun settle(p: *mach.compile.project.Project, instances: *mach.session.query.Kind, total: *[32]u8) err[mach.base.fail.Fail]
```

settle the owners of the build's shared instances, each module's `place` and `owned` and the digest of its summary,
and publish the digests. a build that shares none has no owner and a zero digest throughout

| Parameter | |
| :--- | :--- |
| `p` | the project, between query operations. where it shares instances every emitted module's demand is made |
| `instances` | the kind of the product a module's demand is (demand.put) |
| `total` | receives the digest of the plain modules in their order with what each owns, zero where nothing is shared: while it is the same, so is what every module holds and refers to |
| **returns** | ok, or the failure |

