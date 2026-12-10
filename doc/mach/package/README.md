[mach](../README.md) / **package**

# mach.package

the dependency manager behind `mach dep` and `mach init`. it reads a project's
dependency closure from its manifests, resolves version ranges against the releases a
source publishes, records each dependency's pin in the root manifest, realizes every
dependency flat under dep/ as plain files, and checks a realized closure against all of it.
a build never reaches it: the driver only locates what dep/ holds (compile/closure.mach).

a pin is the `pin` key of a `[dep.<id>]` table, the identity its source realizes it at, and
nothing else records one: no lock file and no repository metadata. dep/\<id> holds the files
of that identity and the record of which identity it holds, so `mach dep pull` rebuilds dep/
from the manifest alone, and a project may commit dep/ or leave it out of its repository.

the closure engine (closure, resolve, edit, list, verify) works through two contracts, so a
new source is a new member and not a new engine:

- source.mach: where a dependency's releases and files come from
- report.mach: where results, notes, fetches and failures go while it works

git, under package/git, is the member of the first and the one outside tool mach runs;
path.mach realizes a dependency declared by a local path, and scratch.mach makes the
temporary storage every part writes, released when the command ends. this module holds what
every part shares: the slot layout under dep/, the realization record and the identity rule

The directory's root module is [`mach.package`](../package.md).

| Module | |
| :--- | :--- |
| [`agreement`](agreement.md) | agreement: one package pinned at one identity across a whole dependency closure |
| [`closure`](closure.md) | closure: the walk every dependency command shares |
| [`edit`](edit.md) | edit: the commands that change a project's dependencies: add and remove edit the manifest's [dep] tables, update moves selectors, and each writes the pins the closure it leaves needs into the manifest |
| [`git`](git.md) | git: the one outside tool mach runs |
| [`list`](list.md) | list: what `mach dep list` shows: each root declaration with its winning selection, the pin the manifest holds for it, its state and its source, and under it every requirement of the identity that selection overrides |
| [`path`](path.md) | path: the member that realizes a dependency declared by a local `path` |
| [`pull`](pull.md) | pull: `mach dep pull`, which realizes a project's dependency closure at the pins its manifest holds and refuses one that pins a package at more than one identity |
| [`report`](report.md) | where dependency management reports while it works |
| [`resolve`](resolve.md) | resolve: version resolution over a project's closure |
| [`resolver`](resolver.md) | dependency version resolution: PubGrub over the releases each identity lists |
| [`scratch`](scratch.md) | scratch: the one place the dependency manager makes temporary storage (a git output capture, the bare repository release candidates are fetched into) |
| [`source`](source.md) | the source contract: where a dependency named by a url comes from |
| [`verify`](verify.md) | verify: `mach dep verify`, which checks a realized closure without changing it |

| Directory | |
| :--- | :--- |
| [`git/`](git/README.md) | git: the one outside tool mach runs |

