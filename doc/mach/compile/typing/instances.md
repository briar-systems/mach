[mach](../../README.md) / [compile](../README.md) / [typing](README.md) / **instances**

# mach.compile.typing.instances

the instances every module asks for, each typed by a job and published as its INSTANCE_SEMA

an instance's body asks for further instances, so they are typed in rounds: a round types every instance
met and not typed yet, and what its bodies ask for makes the next. each module's own closure runs after
(passes.INSTANCES) and finds its instances typed, so how the rounds fell shows in nothing it gives

Source: [`src/compile/typing/instances.mach`](../../../../src/compile/typing/instances.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.compile.project`](../project.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | types every instance the build's modules ask for, and publishes them |

---

## Functions

### run

```mach
pub fun run(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

types every instance the build's modules ask for, and publishes them

| Parameter | |
| :--- | :--- |
| `p` | the project, every module it needs typed in the open operation |
| **returns** | ok, an instance that failed answering for itself when it is read, or the failure that ends the pass |

