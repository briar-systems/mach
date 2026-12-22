# Mach compiler commands

## Rules that habits from cargo, go, zig, make and cc get wrong

Every command names its project. The working directory decides nothing.
```sh
mach build .
# wrong: mach build -> cli.operand
```

A build never fetches. A missing dependency is refused, naming the command that realizes it. Only `mach dep update` moves a pin.
```sh
mach dep pull .
# wrong: mach check . (with dep/helper absent) -> dep.unrealized
```

`mach run` never builds. After an edit it runs the old program until the next `mach build`.
```sh
mach build . && mach run . -- one two
# wrong: mach run . (nothing built yet) -> artifact.not_built
```

The flags of mach 6 and of cc are refused, each naming its replacement.
```sh
mach build . --debug --no-optimize --threads 8 --emit ir --emit exe
# wrong: mach build . -g -> cli.flag_removed
# wrong: mach build . -O2 -> cli.flag_removed
# wrong: mach build . -O0 -> cli.flag_removed
# wrong: mach build . --jobs 4 -> cli.flag_removed
# wrong: mach build . --emit-ir -> cli.flag_removed
# wrong: mach build . --pie -> cli.flag_removed
```

A project build that changes the profile with `-O`, `--debug`, `--checks` or `--set` would overwrite the profile's artifacts, so it must say where the output goes with `-o` (one cell) or `-w` (a work directory). An entry build and `mach test` need neither.
```sh
mach build . -O -o out/fast
# wrong: mach build . -O -> cli.flag_conflict
# wrong: mach build . -O -o ../fast -> output.path_invalid
```

`-t` and `-p` name tables the manifest declares, not triples. `-t native` is the declared target that matches the host. Quote a glob so the shell leaves it alone.
```sh
mach build . -t linux-aarch64 -p release
mach build . -t 'linux-*'
# wrong: mach build . -t aarch64-linux-gnu -> selection.unknown
```

`mach run` takes exactly one cell, and `--all` does not apply to it.
```sh
mach run . -t linux-x86_64
# wrong: mach run . -t 'linux-*' -> selection.ambiguous
# wrong: mach run . --all -> cli.flag_inapplicable
```

A pair flag is given once. `-v` and `-q` do not combine.
```sh
# wrong: mach build . --debug --no-debug -> cli.flag_repeated
# wrong: mach test . -v -q -> cli.flag_conflict
```

`mach project info` takes `-t` and `-p` and resolves `work` and each artifact's `out` for the one (target, profile) they name, so a tool asks where a build writes without building. It lists every artifact, so it takes no `-a` and no `--all`, and an `artifact` record holds one `out`, so a selection of several targets or profiles is refused. With `-p` alone each artifact keeps its own default target.
```sh
mach project info . -t linux-aarch64 -p release --report lines
# wrong: mach project info . -t 'linux-*' -> selection.ambiguous
# wrong: mach project info . --all -> cli.flag_unknown
```

`mach check` takes the selection flags, `-v`/`-q`, `--declassified`, `--dep-warnings` and an entry file's inputs (`--source`, `-k`, `--linkage`, `--env`, `--abi`, `--isa`, `--ext`, `--code-model`), so `mach check hello.mach --source std=dep/std` checks anything `mach build hello.mach` builds. It writes nothing and takes no `-o` or `--set`. It stops before code generation, so only `mach build` reports an `asm` block's instructions (`asm.syntax` on an instruction, `asm.extension`, `asm.unsupported`), `spirv.*` and `op.*`, `secret.unverifiable` and `secret.target_*`, and `link.*`. A clean check is not a clean build.
```sh
# wrong: mach check . -o x -> cli.flag_unknown
```

`mach check --syntax <file|->` only lexes and parses one file, or stdin for `-` (named `<stdin>` in diagnostics), with no project, source root or target, and reports as `mach check` does, `--report json` included. A type or name error passes it. It takes `--report`, `-v` and `-q` only, and stdin is read by `--syntax` alone.
```sh
printf 'fun f() {}\n' | mach check --syntax - --report json
# wrong: mach check - -> cli.operand
# wrong: mach check --syntax main.mach -t linux-x86_64 -> cli.flag_inapplicable
```

