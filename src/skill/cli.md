# Mach compiler commands

`mach help` lists the commands and `mach help <command>` every flag. This page is what they do not say.

## Where cargo, go, zig, make and cc habits fail

- Every command but `info`, `lsp`, `skill` and `help` names what it works on. `<path>` is a project directory or its `mach.toml`. The working directory decides nothing.
- A build never fetches. Only `mach dep add` and `update` move a pin.
- `mach run` never builds. After an edit it runs the old program until the next `mach build`.
- A flag mach does not take, as most of cc's, is refused.
- `-t` and `-p` name tables the manifest declares, not triples. `-t native` is the declared target matching the host. Quote a glob.
- A project build that changes the profile (`-O`, `--debug`, `--checks`, their `--no-` forms, a profile key in `--set`) would overwrite the profile's artifacts, so it must say where output goes: `-o` (one cell) or `-w` (a work directory). An entry build and `mach test` need neither.
- A clean `mach check` is not a clean build.

```sh
mach dep pull .                       # fresh clone
mach build . && mach run . -- one two
mach build . -O -o out/fast
mach build . -t 'linux-*' -p release --emit ir --emit exe
# wrong: mach build -> cli.operand
# wrong: mach check . (with dep/helper absent) -> dep.unrealized
# wrong: mach run . (nothing built yet) -> artifact.not_built
# wrong: mach build . -g -> cli.flag_unknown
# wrong: mach build . -O2 -> cli.flag_unknown
# wrong: mach build . -O0 -> cli.flag_unknown
# wrong: mach build . --jobs 4 -> cli.flag_unknown
# wrong: mach build . --emit-ir -> cli.flag_unknown
# wrong: mach build . --pie -> cli.flag_unknown
# wrong: mach build . -O -> cli.flag_conflict
# wrong: mach build . -O -o ../fast -> output.path_invalid
# wrong: mach build . -t aarch64-linux-gnu -> selection.unknown
# wrong: mach build . --debug --no-debug -> cli.flag_repeated
# wrong: mach test . -v -q -> cli.flag_conflict
```

A value is the next word or follows `=` (`--report=json`). `--report` may also come before the command word.

## Selection

A cell is one artifact on one target in one profile. `-a`, `-t`, `-p` each take names or globs and repeat. `--all` is `*` on every axis no flag names. An axis left unnamed takes the default:

| Axis | Default |
|---|---|
| target | the declared one matching the host (`native`). A named artifact with one declared target settles it |
| profile | the only one, else the one marked `default = true` |
| artifact | build and check: those building for the target that are marked `default = true`, all of them if none is. test and run: the sole candidate (run: the sole `bin`) or the marked one |

- Several candidates with none marked is `selection.ambiguous`. Table order never decides. Mark one or pass the flag.
- A name the manifest does not declare is `selection.unknown`. No declared target for the host is `selection.no_host_target`.
- A glob skips cells an artifact's `targets` does not list. Naming both exactly (`-a kernel -t linux-x86_64`) is refused. A selection with no cells is `target.no_artifacts`.
- Every cell is attempted and the exit code is the worst. A failed cell's old artifact is removed (its result says `removed`).
- `mach run` takes exactly one cell and no `--all`.

```sh
mach run . -t linux-aarch64 -p release --runner qemu-aarch64 -- --verbose
# wrong: mach run . -t 'linux-*' -> selection.ambiguous
# wrong: mach run . --all -> cli.flag_inapplicable
```

`mach project info . [-t <t>] [-p <p>]` shows where a build writes without building: `work` and each artifact's `out` for one (target, profile). It lists every artifact, and with `-p` alone each keeps its own default target.

```sh
# wrong: mach project info . -t 'linux-*' -> selection.ambiguous
# wrong: mach project info . --all -> cli.flag_unknown
```

## Commands

### build

- An operand after the project is a link input named by path (`x/libfoo.a`, `./foo.o`), read against the working directory. A library by name is `-l <name>`.
- `-o` is a canonical relative path inside the project.
- `--emit <asm|ir|ir-opt|obj|exe>`, once each, default `exe`. Views land in `{work}/asm/<artifact>/` (`.masc`), `ir/<artifact>/` and `ir-opt/<artifact>/` (`.mirl`). Without `exe` nothing links and `-o` is refused.
- `-k`, `--linkage`, `--env`, `--abi`, `--isa`, `--ext`, `--code-model` and `--source` are for entry builds, refused on a project (`cli.flag_inapplicable`). Without `--isa` an entry build for `linux-x86_64` or `windows-x86_64` takes `x86-64-v3`, as `mach init` writes, and `--isa x86-64` lowers it.
- `--native` adds every extension this machine's processor has, which `mach info` shows, on `build`, `check` and `test`. A project build with it needs `-w` or `-o`. It is refused for another machine's target and with `--isa` or `--ext`.
- `--set <key>=<value>` overrides `optimize debug simd checks allow passes passes.<name> relax fold symbols sections unwind linker_relax` on every profile, `platform base stack_reserve stack_commit` on every target, `subsystem` on every artifact. The value is TOML unless the key is string-shaped. `-O`, `--debug` and `--checks` apply after it, so `--set optimize=false -O` optimizes.

