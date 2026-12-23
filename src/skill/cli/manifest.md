# mach.toml tables and keys

Unknown tables and keys are refused (`manifest.unknown_key`), a required key has no default (`manifest.missing_required`). Ask the compiler instead of guessing:

- `mach project info . target.linux-x86_64.env`: meaning, whether required, what absence means, admitted values there.
- `mach project keys . profile.debug`: a table's keys, values and choices.
- `mach info targets`: valid `arch`, `sys`, `env`, `abi` and `isa`.

```toml
[project]                     # exactly these five keys
id      = "app"               # letters, digits, _. heads every `use` path
version = "0.1.0"             # semver major.minor.patch[-pre][+build]
mach    = "^8"                # compiler range, required in every manifest of the closure
src     = "src"
work    = "out/{target.name}/{profile.name}"

[target.linux-x86_64]         # the name -t takes. `native` is reserved
arch = "x86_64"
sys  = "linux"
abi  = "sysv64"
# env = "gnu"                 # needed on linux to link a system library
# runner = ["qemu-aarch64", "{artifact.out}"]   # how run and test launch a program

[profile.debug]               # at least one profile
default  = true
optimize = false
debug    = true
simd     = "scalarize"        # or "require": refuse any vector op expanded to scalars

[artifact.app]
kind    = "bin"               # bin static shared object module
entry   = "bin/main.mach"     # relative to src. only what it reaches by use and fwd is built
out     = "{project.work}/bin/app{artifact.suffix}"
targets = ["*"]

[dep.std]                     # keys and rules in the cli topic
git     = "https://github.com/briar-systems/mach-std"
version = "^11.0.0"
pin     = "e0f0c11ebc45d0d873631be79ccfefc2a09d21bf"
```

| Table | Required | Optional |
|---|---|---|
| `[project]` | `id version mach src work` | none |
| `[target.<n>]` | `arch sys abi` | `env isa ext facts code_model of platform base stack_reserve stack_commit runner` |
| `[profile.<n>]` | `optimize debug simd` | `default checks allow passes relax fold symbols sections unwind linker_relax` |
| `[artifact.<n>]` | `kind entry targets`, `out` unless `object` | `default need link linkage export subsystem icon manifest sections size pad region` |
| `[family.<n>]` | as artifact, `entry` a glob, `out` naming `{member}` | as artifact, no `export` |
| `[step.<n>]` | `argv in out` | `need env env_in timeout` |
| `[link.<n>]` | `source sys arch abi`, plus `name` or `path` | `export symbols include load kind dir current_version compatibility_version` |
| `[dep.<id>]` | `git` with `version` or `ref`, or `path` | `pin` |

- With no `[target]` table the host is the only target, named `native`.
- `checks` (run-time index, tag payload and `#[param]` checks) absent: on when not optimizing and the target can trap. `fold` absent: `safe` when optimizing, else `none`.
- One profile at most is `default = true`. Several artifacts may be: `build` takes them all, `test` and `run` need one.
- `linkage` (`pie`, `dynamic`, `static`) is for `bin` only. `export = true` marks the one `static` or `shared` library whose link requirements travel to consumers. A `shared` library exports only `#[export]` declarations, `pub` is not enough.
- A link's `sys`, `arch` and `abi` are arrays, `["*"]` for any. `link = ["c"]` on an artifact names `[link.c]` (the `ffi` topic).

## Path templates

| Variable | Where | Expands to |
|---|---|---|
| `{project.work}` | everywhere but `work` | the root project's expanded work directory |
| `{target.name}`, `{target.arch}`, `{target.sys}`, `{target.abi}` | everywhere | the selected target |
| `{profile.name}` | everywhere | the selected profile |
| `{artifact.suffix}` | an artifact's or family's `out` | `.exe`, `.a`/`.lib`, `.so`/`.dylib`/`.dll`, `.spv`/`.wasm`, or nothing |
| `{member}` | a family's `out` | the member's path, as `clouds/compose` |
| `{artifact.<name>.out}` | any path but that artifact's own `out`, and `#[embed]` | output of an artifact listed in `need` |
| `{artifact.out}` | a `runner` | the program being launched |

Output paths are relative to the project root, so write `{project.work}` to mean build output. A dependency's `out` must start with it. Keep `{target.name}` and `{profile.name}` in `work`. Two artifacts resolving to one path are refused (`output.collision`).

## Steps and families

```toml
[step.gen]
argv = ["cp", "assets/greeting.txt", "{project.work}/gen/greeting.txt"]   # no shell: write ["sh", "-c", "..."]
in   = ["assets/*.txt"]                          # must match. wildcards in the last segment, after optional **
out  = ["{project.work}/gen/greeting.txt"]       # exact paths

[family.tool]                                    # one artifact per source the glob matches
kind    = "bin"
entry   = "tools/*.mach"                         # src/tools/alpha.mach is member tool.alpha
out     = "{project.work}/tools/{member}{artifact.suffix}"
targets = ["*"]
```

- A step runs only when demanded: an artifact or step lists it in `need` (`step.gen`, `artifact.helper`, globs stay within their category), or a `local` link's `path` matches its `out`.
- It reruns when its declared inputs, command or `env` change or an output was altered. An inherited variable counts only if `env_in` names it.
- It sees `MACH_TARGET_ARCH`, `MACH_TARGET_SYS`, `MACH_TARGET_ABI`.
- Keep its outputs out of `{project.work}/obj/<id>/`, `.cache/` and `.stage/`.
- Select members by name or glob: `mach build . -a 'tool.*'`, `mach run . -a tool.beta`.

## Editing with mach project

Edits pass the same checks as a build, so one that would leave the manifest unloadable is refused and nothing is written.

```sh
mach project get    . profile.release.optimize
mach project set    . profile.release.debug=true artifact.app.default=true
mach project set    . 'profile.debug.allow+=import.unused'     # += and -= on lists
mach project unset  . profile.debug.allow                      # a written key, never a required one
mach project add    . profile bench --from release optimize=true
mach project remove . target windows-x86_64
mach project rename . artifact app server                      # rewrites every reference
mach project set    . profile.release.debug=true --dry-run     # print the diff, write nothing
# wrong: mach project set . profile.release.simd=fast -> manifest.invalid_value
```

`remove` of an entry something still names is `manifest.referenced`. `add . dep <id>` writes the table but fetches nothing, so use `mach dep add`. `mach project edit` is interactive, not for agents.