There is no lock file. A git dependency's pin is the `pin` key of its `[dep.<id>]` table, a full commit id that `dep add` and `dep update` write, and an identity reached only through another dependency is pinned by a `[dep.<id>]` table holding `pin` alone. Never write a pin by hand. A `mach.lock` is read by nothing.

## Command line

```text
mach <command> [options] <path> [operands]
```

- `<path>` is a project directory or its `mach.toml`. `mach build` and `mach check` also take an entry `.mach` file.
- A value is the next word or follows `=`: `--report json`, `--report=json`. `--report` may also come before the command word.
- `mach <command> --help` or `mach help <command>` lists every flag. `mach --version` prints the version.

| Command | Does |
|---|---|
| `build <path\|entry.mach> [inputs...]` | compile and link every selected cell |
| `check <path\|entry.mach>`, `check --syntax <file\|->` | parse, resolve and type-check the selected cells, write nothing, or only lex and parse one file |
| `run <path> [-- args]` | launch the program a build already wrote for one cell |
| `test <path> [inputs...]` | build the tests the selected artifact reaches and run each in its own process |
| `fmt <path\|file\|->` | rewrite source in the one canonical layout |
| `migrate <path>` | rewrite a project from the previous major's spelling |
| `clean <path>` | remove the build output of every cell `build --all` plans |
| `dep <sub> <path> ...` | list, add, remove, update, pull, outdated, verify |
| `project <sub> <path> ...` | show and edit `mach.toml` |
| `init <dir>` | create a project that builds and runs with no edits |
| `doc <path>` | write reference pages from doc comments |
| `info [targets]` | the host target, or every target the compiler builds for |
| `lsp` | the language server on stdin and stdout, takes no path |
| `skill [topic]` | these skills, the core and one topic each |

### Flags shared by build, check, test and run

| Flag | Effect |
|---|---|
| `-a, --artifact <pattern>` | select `[artifact.*]` and family members, repeatable |
| `-t, --target <pattern>` | select `[target.*]`, repeatable |
| `-p, --profile <pattern>` | select `[profile.*]`, repeatable |
| `--all` | `*` on every axis no flag names (not on `run`) |
| `-v`, `-vv` | a log line per phase as it closes, `-vv` per module too, on stderr (not on `run`) |
| `-q, --quiet` | drop results and the live line, keep diagnostics (not on `run`) |
| `--report <human\|json\|lines>` | records on stderr instead of text |
| `--dep-warnings` | also show dependencies' warnings (not on `run`) |

### build

| Flag | Effect |
|---|---|
| `-o, --output <path>` | the linked artifact's path, a canonical relative path inside the project. One cell only |
| `-w, --work-dir <path>` | another work directory for this build |
| `-O, --optimize` / `--no-optimize` | override the profile's `optimize` |
| `--debug` / `--no-debug` | override `debug` |
| `--checks` / `--no-checks` | override `checks` (run-time index and tag payload checks) |
| `--set <key>=<value>` | write a profile, target or artifact key for this invocation |
| `--emit <asm\|ir\|ir-opt\|obj\|exe>` | products to write, once each. Default `exe`. Views land in `{work}/asm/<artifact>/` as `.masc`, and `ir/<artifact>/` and `ir-opt/<artifact>/` as `.mirl`. Without `exe` nothing links and `-o` is refused |
| `--threads <n>` | compile and link threads |
| `--no-cache` | rebuild without reusing cached objects or steps |
| `--plan` | print the cells, tuple, entry, outputs and phases, build nothing |
| `--verify` | run the IR and code generation verifiers |
| `--passes` | print each optimization pass that changed a function |
| `-l <name>`, `-L <dir>`, `-F <dir>` | link a library by name, add a library or framework search directory |
| `-k`, `--linkage`, `--env`, `--abi`, `--isa`, `--ext`, `--code-model`, `--source` | entry builds only, refused on a project as `cli.flag_inapplicable` |

An operand after the project is a link input named by path (`x/libfoo.a`, `./foo.o`), read against the working directory. A bare name is refused: use `-l`.
```sh
mach build . vendor/libz.a -l m
# wrong: mach build . libfoo -> cli.operand
```

