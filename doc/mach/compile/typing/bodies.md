[mach](../../README.md) / [compile](../README.md) / [typing](README.md) / **bodies**

# mach.compile.typing.bodies

the bodies of every module with no typing current, each typed by a job and published as its SEMA

a module's bodies read what other modules declare, which the owner typed already, and one thing more:
what another's array, record or case constant is worth, which that module's own bodies give. a job waits
for the jobs of the modules it may read one of, and reads it in the layer that job left

Source: [`src/compile/typing/bodies.mach`](../../../../src/compile/typing/bodies.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.compile.project`](../project.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | types the bodies of every module with none current, and publishes them |

---

## Functions

### run

```mach
pub fun run(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

types the bodies of every module with none current, and publishes them

| Parameter | |
| :--- | :--- |
| `p` | the project, what its modules declare typed in the open operation |
| **returns** | ok, a module that failed answering for itself when its SEMA is read, or the failure that ends the pass |