```sh
mach build . vendor/libz.a -l m
mach build . --set simd=require --set passes.licm=false -o out/strict
# wrong: mach build . libfoo -> cli.operand
# wrong: mach build . --set default=true -o x -> cli.flag_value
```

### check

It writes nothing and takes no `-o` or `--set`. It stops before code generation, so only `mach build` reports an `asm` block's instructions (`asm.syntax` on an instruction, `asm.extension`, `asm.unsupported`), `spirv.*`, `op.*`, `secret.unverifiable`, `secret.target_*` and `link.*`. `--declassified` lists every declassification (the `secrecy` topic).

`--syntax <file|->` lexes and parses one file or stdin with no project or target. Type and name errors pass it. Only `--report`, `-v` and `-q` go with it.

```sh
printf 'fun f() {}\n' | mach check --syntax - --report json
# wrong: mach check . -o x -> cli.flag_unknown
# wrong: mach check - -> cli.operand
# wrong: mach check --syntax main.mach -t linux-x86_64 -> cli.flag_inapplicable
```

### run

`-o <path>` runs what a build wrote with that `-o`. `--runner <cmd>` launches `<cmd> <program> <args>` in place of the target's `runner`. A target that is not the host's and has no runner is refused (`target.not_runnable`). The exit status is the program's, or 124 after `--timeout` (`process.timeout`).

### test

- It needs one artifact, and builds the tests in the modules that artifact reaches, each run in its own process. `--filter <substr>` matches the qualified name `module#test`.
- A (target, profile) that is not the host's and has no runner is built and reported skipped. A run where nothing could run exits 1 without `--allow-unrunnable`.
- A failure is `error[test.failed]` with `note rerun it alone with <dispatcher> <index>`: run that to reproduce one test. Its output is kept at `{work}/test/<artifact>/log/<index>.log`.
- Test status: 0 passes, 77 skips, anything else fails.

### fmt, clean, doc, init, info, skill

- `mach fmt` takes a project (its own source), a file, or `-` (stdin to stdout). No configuration. `--check` writes nothing, prints `differs <file>` and exits 1.
- `mach clean` removes every build cell's intermediates, test output and artifacts, not what a build wrote with `-o` or `-w`.
- `mach doc` writes `<dir>/<id>` (`-o <dir>`, default `doc`) from all source, so it refuses `-a` and `-t`.
- `mach init <dir>` writes a buildable project: six targets (`linux-x86_64` and `windows-x86_64` with `isa = "x86-64-v3"`, which a program checks as it starts: delete the line for every x86-64), `debug` and `release`, std fetched into `dep/std`, no repository unless `--git`. `--kind lib` makes a `static` artifact with `export = true` and entry `src/lib/<id>.mach`. The id is the directory name with `-` as `_` (`--name` sets it). `--no-std` reads no network and works only with `--kind lib` (`cli.flag_conflict`).
- `mach info targets` lists every `<sys>-<arch>` with its envs, abis, code models, linkages, isas and extensions, defaults marked `*`, and `needs --isa` where a target must name one. Use it to fill a `[target]` table.
- `mach skill` prints the core skill, `mach skill <topic>` one topic, `mach skill <topic>/<reference>` one reference. `--export <dir>` writes all as `SKILL.md` directories. They describe the compiler that prints them.
- `mach migrate . [--check]` moves a mach 7 project to mach 8: see the `migrate` reference.

## Entry builds

One `.mach` file with no manifest, for `build` and `check`:

```sh
mach build tool.mach --source std=dep/std     # project id 'tool', from the file stem
mach build kern.mach -k static -O             # -k bin static shared object module, no -o needed
mach build tool.mach --source std=dep/std -t linux-x86_64 --env gnu --linkage static
mach build kern.mach -t freestanding-riscv32 --isa rv32imac -k object   # -t is <sys>-<arch>
```

- `--source <name>=<dir>` binds a module prefix to a directory. A bound directory with a `mach.toml` brings its exported link entries, so binding std links what std needs.
- The stem must be a project id: rename `my-tool.mach`, or bind it with `--source my_tool=.`.
- `-a`, `-p` and `--all` are refused.
- A bare `linux-<arch>` has no libc: add `--env gnu` to link it.

## mach.toml

`[project]` plus `[target.*]`, `[profile.*]`, `[artifact.*]`, `[dep.*]` and more. Unknown keys are refused. Do not guess a key: `mach project info . <key>` says what it means and admits, `mach project keys . <table>` lists a table's keys. `mach project set . <key>=<value>` edits and refuses a change that would not load. Tables, keys, path variables, build steps and editing are in the `manifest` reference.

## Dependencies

```toml
[dep.helper]                  # the dependency's own [project].id: dep/helper/ and `use helper.<path>`
git     = "https://github.com/acme/helper"   # https:// or file:// only
version = "^1.2.0"            # over its vX.Y.Z tags. or ref = "tag/<n>", "branch/<n>", "commit/<full id>"
# pin                         # full commit id, written by dep add and update. never by hand
# path  = "../helper"         # instead of git: a local project copied into dep/, no version, ref or pin
```