`--set` writes `optimize`, `debug`, `checks`, `simd`, `fold`, `passes`, `passes.<name>`, `relax`, `linker_relax`, `symbols`, `sections`, `unwind` and `allow` over every profile, `platform`, `base`, `stack_reserve` and `stack_commit` over every target, and `subsystem` over every artifact. The value is TOML unless the key is string-shaped. The levers apply in order: profile, then `--set`, then `-O`/`--debug`/`--checks`, so `--set optimize=false -O` optimizes.
```sh
mach build . --set simd=require --set passes.licm=false -o out/strict
# wrong: mach build . --set default=true -o x -> cli.flag_value
```

### run

`-a`, `-t`, `-p` pick the one cell. With no `-a` it takes the sole `bin` the target builds, or the one marked `default = true`. `-o <path>` runs what a build wrote with that `-o`. `--runner <cmd>` launches `<cmd> <program> <args>`, replacing the target's `runner`. `--timeout 30s` stops it. A target that is not the host's and declares no runner is refused (`target.not_runnable`). The exit status is the program's.
```sh
mach run . -t linux-aarch64 -p release --runner qemu-aarch64 -- --verbose
```

### test

| Flag | Effect |
|---|---|
| `--filter <substr>` | run tests whose qualified name `module#test` contains it |
| `--list` | print each `module#test` and its object, run nothing |
| `--include-deps` | also run dependencies' tests |
| `--timeout <dur>` | per test, default `60s` |
| `--threads <n>` | tests run at once |
| `--runner <cmd>` | replace the target's runner, one cell only |
| `--allow-unrunnable` | succeed when nothing selected could run on this host |
| `-O`, `--debug`, `--checks`, `--set`, `-w`, `--no-cache`, `-l/-L/-F` | as for build |

`mach test` needs one artifact: the sole one, or the one marked `default = true`. A (target, profile) that is not the host's and has no runner is built and reported `skipped ... not native to this host`. A run where nothing could run exits 1 unless `--allow-unrunnable`. A failure prints `error[test.failed]` with `note rerun it alone with <dispatcher> <index>`: run that command to reproduce one test. Captured output of a failed test is kept at `{work}/test/<artifact>/log/<index>.log`. Test status codes (0 pass, 77 skip, other fail) are in the core skill.

### fmt, migrate, clean, doc, init, info, lsp

- `mach fmt .` formats the project's own source in place, `mach fmt file.mach` one file, `mach fmt -` stdin to stdout. There is no layout configuration. `--check` writes nothing, prints `differs <file>` and exits 1 when any file would change.
- `mach migrate .` (below).
- `mach clean .` removes `obj/`, `ir/`, `ir-opt/`, `asm/`, `.cache/`, `.stage/`, `test/`, `dep/` and every artifact output of each cell `build --all` plans. It does not reach output a build wrote with `-o` or `-w`.
- `mach doc .` writes pages under `doc/<id>`, or `-o <dir>` for `<dir>/<id>`. It refuses `-a` and `-t`.
- `mach init <dir>` writes `mach.toml` (six targets, `debug` and `release`), `src/bin/main.mach` and std under `dep/std`, and no git file. `--kind lib` makes a `static` artifact with entry `src/lib/<id>.mach` and `export = true` (`--kind bin` is the default). `--name <id>` sets the id (default the directory name with `-` as `_`). `--no-std` declares nothing, reads no network and writes an empty entry, for a library only. `--git` makes a repository and a `.gitignore`. The flags compose. `--force` scaffolds over an existing project.
- `mach info` shows the host (version, `<sys>-<arch>`, isa, env, abi, code model, linkage, object format). `mach info targets` lists every `<sys>-<arch>` with its envs, abis, code models, linkages and `--emit` views, then each target's isas (default `*`, for a target that needs `--isa` the lowest its convention accepts) and each architecture's ext names, defaults marked `*`, and `needs --isa` where a target must name one. Use it to fill a `[target]` table.
- `mach lsp` is started by an editor. It takes no path.
- `mach check . --declassified` lists every declassification once the project checks: see `mach skill secrecy`.

### skill

```sh
mach skill                  # the core skill and the index of topics
mach skill cli              # one topic
mach skill --export skills  # each skill as skills/<name>/SKILL.md, core as mach, topics as mach-<topic>
```

An unknown topic is refused as `cli.operand`, naming the topics. The skills ship inside the compiler, so they describe the release that prints them.

## Selection

A cell is one artifact on one target in one profile. An axis no flag names takes the manifest's default:

