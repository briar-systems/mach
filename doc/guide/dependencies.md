# Dependencies

A dependency is another Mach project, realized under `dep/<id>`. `mach.toml` declares it, `mach dep` fetches it, and a build reads only what is already there.

## Declaring a dependency

```toml
[dep.std]
git     = "https://github.com/briar-systems/mach-std"
version = "^10.2.0"

[dep.helper]
path = "../helper"
```

The table key is the dependency's project id, the `id` its own `mach.toml` declares. The same name is its directory under `dep/` and the first segment of its module paths.

| Key | Meaning |
|---|---|
| `git` | A Git URL. It needs a `version` or a `ref`, never both |
| `version` | A range over the repository's releases. A release is a tag `vX.Y.Z` |
| `ref` | One selector: `tag/<name>`, `commit/<full id>`, or `branch/<name>` to follow a branch |
| `path` | A local project directory, relative to the manifest. Its files are copied into `dep/<id>` |

An exact ref takes the place of the range:

```toml
[dep.std]
git = "https://github.com/briar-systems/mach-std"
ref = "tag/v10.2.0"
```

## Version ranges

| Range | Accepts |
|---|---|
| `^1.2.3` | `>=1.2.3, <2.0.0` |
| `^0.4.2` | `>=0.4.2, <0.5.0`. Below 1.0 a minor release is breaking |
| `~1.2.3` | `>=1.2.3, <1.3.0` |
| `>=1.2`, `>1.2`, `<=1.2`, `<2` | That bound. A missing component is 0 |
| `=1.2.3` | Exactly that release |
| `>=1.2, <1.5` | Releases that satisfy every clause |

Every clause needs an operator, so a bare `1.2` is refused. `[project].mach` uses the same ranges for the compiler's version. Of the releases every range accepts, `mach dep` picks the highest.

## Importing a dependency

```mach fragment
use helper.lib.helper;
use std.print;
use std.runtime;

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    print.printlnf("{}", helper.twice(21));
    ret 0;
}
```

An import is `use <id>.<path>`: the dependency's id, then the file's path under its `src`. Here `helper.lib.helper` is `src/lib/helper.mach` of the project `helper`. [Modules](modules.md) covers `use`.

## Pins

There is no lock file. A git dependency's pin is the `pin` key of its `[dep.<id>]` table, the full commit it is realized at, which `mach dep add` and `mach dep update` write into `mach.toml`. A dependency the project reaches only through another one is pinned by a table holding its `pin` alone. Committing `mach.toml` commits the pins.

```toml
[dep.std]
git     = "https://github.com/briar-systems/mach-std"
version = "^10.6.0"
pin     = "cd3194fa207b169ef4218ce64bc5e251cd9949d5"
```

- `mach dep update` moves a pin, and `mach dep add` writes the pin of what it adds.
- `dep/` holds plain files: each dependency's files at its pin, and nothing of Git. `mach dep pull` rebuilds it from `mach.toml` alone, so it can be left out of the repository, as the `.gitignore` `mach init` writes does.
- A path dependency has no pin. `pull` and `update` copy it from its source again. The copy leaves out the source's `.git`, and the `dep/` and work directory of the source and of every project nested in it, so demos inside a library that depend on it with `path = "../.."` never copy each other's `dep/`. A nested `mach.toml` that is not valid TOML refuses the pull.
- `dep/` is flat. It holds every project the dependencies themselves depend on, one directory each, and one id is at one pin.

## The `mach dep` commands

| Command | Effect |
|---|---|
| `mach dep add <path> <id> --git <url>` | Declare a git dependency, pin it and realize it. It writes the caret range of the newest compatible release, or what `--range <range>` or `--ref <ref>` names |
| `mach dep add <path> <id> --path <dir>` | Declare a path dependency and copy it |
| `mach dep remove <path> <id>` | Remove the declaration. `--purge` also deletes the directories the removal orphans |
| `mach dep pull <path>` | Realize every dependency at its pin |
| `mach dep update <path> <id>` | Move the pin to the newest commit the declaration selects. `--all` updates every dependency and pins any that has none |
| `mach dep outdated <path>` | Show the pinned, the newest compatible and the latest release of each |
| `mach dep list <path>` | Show each declared dependency, its pin and its state |
| `mach dep info <source>` or `mach dep info <path> <id>` | Show one dependency in depth: its manifest at a release, who requires it, and which releases this compiler and the project can take |
| `mach dep verify <path>` | Check what `dep/` holds against the manifests and pins, changing nothing |

```sh
mach dep add . std --git https://github.com/briar-systems/mach-std
mach dep add . helper --path ../helper
mach dep pull .
```

A build never fetches, never resolves a range and never writes under `dep/`. It refuses a closure in which a realized release is outside a version range one of its manifests states (`dep.version_unmet`), as `mach dep pull` and `mach dep verify` do. A dependency that is not realized, as in a fresh clone, is refused with the command that fixes it:

```text
error[dep.unrealized] dependency 'std' is not checked out at './dep/std'. run `mach dep pull .`
```

The full rules are in the reference for [dependencies](../language/dependencies.md).
