# Files

Source files use the `.mach` extension. A project has a `mach.toml` at its
root, a source directory the manifest names (`src` by convention), and one
entry module per artifact, named by the artifact's `entry` key. The
compiler attaches no meaning to any file name. By convention an entry sits
in a directory of its own, so nothing else under `src` reads as one:
`src/bin/` for an executable and `src/lib/` for a library. `mach init`
scaffolds `src/bin/main.mach` for a binary and `src/lib/<id>.mach` for a
library.

An artifact's build is rooted at its entry module and follows `use` and `fwd`
edges from there. A file under `src` that no entry reaches is not part of that
artifact, under `mach build`, `mach check` and `mach test` alike, so a test
runs only in a module an entry reaches (see [test.md](test.md#which-tests-run)).

## Executable entry

The compiler does not special-case a `main` function. An executable's entry is
whichever function **exports the linker symbol** `main`, tagged with
[`#[symbol("main")]`](attributes.md) and matching the runtime's expected
signature:

```mach
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    ret 0;
}
```

`std.runtime` defines the symbol each system's catalog names as the process
entrypoint: `_start` on linux, wasi and freestanding targets, `mainCRTStartup`
on windows, `start` on darwin and `efi_main` on uefi. The linker enters the
image there and never at `main`. The runtime's entry decodes `argc`/`argv`,
calls whatever function exports `main`, and terminates the process with its
returned exit code, so `main` is kept by that call like any other function.
`use std.runtime;` is **required** to link the entry into the binary, even
though no code references it by name. Without it the link is refused with
`link.input_invalid` at the artifact's `entry` key, naming the entry symbol the
link did not find and that a `use` of the module defining it belongs in the
artifact's entry:

```
error[link.input_invalid] the link does not define the entry symbol `_start`. an image takes its entry symbol from a module its artifact's entry reaches, so write a `use` of the module that defines it in that entry, or a `#[testing] use` where only the tests need one, as a library's do
```

A library's tests link into an executable too (see
[test.md](test.md#the-runner)), so a library entry states
`#[testing] use std.runtime;`. A module reached only through a `#[testing] use`
is emitted only by `mach test` (see
[attributes.md](attributes.md#testing--test-only-declaration)), so the tests
link and the library itself carries no runtime. A plain `use std.runtime;` in a
library entry links too, but ships the runtime's entry inside the library,
where it can collide with the entry of the program that links it.

Only the exported `main` symbol is what the runtime calls, and the Mach-level
function name is irrelevant, so `fun entry(...)` tagged `#[symbol("main")]` works identically.

## mach.toml

The project manifest. It declares the project's identity, its targets, its
profiles, its artifacts, and its dependencies, and every table is required to
be complete. The full reference is [manifest.md](manifest.md). A binary
project as `mach init` writes it, shown with one of the six targets it
declares (`linux-x86_64`, `linux-aarch64`, `darwin-x86_64`, `darwin-aarch64`,
`windows-x86_64`, `windows-aarch64`), each stating every part mink's catalog
gives it but `isa`. That is left to the system's floor, except on
`linux-x86_64` and `windows-x86_64`, which state
[`x86-64-v3`](manifest.md#what-mach-init-selects). A linux target states no
`env`, the two darwin targets state `env = "macos"` and the windows target
`env = "msvc"`:

```toml
[project]
id = "myproj"
version = "0.1.0"
mach = "^8"
src = "src"
work = "out/{target.name}/{profile.name}"

[target.linux-x86_64]
arch = "x86_64"
sys  = "linux"
abi  = "sysv64"
isa  = "x86-64-v3"

[artifact.myproj]
kind = "bin"
entry = "bin/main.mach"
out = "{project.work}/bin/myproj{artifact.suffix}"
targets = ["*"]

[profile.debug]
default = true
optimize = false
debug = true
simd = "scalarize"

[profile.release]
optimize = true
debug = false
simd = "scalarize"

[dep.std]
git = "https://github.com/briar-systems/mach-std"
version = "^11.20.0"
```

The manifest declares no `[link.*]` table: the system libraries a program
needs on darwin and windows are std's `export = true` entries, which travel to
every project that uses it. A library project (`mach init --kind lib`) differs only
in its artifact, a `static` one with `entry = "lib/<id>.mach"` and
`export = true`, and in its entry, which holds `#[testing] use std.runtime;` so
the library's tests link and the library carries no runtime (see
[Executable entry](#executable-entry)). The `[dep.std]` selection is the one the running compiler
states for std, the caret range of the newest release in `^11`, written as
`mach dep add` writes it (see
[dependencies.md](dependencies.md#releases-and-resolution)).

The `id` is the root of every module path the project exposes. A file at
`src/foo/bar.mach` is reachable as `myproj.foo.bar`. The dependency `std` is
the standard library, pinned in the manifest, realized at `dep/std/` as plain
files, and addressed as `std.*` in source.

## What mach init does

- **The directory.** `mach init <dir>` takes exactly one operand, the
  project's directory, made when it does not exist. `mach init .` names the
  working directory.
- **The id.** `--name` gives it, else the directory's name. A `use` path must
  be able to spell the id, so it starts with a letter or `_` and holds only
  letters, digits and `_`. A directory name such as `my-app` becomes `my_app`,
  each `-` written as `_`, and `mach init` says which id it chose. A `--name`
  that is not an id, or a directory name that is still not one after that, is
  refused with `project.invalid_id`. `mach init` refuses to scaffold over an
  existing `mach.toml` or entry file (`project.file_exists`) unless `--force`
  is given.
- **std.** `[dep.std]` is declared at the selection the running compiler states
  for std (`^11`). A ref is written as
  it is. A range is resolved before anything is written, reading std's releases
  from the network once (shown on the live line and, under `-v`, logged as the
  `fetch` stage, and pinning std reads the same listing), and when no
  release in it
  exists nothing is created. For a library the error names the way on: `mach
  init --kind lib --no-std`, then `mach dep add <dir> std --git <url> --ref
  branch/<name>` to take std from a branch.
- **`--kind bin|lib`** chooses the artifact: `bin` (the default) an executable
  with the entry `src/bin/main.mach`, `lib` a static library with the entry
  `src/lib/<id>.mach`.
- **`--no-std`** declares no dependency, reads nothing from the network, and
  writes an empty library entry with the six targets. It makes only a library.
  An executable without std takes its entry, its exit and its target from a
  runtime of its own, which `mach init` cannot write, so `--no-std` with
  `--kind bin`, or with no `--kind`, is refused as `cli.flag_conflict`.
- **Git.** By default `mach init` makes no `.git`, no `.gitignore` and no other
  git file. With `--git` the directory is made a repository on the branch
  `main` (unless it stands in one already), and a `.gitignore` holding `/out/`,
  the work directory every build writes under, and `/dep/`, which `mach dep
  pull` realizes from the manifest's pins, is written where none exists. The
  repository is written by mach itself, with no `git` program. std is pinned
  and realized the same way either way.
- **Flags compose.** `--kind`, `--no-std` and `--git` are independent, and
  there are no named presets.
- **The files** are written whole or not at all. When a write fails, every file
  and directory `mach init` made is removed again, and nothing that was there
  before is touched. A file `--force` replaces is replaced after every new file
  is written, so a failure among the new ones replaces nothing.
- **A failure** after the files are written, in making the repository or in pinning std,
  leaves the project complete and says which step to rerun.

## See also

- [modules.md](modules.md): how files map to module paths
- [use.md](use.md): referencing modules from other modules
- [attributes.md](attributes.md): `#[symbol("main")]` and the linker-name override