| Axis | Default |
|---|---|
| target | the declared target matching the host (`native`). A named artifact with one declared target settles it |
| profile | the only profile, else the one marked `default = true` |
| artifact | build and check: every artifact for the target, or those marked `default = true` when any is. test and run: the sole candidate or the marked one |

- Several candidates with none marked is `selection.ambiguous`. Table order never decides. Fix: mark one `default = true`, or pass the flag.
- A name the manifest does not declare is `selection.unknown`, listing the declared ones.
- No declared target matches the host: `selection.no_host_target`. Declare one or pass `-t`.
- A glob skips cells an artifact's `targets` does not list. Naming both halves exactly (`-a kernel -t linux-x86_64`) is refused. A selection with no cells is `target.no_artifacts`.
- Every cell is attempted, each closes with its own result, and the exit code is the worst. A failed cell's old artifact is removed, and its result names it under `removed`.

## Entry builds

One `.mach` file with no manifest:
```sh
mach build tool.mach --source std=dep/std          # project 'tool', from the file stem
mach build kern.mach -k static                       # bin static shared object module
mach build tool.mach --source std=dep/std -t linux-x86_64 --env gnu --linkage static
mach build kern.mach -t freestanding-riscv32 --isa rv32imac -k object   # -t is <sys>-<arch>
mach build kern.mach -k static -O --set simd=require # levers need no -o here
```
`--source <name>=<dir>` binds a module prefix to a directory. A bound directory with a `mach.toml` brings its exported link entries, so binding std links what std needs. The stem must be a project id: `my-tool.mach` is refused, bind it with `--source my_tool=.`. `-a`, `-p` and `--all` are refused. A bare `linux-<arch>` has no libc: add `--env gnu` to link the C library.

## mach.toml

Unknown tables and keys are refused (`manifest.unknown_key`), required keys have no default (`manifest.missing_required`), and a previous major's key is refused by name with its replacement (`manifest.removed_key`).

```toml
[project]                     # all five keys required, no others
id      = "app"               # letters, digits, _, the head of every module path
version = "0.1.0"             # semver major.minor.patch
mach    = "^8"                # compiler range this project builds with
src     = "src"
work    = "out/{target.name}/{profile.name}"

[target.linux-x86_64]         # the table name is what -t takes
arch = "x86_64"
sys  = "linux"
abi  = "sysv64"
# env = "gnu"                 # needed on linux to link a system library
# isa, ext                    # instruction set floor and extensions
# runner = ["qemu-aarch64", "{artifact.out}"]   # how run and test launch it

[profile.debug]               # at least one, optimize debug simd required
default  = true
optimize = false
debug    = true
simd     = "scalarize"        # or "require": refuse any vector op expanded to scalars
# checks = true               # run-time index/payload checks, absent: on when not optimizing
# allow  = ["import.unused"]  # warning keys or families this profile silences

[artifact.app]
kind    = "bin"               # bin static shared object module
entry   = "bin/main.mach"     # relative to src
out     = "{project.work}/bin/app{artifact.suffix}"   # every kind but object
targets = ["*"]
# default = true              # picked when no -a
# need    = ["step.gen", "artifact.helper"]
# link    = ["c"]             # [link.<name>] tables, see mach skill ffi
# linkage = "static"          # bin only: pie dynamic static
# export  = true              # static/shared: the library consumers link

[dep.std]
git     = "https://github.com/briar-systems/mach-std"
version = "^10.7.0"
```

| Table | Required keys | Optional keys an agent edits |
|---|---|---|
| `[project]` | `id version mach src work` | none |
| `[target.<n>]` | `arch sys abi` | `env isa ext runner` |
| `[profile.<n>]` | `optimize debug simd` | `default checks allow passes relax fold symbols sections unwind linker_relax` |
| `[artifact.<n>]` | `kind entry targets`, `out` unless `object` | `default need link linkage export subsystem icon manifest` |
| `[family.<n>]` | as artifact, `entry` a glob, `out` names `{member}` | as artifact, no `export` |
| `[step.<n>]` | `argv in out` | `need env env_in timeout` |
| `[link.<n>]` | `source sys arch abi`, plus `name` or `path` | `export` (see `mach skill ffi`) |
| `[dep.<id>]` | `git` with `version` or `ref`, or `path` | none |

