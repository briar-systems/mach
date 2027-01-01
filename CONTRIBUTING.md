# Contributing to Mach

Thank you for your interest in contributing to Mach. Be respectful,
constructive, and professional: treat Mach like a passion project and its
community like family.

[`doc/project.md`](doc/project.md) describes how the source is laid out and
where a new module goes.


## Building

Mach is self-hosting, so building it needs an existing Mach compiler. Install
the latest [release](https://github.com/briar-systems/mach/releases) for your
host and put `mach` on `PATH`. It has to be 8.19.1 or later, the oldest release
the pinned std accepts. CI seeds from the latest release (see [Fixpoint](#fixpoint)).

```bash
git clone https://github.com/briar-systems/mach.git
cd mach
mach dep pull .
mach build . -o a
./a build .
```

The release builds `a`, and `a` builds the compiler, so the compiler you run
comes from this tree's own code generator. It is written to
`out/<target>/<profile>/bin/mach`, or `bin/mach.exe` on Windows. A default
Linux x86_64 build writes `out/linux-x86_64/debug/bin/mach`.


## Fixpoint

A change to the compiler has to reach the self-host fixpoint: the compiler it
builds must build itself byte for byte. CI checks it on every host, and this
checks it locally, from the repository root:

```bash
MACH_INSTALL_DIR=$PWD/out/seed sh dist/install.sh
out/seed/mach dep pull .
out/seed/mach build . --profile debug -o a
./a dep pull .
./a build . --profile release --threads 2 -o b
./b build . --profile release --threads 3 -o c
cmp b c
```

The seed is the latest release, never whichever `mach` is on `PATH`, and the
install script checks its archive against the release's `SHA256SUMS`. While the
latest release cannot build the tree, `SEED` at the top of
`.github/workflows/ci.yml` names the version CI seeds from, and `MACH_VERSION`
names it to the script. The seed builds `a` at the debug profile,
so no older compiler's optimiser compiles your tree. `a` builds `b` on two
threads and `b` builds `c` on three, so the fixpoint also holds the output to
being the same at every thread count. When `cmp` finds no difference, `c` is
the compiler. Use `--profile debug` for `b` and `c` to check the debug
fixpoint.

On Windows, install the seed with `pwsh -NoProfile -File dist/install.ps1` and
the same variable, and name the outputs `a.exe`, `b.exe` and `c.exe`. On
a Mac, run in a native shell: Rosetta 2 cannot host the compiler's worker
threads.

The compiler's own source uses only what the seed reads. A language feature
reaches it once a release ships the feature.

`-o` names a canonical path inside the project root: relative, `/`-separated,
with no `.` or `..` component. `-o ../a`, `-o ./a` and an absolute path are
refused with `-o must name a canonical path inside the project root`, so keep
the stage outputs in the checkout. `.gitignore` covers `a`, `b` and `c`.


## Formatting and checks

Run the formatter and the checks through the compiler you just built, never
the seed on `PATH`:

```bash
out/linux-x86_64/debug/bin/mach fmt .
out/linux-x86_64/debug/bin/mach check .
```

The compiler's tests are a corpus under `test/`, one program a file, with no
project around any of them but those under `project/`. A file under `run/` builds for every target and
exits 0 where the host can run it. A file under `refuse/` is refused with the
diagnostic kind its first line names. A refusal the front end makes of one file is a
case in `src/editor/refusals.mach` instead, which the unit tests analyze in memory. Every
error kind is named by a refused file, a unit test or a project step, or listed in
`test/uncovered_kinds`, which only shrinks. A file under `gpu/` builds for the shader
targets. A file under `reactor/` builds as a WebAssembly module its host calls only
through its exports. A directory under `project/` is a small project and its `steps` file,
the commands run in order in one fresh work directory, each with the exit code it
expects and, after `|`, text a line of its output must hold, for what only a
sequence of commands shows. Each file under `target/` names a target's flags and states what
`mink dump` must show of every artifact built for it. Each has an `-optimized` file beside it,
or a line in `test/target/unoptimized` saying why not. One driver runs it all
through the compiler you just built, with the `mink` on `PATH` unless `--mink`
names another:

```bash
python3 test/run.py --mach out/linux-x86_64/debug/bin/mach
```

A target the host cannot run natively runs under the emulator or validator its
target file names on a `local` line, such as `qemu-riscv64`, wherever that tool
is installed. A run whose tool is missing is skipped, never passed: its
target's line counts it, the summary gives `N runs skipped`, and the driver
exits 77 when nothing failed but something was skipped. Exit 0 means every run
happened and passed.

`--native` takes only the targets the host runs itself, with the projects and
the manifests, and `--foreign` takes every other target. Words after the options narrow a run to
the files and targets whose names hold one.

Each worker keeps one work directory for a target, so the compiler's object cache
serves `std` to every file after the first. `--clean` gives every file an empty one,
which takes several times as long and is how a release runs. Use it where a failure
may come from the cache.

A compiler builds the same object on every host. `--write-digests` writes the
digests of what it builds of `test/wasi/entry.mach` with each target file's
flags, and `--digests` holds a compiler to them. `--wasi-mach` holds a second
one, built for `wasi-wasm32` as the `mach.wasm` the release ships, which runs
under `wasmtime`. A fault can show only in a compiler run on the host it was
built for, such as one that reads static tables laid out for that host, and this
finds it before a release does. With the filter `wasi/entry`, only this check
runs:

```bash
mach build . -p release -t wasi-wasm32 -o mach.wasm
python3 test/run.py --mach out/linux-x86_64/debug/bin/mach --write-digests out/digests.json wasi/entry
python3 test/run.py --mach out/linux-x86_64/debug/bin/mach --wasi-mach mach.wasm --digests out/digests.json wasi/entry
```

Debug information describes the code and never changes it. `--debug-parity`
builds each file of the optimized targets with and without `--debug` and names
every function whose code differs. It runs nothing else, and neither CI nor a
release runs it, since every file compiles its part of `std` twice. Run it by
hand after a change to the optimizer, the backend or debug information. A few
files cover most of `std`, so a filter gives a quick answer:

```bash
python3 test/run.py --mach out/linux-x86_64/debug/bin/mach --debug-parity --native run/flow/b
python3 test/run.py --mach out/linux-x86_64/debug/bin/mach --debug-parity --native
```

Unit tests are `test` blocks beside the code they cover, and `mach test` runs
them. The language server under `src/lsp/` also has a suite that drives
`mach lsp` over stdio as an editor does. Run both after a change to `src/lsp/`
or to `src/editor.mach`:

```bash
./a test . --timeout 20m
python3 test/lsp/protocol.py a
```

CI builds the compiler from the seed release on one linux runner. A pull request
tests that compiler on `linux-x86_64`, built at the release profile with its run-time
checks on. A release, which is a commit in the merge queue whose version no tag names
yet, cross-compiles a compiler for each of the six hosts and tests it there. Each host
rebuilds its compiler, which must come out the same byte for byte, then runs the unit
tests and the corpus with `--native`. For a release, a linux runner also takes the
corpus's `--foreign` side, with qemu and wasmtime, and the `wasi-wasm32` compiler builds
for every target. Publishing takes the compilers the queue tested on that commit, and
tests them itself only when the queue has not. CI does not run the language server's
suite.

The tree is canonical: `mach fmt .` must leave it unchanged before a pull
request is opened (`mach fmt --check .` reports what differs).

The API reference is held the same way: `doc/mach` is what `mach doc .` writes, in one run
over every module the `mach` artifact reaches. A change to a doc-comment or to the module
tree regenerates it in the same pull request.

### Local checks

Run from the repository root with the compiler you built (`$MACH`, the path in
`out/boot/env`, or `out/<host>/debug/bin/mach`). Each command exits non-zero on
failure.

| check | command |
|---|---|
| formatter | `"$MACH" fmt --check .` |
| committed reference | `"$MACH" doc . -o doc -q`, then `git status --short doc/mach` prints nothing: the run rewrites every page and removes any other |
| documented examples compile as marked | `python3 .github/scripts/doc-examples.py "$MACH"` |
| documented flags are accepted | `python3 .github/scripts/doc-flags.py "$MACH" doc` |
| doc and source markers cite open issues | `GH_TOKEN=$(gh auth token) GH_REPO=briar-systems/mach python3 .github/scripts/doc-markers.py` |
| cross-build the compiler | `"$MACH" build . --target darwin-x86_64 --profile release -o out/cross-darwin-x86_64` (also `darwin-aarch64`, `linux-riscv64`) |
| fixpoint | see [Fixpoint](#fixpoint) |


## Branching

- `main` is the only long-lived branch and the target of every pull request.
- `feat/<issue>` and `fix/<issue>` branch off `main` and return to it.
- Releases are `v*` tags on `main`.


## Commits

Commits are small, self-contained, and conventional. The issue number is the
scope:

```
fix(#1234): brief description

Longer explanation if needed.
```

The types are `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `style`,
`ci`, and `perf`. A breaking change marks the type with `!` before the colon:
`feat(#139)!: brief description`. A change with no issue uses `chore: ...` with
no scope, and a release commit is `chore(release): <version>`.

For example, `chore: update dependencies`.


## Pull requests

- Open as a draft targeting `main`; mark it ready when it is done.
- Link the issue with `Closes #N`.
- Leave `CHANGELOG.md` alone. The changelog is written from the merged
  commits when a release is cut.
- Say briefly what changed. The windows and darwin hosts run for a release,
  and earlier when the CI workflow is dispatched on the branch, which is worth
  doing for a windows or darwin change. What CI leaves out is local, see
  [Local checks](#local-checks).
- Squash merge, so the pull request title is the conventional commit and its
  body the explanation.


## Issues

File issues through the templates. Issues use an orthogonal, faceted tagging system across six sets:

- SemVer magnitude: `patch`, `minor`, `major`
- Kind of work: `feature`, `fix`, `removal`, `chore`, `performance`
- Where (domain or location): `testing`, `tooling`, `doc` (omitted when touching core compiler code)
- Severity and state: `critical`, `blocked`, `parked`, `security`
- Discussion: `discussion` (design proposals, RFCs, and open debates)

Tags mix and match across sets (for example, `patch`, `fix`, `tooling`). When opening an issue, select the applicable tags in the sidebar. There are no milestones. Work in flight is an open draft pull request, `parked` marks an issue deliberately set aside until something changes, and every other open issue is backlog. `blocked` is a tag that records state. Themes are epic issues with native sub-issues. SemVer impact comes from the `major`, `minor` and `patch` tags, never from a milestone.


## Versioning

Mach adheres strictly to [semantic versioning](https://semver.org/) (`vMAJOR.MINOR.PATCH`):
- `MAJOR`: breaking changes to the language grammar, compiler interface, or supported runtime contracts.
- `MINOR`: backward-compatible new language features, compiler flags, target additions, and optimizations.
- `PATCH`: backward-compatible bug fixes, documentation, and internal refactors.

The standard library is versioned separately in its own repository. SemVer impact is tracked directly on issues and pull requests via conventional commit types and issue tags. A release bump updates both `[project].version` in `mach.toml` and `MACH_VERSION` in `src/base/version.mach`. The bump lands on `main` as a `chore(release): X.Y.Z` pull request, and the tag `vX.Y.Z` is created on its merge commit. CD refuses a tag that is not on `main`.


## License

By contributing, you agree that your contributions will be licensed under the
[MIT License](LICENSE).
