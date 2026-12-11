[mach](../../../README.md) / [package](../../README.md) / [git](../README.md) / **member**

# mach.package.git.member

member: git as a member of the source contract, and every other use mach makes of mach-git.
the closure engine opens a source's tables here and works through them, never naming git
itself. both members export the same functions

The directory's root module is [`mach.package.git.member`](../member.md).

| Module | |
| :--- | :--- |
| [`absent`](absent.md) | git where the host cannot run mach-git: every source is out of reach, as under `--offline`, so what dep/ already holds still serves and anything else is refused, and no repository is made |
| [`reached`](reached.md) | git's tables where the host can reach a source through mach-git, assembled from the parts under package/git |