Look up a key instead of guessing: `mach project info . target.linux-x86_64.env` prints what it means, whether it is required, what absence means and the values it admits there. `mach project keys . profile.debug` lists a table's keys with values and choices. `mach info targets` lists valid `arch`/`sys`/`env`/`abi` combinations.

### Path templates

| Variable | Where | Expands to |
|---|---|---|
| `{project.work}` | everywhere but `work` | the expanded work directory |
| `{target.name}`, `{target.arch}`, `{target.sys}`, `{target.abi}` | everywhere | the selected target |
| `{profile.name}` | everywhere | the selected profile |
| `{artifact.suffix}` | an artifact's or family's `out` | `.exe`, `.a`/`.lib`, `.so`/`.dylib`/`.dll`, `.spv`/`.wasm`, or nothing |
| `{member}` | a family's `out` | the member's path, as `clouds/compose` |
| `{artifact.<name>.out}` | any path but that artifact's own `out`, and `#[embed]` | output of an artifact listed in `need` |
| `{artifact.out}` | a `runner` | the program being launched |

Keep `{target.name}` and `{profile.name}` in `work`. Two artifacts resolving to one path are refused (`output.collision`).

### Steps and families

```toml
[step.gen]                    # runs only when demanded, again only when inputs change
argv = ["cp", "assets/greeting.txt", "{project.work}/gen/greeting.txt"]   # no shell: write ["sh", "-c", "..."]
in   = ["assets/*.txt"]       # globs allowed, must match
out  = ["{project.work}/gen/greeting.txt"]   # exact paths

[family.tool]                 # one artifact per source the glob matches
kind    = "bin"
entry   = "tools/*.mach"      # src/tools/alpha.mach is member tool.alpha
out     = "{project.work}/tools/{member}{artifact.suffix}"
targets = ["*"]
```

A step runs when an artifact or step lists it in `need`, or when a `local` link's `path` matches its `out`. It sees `MACH_TARGET_ARCH`, `MACH_TARGET_SYS`, `MACH_TARGET_ABI`. Select members by name or glob: `mach build . -a 'tool.*'`, `mach run . -a tool.beta`.

### Editing with mach project

Edits go through the same checks a build applies, so a change that would leave an unloadable manifest is refused before writing.
```sh
mach project get    . profile.release.optimize
mach project set    . profile.release.debug=true artifact.app.linkage=static
mach project set    . 'profile.debug.allow+=import.unused'     # += and -= on lists
mach project unset  . profile.debug.allow                       # only a key it writes, never a required one
mach project add    . profile bench --from release optimize=true
mach project remove . target windows-x86_64
mach project rename . artifact app server                      # rewrites every reference
mach project set    . profile.release.debug=true --dry-run     # print the diff, write nothing
# wrong: mach project set . profile.release.simd=fast -> manifest.invalid_value
```
`remove` of an entry something still names is `manifest.referenced`. `add . dep <id>` writes the table but fetches nothing: use `mach dep add`. `mach project edit .` is an interactive editor, not for agents.

## Dependencies

| Key | Meaning |
|---|---|
| `git` | URL, or a local path relative to the declaring manifest. Needs exactly one of `version`, `ref` |
| `version` | a range over the repository's `vX.Y.Z` tags |
| `ref` | `tag/<name>`, `branch/<name>` or `commit/<full id>` |
| `path` | a local project, copied into `dep/<id>`, no pin |

The table key is the dependency's own `[project].id`: the same name is `dep/<id>/` and the head of `use <id>.<path>`. `use helper.lib.helper` is `src/lib/helper.mach` of project `helper`.
```toml
# wrong: [dep.std] with version = "10.7" -> version.invalid_range
# wrong: [dep.std] with both version and ref -> manifest.key_conflict
```
```sh
# wrong: mach dep add . my-lib --path ../helper -> manifest.invalid_name
```

Ranges (also `[project].mach`): `^1.2.3` is `>=1.2.3, <2.0.0`, `^0.4.2` is `>=0.4.2, <0.5.0`, `~1.2.3` is `>=1.2.3, <1.3.0`, `=1.2.3` exact, `>=1.2, <1.5` intersects. Every clause needs an operator. No `*`, no `||`. Pre-releases match only a range naming one.

