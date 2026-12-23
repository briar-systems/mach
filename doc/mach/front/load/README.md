[mach](../../README.md) / [front](../README.md) / **load**

# mach.front.load

module loading: every module a build reaches, its gates decided and its imports bound

from the modules it is asked for, the loader finds each one they import through the source
provider and has its host parse it, decides each module's declaring gates and binds the public
constants those gates read, in the build target's frame and under every target of a union
build. it leaves a load record on each module, with one `Binding` per import declaration for
name resolution to bind from. the host owns the module table and the parses, and a reload
walks one changed module again and says whether its load surface survived.

The directory's root module is [`mach.front.load`](../load.md).

| Module | |
| :--- | :--- |
| [`binder`](binder.md) | what binds each name at the scope of a module, as its syntax alone shows |
| [`declared`](declared.md) | what a constant's declared type tells a load, which has syntax and no types |

