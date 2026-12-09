[mach](../../README.md) / [host](../README.md) / **output**

# mach.host.output

output: how a compiler-controlled file reaches its final name. an artifact's
image, an `obj/` object and every cache entry go through `through_temporary`,
and a file in the source tree goes through `replace`. both write a sibling
temporary and rename it over the destination, so a reader never sees a torn
file and a failed or interrupted write leaves the previous one intact. the
rest of what a build writes under `out/` is regenerable by the next build or
`mach clean`, so `bytes` and `writer` write it in place with no staging, lock
or journal: the `--emit` view texts, the object `-o` copies out and a build
step's stamp. the build owns its output layout: `directory` and `reserve`
replace a stale entry of the wrong kind, and every failure names the path and
the operation through `fail.refusal`

The directory's root module is [`mach.host.output`](../output.md).

| Module | |
| :--- | :--- |
| [`layout`](layout.md) | the layout a build owns beneath a cell's expanded `[project].work`: where its objects, IR, assembly, tests, compiler state, step staging and dependency artifacts go |
| [`remove`](remove.md) | descriptor-relative removal beneath a project root: every component is opened without following symlinks so no part of the path is resolved as a string and a link out of the tree is refused rather than followed |