| Command | Effect |
|---|---|
| `mach dep add . <id> --git <url>` | declare `version = "^<newest compatible>"`, pin and realize it. `--range <r>` or `--ref <sel>` instead |
| `mach dep add . <id> --path <dir>` | declare a path dependency and copy it |
| `mach dep pull .` | bring every `dep/<id>` to its pin, re-copy path deps. Needed on a fresh clone |
| `mach dep update . <id>` / `--all` | move pins to the newest the declarations select and write them into `mach.toml`, pinning any that has none. `--lowest` picks the lowest every range accepts |
| `mach dep outdated .` | pinned, newest compatible and latest release of each |
| `mach dep list .` | each declaration, its pin (12 characters), state (`realized`, `missing`, `stale`, `out of range`) and source |
| `mach dep info <url>` / `mach dep info . <id>` | one dependency: its manifest at a release, its requirers, and each release judged by the compiler, the root's range and the closure (`--targets`, `--deps`, `--requirers`, `--releases`, `--version <v>`, `--all`) |
| `mach dep verify .` | check `dep/` against manifests and pins, offline, change nothing. `--release` also refuses non-release selectors |
| `mach dep remove . <id>` | drop the declaration, `--purge` also deletes the `dep/` directories the removal orphans |

`add`, `update` and `outdated` take `--offline` to read nothing from a source, which serves only what `dep/` already holds.

- Pins live in the root `mach.toml` whatever repository the project sits in. `dep/<id>` holds plain files at its pin, no `.git`, so `dep/` may be left out of the repository and rebuilt by `pull`. A path dependency has no pin, and `pull` overwrites local edits in its copy.
- `dep/` is flat: the root's `dep/` holds every project in the transitive closure, one directory each, one pin per id. A dependency's own `dep/` is never used (`dep.nested`).
- A root `version` narrows every requirer's range. A root `ref` or `path` overrides them, noted each time (`note dependency 'b' is declared by the root as ...`). Declaring an id at the root is the fix for `dep.conflict` and `dep.unsatisfiable`: since a root `version` only narrows, disjoint ranges take a root `ref`, and a `version` excluding the pinned release is what drops a pin floor.
- A release (reached by `version` or `tag/`) may select its own dependencies only by `version` or `tag/` (`dep.release_selector`).
- Build-time refusals: `dep.unrealized` (run `mach dep pull .`), `dep.id_mismatch` (key is not the dep's id), `mach.version_unaccepted` (a manifest's `mach` range excludes this compiler), `dep.version_unmet` (a realized release outside a range the closure states: `update`). `pull`, `update` and `add` refuse an unmet range too, once they have realized the closure.
- Resolution picks a requirer before what it requires, each identity at the newest release every range in the chosen closure admits. `update <path> <id>` takes `<id>`'s newest release and moves only what it requires. A pin is a floor: no update moves an identity below its pin unless a root range excludes the pin or `--lowest` asks.
- Verify refusals name their remedy: `dep.ref_mismatch` (`dep/<id>` holds another identity than its pin: `pull`, or a pin outside a `commit/`: `update`), `dep.unpinned` (no pin: `update`), `dep.version_unmet` (pin outside a range: `update`).

## Reports

`--report json` writes one JSON object per stderr line (NDJSON). `--report lines` writes the same records as tab-separated fields. The flag changes no exit code. The human text may change between releases. Records change only with `schema`.

- Every stderr line is a record and the last is `summary`. Output from a step or a test program is not a record.
- Human results (`built`, `realized`, `unchanged`, `formatted`) are not written. The summary's `built` array carries what was built.
- Pages and listings are records in place of their text, stdout left empty: a page's own record, then one record per table row (`project`, then `project_target`, `profile`, `artifact`, `dependency`; `dep_info`, then `requirer`, `release`). `test --list` writes `case`, `dep list` `dependency`, `dep outdated` `outdated`, `check --declassified` `declassified`, `mach info` `host` and `target`.
- Skip a record type or member you do not know: new ones are compatible additions.

### diagnostic

```json
{"schema":4,"record":"diagnostic","severity":"error","code":"name.unresolved","message":"unresolved identifier `helpr`","origin":"resolve","primary":{"file":"src/calc.mach","line":8,"column":9,"end_line":8,"end_column":14,"byte_start":109,"byte_end":114},"related":[],"notes":[],"help":["did you mean `helper`?"],"fixes":[{"label":"replace with `helper`","edits":[{"file":"src/calc.mach","line":8,"column":9,"end_line":8,"end_column":14,"byte_start":109,"byte_end":114,"replacement":"helper"}]}]}
```