`use helper.lib.helper` is `src/lib/helper.mach` of project `helper`.

```sh
# wrong: [dep.std] with version = "10.7" -> version.invalid_range
# wrong: [dep.std] with both version and ref -> manifest.key_conflict
# wrong: mach dep add . helper --git ../helper -> cli.flag_value
# wrong: mach dep add . my-lib --path ../helper -> manifest.invalid_name
```

Ranges (also `[project].mach`): `^1.2.3` is `>=1.2.3, <2.0.0`, `^0.4.2` is `>=0.4.2, <0.5.0`, `~1.2.3` is `>=1.2.3, <1.3.0`, `=1.2.3` exact, `>=1.2, <1.5` intersects. Every clause needs an operator. No `*` or `||`. A pre-release matches only a range naming one.

| Command | Effect |
|---|---|
| `mach dep add . <id> --git <url>` | declare `^<newest compatible>` (or `--range`, `--ref`), pin, realize |
| `mach dep add . <id> --path <dir>` | declare and copy a path dependency |
| `mach dep pull .` | bring `dep/` to the pins and re-copy path dependencies, discarding local edits to the copies |
| `mach dep update . <id>` or `--all` | move pins to the newest the declarations select. `--lowest` takes the lowest |
| `mach dep outdated .` | pinned, newest compatible and latest release of each |
| `mach dep list .` | declaration, pin, state (`realized`, `missing`, `stale`, `out of range`), source |
| `mach dep info <url>`, `mach dep info . <id>` | one dependency and why each release can or cannot be taken |
| `mach dep verify .` | check `dep/` against manifests and pins, offline. `--release` also refuses non-release selectors |
| `mach dep remove . <id>` | drop the declaration. `--purge` deletes orphaned `dep/` directories |

- There is no lock file. Pins are the `pin` keys of the root `mach.toml`, including a `[dep.<id>]` table holding `pin` alone for an identity reached only through another dependency. `mach.lock` is read by nothing.
- `dep/<id>` holds plain files, no `.git`, so `dep/` may stay out of the repository.
- `dep/` is flat: the root's holds the whole transitive closure, one pin per id. A dependency's own `dep/` is never used (`dep.nested`).
- A root `version` only narrows every requirer's range. A root `ref` or `path` overrides them, noted each time. Declaring the id at the root fixes `dep.conflict` and `dep.unsatisfiable` (disjoint ranges need a root `ref`).
- A release (reached by `version` or `tag/`) may select its own dependencies only by `version` or `tag/` (`dep.unreproducible`, `dep.release_selector`).
- A pin is a floor: no update moves below it unless a root range excludes it or `--lowest` asks. `update . <id>` takes `<id>`'s newest release and moves only what that requires.
- Build refusals: `dep.unrealized` (`mach dep pull .`), `dep.id_mismatch` (table key is not the dependency's id), `mach.version_unaccepted` (a manifest's `mach` range excludes this compiler), `dep.version_unmet` (realized release outside a stated range: `update`).
- `verify` refusals: `dep.ref_mismatch` (`dep/<id>` is not at its pin: `pull`. A `commit/` ref that is not the pin: `update`), `dep.unpinned` (`update`).

## Diagnostics

```text
error[name.unresolved] unresolved identifier `helpr`
  @ src/calc.mach:8:9
8 |     ret helpr(x);
  |         ^^^^^
  help did you mean `helper`?
```

- The key in brackets is stable forever, the wording is not. `@` with `^` is the primary place, `-` a related one. A `note` line with no key reports what a command did and never fails it.
- The key's first component is its family: `syntax`, `name`/`use`/`module`/`visibility`, `type`/`cast`/`operator`/`condition`, `call`, `field`/`index`/`tag`/`sel`, `comptime`/`gate`, `secret`, `vector`, `asm`, `target`, `manifest`/`toml`/`selection`/`version`, `project`/`artifact`/`output`/`step`, `dep`/`mach`/`git`, `test`, `cli`, `link`, `fs`/`process`/`env`, `compiler`.
- In a type mismatch the found type is spelled by its parts with aliases expanded, the expected type as its annotation wrote it with the expansion in parentheses.
- Only the root project's warnings show. `--dep-warnings` adds each dependency's, under its own `allow` and `#[expect]`. A dependency's errors always fail the build.
- Only warnings can be silenced (`allow.error_key`): `allow = ["<key or family>"]` in a profile, or `#[expect("<key>")]` on a declaration. They are `import.unused`, `decl.deprecated`, `doc.lint`, `float.inexact`, `target.skipped`, `vector.scalarize`, `expect.unfulfilled`, `secret.target_unenforceable`, `readout.clock_refused`, `link.report`, `artifact.entryless_bin`.
- For tools use `--report json` or `lines`: records on stderr, with suggested fixes the human text never shows. See the `reports` reference.

Exit codes: 0 success (warnings allowed), 1 refusal (usage, manifest, compile error, failed test, a `--check` difference), 2 compiler bug, 3 environment failure, 124 `mach run` timeout, 128+n signal n. `mach run` otherwise exits with the program's status.
