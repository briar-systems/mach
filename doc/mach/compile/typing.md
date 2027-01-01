[mach](../README.md) / [compile](README.md) / **typing**

# mach.compile.typing

the typing pass: every module the build needs typed, then every instance they ask for

the owner types what each module declares, in the load's order, which is all an importer reads of it.
the bodies of every module (typing/bodies) and then the instances (typing/instances) run as jobs, each
in stores of its own over the session's (mach.compile.jobs), and the owner publishes each as the query
product it is, in the jobs' order. nothing a build gives depends on how many threads ran them

Source: [`src/compile/typing.mach`](../../../src/compile/typing.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.project`](project.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | type every module whose front end the build did not skip, and the instances their code asks for |

---

## Functions

### run

```mach
pub fun run(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

type every module whose front end the build did not skip, and the instances their code asks for. a
rejected module is one module's answer, so the pass carries on over the rest and answers for all at the
end. an internal failure ends it where it met it. its row is the caller's to open and close, around the
store settling, so what it reports lands before its row

| Parameter | |
| :--- | :--- |
| `p` | the project, in an open operation |
| **returns** | ok, `reported` where a module or an instance was rejected, or the failure that ended the pass |