| Member | Meaning |
|---|---|
| `severity` | `error`, `warning`, `note` |
| `code` | the key. Match on this, never on `message` |
| `origin` | `build load resolve sema lower codegen link test`. Absent for command-line refusals and notes |
| `primary` | a span, or `null` (command-line, dependency and target-skip refusals, every note) |
| `related` | spans each with a `label` (string or `null`): a previous definition, the other candidates, a `$if` that left a name out |
| `notes`, `help` | strings, in order |
| `fixes` | `{label, edits:[span + replacement]}`. Apply a fix by replacing each edit's bytes. Edits of one fix never overlap. Often empty. Human text never shows fixes |

A span: `file` (relative to the project root, absolute outside it), `line`, `column` (1-based, UTF-8 bytes), `end_line`, `end_column` (exclusive), `byte_start`, `byte_end` (0-based, exclusive). A manifest refusal points into the `mach.toml` that made the claim, a dependency's at `dep/<id>/mach.toml`. A `--set` refusal points at `--set:1:<col>`.

Notes are diagnostic records with `severity: "note"`: `dep.note`, `dep.effect`, `dep.realized`, `project.created`, `manifest.edited` (holds the diff under `--dry-run`), `manifest.note`, `migrate.note`.

### test run

```json
{"schema":4,"record":"run_start","tests":3}
{"schema":4,"record":"test","name":"app.calc#is_even__three","module":"app.calc","file":"src/calc.mach","line":19,"index":1,"target":"linux-x86_64","profile":"debug","outcome":"exit","cause":null,"code":3,"timeout_ns":0,"duration_ns":441595,"exe":"./out/linux-x86_64/debug/test/app/app","output":"./out/linux-x86_64/debug/test/app/log/1.log","origin":"test"}
{"schema":4,"record":"run_end","passed":1,"failed":1,"skipped":1,"total":3,"duration_ns":1063992,"mismatch":1,"infrastructure_failure":0,"resource_exhaustion":0,"timed_out":0,"origin":"test"}
{"schema":4,"record":"skip","target":"linux-aarch64","profile":"debug","reason":"not native to this host"}
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"failure","exit_code":1,"time_us":135757,"built":[{"artifact":"app","kind":"bin","out":"./out/linux-x86_64/debug/test/app/app","modules":56,"rebuilt":0,"bytes":54488,"time_us":135757}]}
```

- `outcome`: `pass`, `skip` (status 77), `exit` (non-zero status in `code`), `signal`, `timeout`, `spawn` (launch refused, reason in `cause`), `other`.
- Rerun one test with `<exe> <index>`. `output` is the captured log of a failed test, else `null`.
- Test records carry no severity, so a failing run has `errors: 0`. Read `outcome`/`exit_code` of the summary and the `run_end` counts.
- Under `--list`, each test is a `case` record with `object`.

### summary and the rest

| Member | Meaning |
|---|---|
| `errors`, `warnings`, `notes` | counts of diagnostic records before it |
| `outcome` | `success` (exit 0), `failure`, `interrupted` (with `event`, as `SIGINT`) |
| `exit_code` | the command's exit code |
| `time_us`, `built` | when units built: each `{artifact, kind, out, modules, rebuilt, bytes, time_us}`, `kind` the artifact's (`bin`, `static`, `shared`, `object`, `module`), `out` and `bytes` absent where there is no single output |

Other records: `removed` (`path`, plus `artifact`, `target`, `profile` for a build) from a failed cell or `mach clean`. `host` and `target` from `mach info`. `project` and `key` from `mach project info`, `keys`, `get`. Under `-v` `unit`, `phase`, `counter`, `growth`, and under `-vv` also `phase_item`, `fact`.

### lines encoding

The record type bare, then `key=value` fields, tab-separated. Nested members join with `.` (`primary.line=8`, `fixes.edits.replacement=helper`). Each array element repeats the key. Empty arrays and `null` members are left out. Tab, newline and backslash in a value are `\t`, `\n`, `\\`.
```text
diagnostic	schema=4	severity=error	code=name.unresolved	message=unresolved identifier `helpr`	origin=resolve	primary.file=src/calc.mach	primary.line=8	primary.column=9	...	help=did you mean `helper`?	fixes.label=replace with `helper`	...	fixes.edits.replacement=helper
summary	schema=4	errors=1	warnings=0	notes=0	outcome=failure	exit_code=1
```
`awk -F'\t' '$1=="diagnostic"'` selects every diagnostic.

