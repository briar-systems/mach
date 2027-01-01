[mach](../../README.md) / [compile](../README.md) / **typing**

# mach.compile.typing

the typing pass: every module the build needs typed, then every instance they ask for

the owner types what each module declares, in the load's order, which is all an importer reads of it.
the bodies of every module (typing/bodies) and then the instances (typing/instances) run as jobs, each
in stores of its own over the session's (mach.compile.jobs), and the owner publishes each as the query
product it is, in the jobs' order. nothing a build gives depends on how many threads ran them

The directory's root module is [`mach.compile.typing`](../typing.md).

| Module | |
| :--- | :--- |
| [`bodies`](bodies.md) | the bodies of every module with no typing current, each typed by a job and published as its SEMA |
| [`instances`](instances.md) | the instances every module asks for, each typed by a job and published as its INSTANCE_SEMA |
| [`reading`](reading.md) | what one typing job reads of products, and how the owner publishes the product the job made |