### Exit codes

| Code | Meaning |
|---|---|
| `0` | success. Warnings alone do not fail. For test, everything that ran passed or skipped |
| `1` | a refusal: usage, manifest, compile error, failed test, `fmt --check` or `migrate --check` difference, nothing runnable in a test run |
| `2` | internal compiler failure (`compiler.internal`) |
| `3` | environment failure, as an unwritable directory |
| `128+n` | stopped by signal n, 130 for SIGINT |

Several cells exit with the worst code (2, then 3, then 1). `mach run` exits with the program's status.

## Reading diagnostics

```text
error[name.unresolved] unresolved identifier `helpr`
  @ src/calc.mach:8:9
8 |     ret helpr(x);
  |         ^^^^^
  help did you mean `helper`?
```

- `error[<key>]` or `warning[<key>]`, then the message. The key is stable forever. The wording is not.
- `@ file:line:col` is the primary place, underlined `^`. Further `@` places underlined `-` are related sites.
- `note ...` and `help ...` lines follow. A note on its own line, without a key, reports something a command did and never fails it.
- The leading component is the family: `syntax`, `name`/`use`/`module`/`visibility`, `type`/`cast`/`operator`/`condition`, `call`, `field`/`index`/`tag`/`sel`, `comptime`/`gate`, `secret`, `vector`, `asm`, `target`, `manifest`/`toml`/`selection`/`version`, `project`/`artifact`/`output`/`step`, `dep`/`mach`/`git`, `test`, `cli`, `link`, `fs`/`process`/`env`, `compiler`.
- In a type mismatch the found type is spelled by its parts with aliases expanded. The expected type is spelled as an annotation wrote it, the expansion in parentheses.
- A build shows only the root project's warnings. `--dep-warnings` adds each dependency's, governed by that dependency's own `allow` and `#[expect]`. A dependency's errors always fail the build.
- Silence a warning for a profile with `allow = ["<key or family>"]`, or at one declaration with `#[expect("<key>")]`. Only warnings can be silenced (`allow.error_key`). Warning keys: `import.unused`, `decl.deprecated`, `doc.lint`, `float.inexact`, `target.skipped`, `vector.scalarize`, `expect.unfulfilled`, `secret.target_unenforceable`, `readout.clock_refused`, `link.report`, `artifact.entryless_bin`.

## mach migrate

`mach migrate .` rewrites the root project's `mach.toml` and every source under `src` from the previous major (7) to this one (8). `--check` writes nothing and prints each change as a zero-context unified diff that `patch -p0` applies. It is idempotent. A mach 6 project migrates with mach 7 first.

- Never edits `dep/`. A dependency still on 7 is reported, migrate it in its own project.
- Refused with nothing written: a `[project] mach` neither accepted nor on the previous major (migrate with the previous mach first), an id or `[dep]` key this mach refuses.
- Rewritten: `[project] mach` that only 7 admits to `^8` (a range 8 admits, as `>=7.17.0, <9`, is left), and in x86 `asm` bodies `lgdtw`/`lgdtd` and the rest of that family to `lgdt`, `lidt`, `sgdt`, `sidt`, `ljmp sel, off` and `lcall sel, off` to `jmp sel:off` and `call sel:off`, and `jmp fword [m]` to `jmp far dword [m]`, each encoding the same bytes.
- Reported, not rewritten: a git dependency with no `pin` (`dep.unpinned`: run `mach dep update . --all`, then remove the gitlinks and `.gitmodules`), a `git` source that is no `https://` or `file://` URL (`manifest.invalid_value`: a `path` dependency or a `file://` URL), an `atomic.sub` intrinsic (`op.unknown`: `atomic.add` of the negated value at each call), and a count of the `ext fun` declarations, whose types `mach check` holds to the C convention (`ext.type`).
- Left to you, with no report: function types C, the OS or firmware calls through need `#[convention("platform")]` (`convention.boundary`, `convention.weak`).
- Exit 0 when migrated, 1 under `--check` with changes or when a reported form remains.
- Names a dependency renamed are its own: read its `MIGRATION.md`.
