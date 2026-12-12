# Project layout

A project is a directory with a `mach.toml` manifest at its root and `.mach` files under a source directory. Every command takes that directory, as in `mach build .`.

## What mach init writes

```sh
mach init demo
```

```text
demo/
  .gitignore
  mach.toml
  dep/
    std/
  src/
    bin/
      main.mach
```

| Path                | Holds                                                                                            |
| ------------------- | ------------------------------------------------------------------------------------------------ |
| `mach.toml`         | The project's id, targets, artifacts, profiles and dependencies. See [Manifest](manifest.md)     |
| `src/`              | Every source file. The manifest's `src` key names it                                             |
| `src/bin/main.mach` | The entry of the executable                                                                      |
| `dep/std/`          | The standard library's files at the pin `mach.toml` records. See [Dependencies](dependencies.md) |
| `.gitignore`        | Under `--git` only: two lines, `/out/` and `/dep/`                                               |

With `--git` the directory is made a git repository unless it is already inside one. Without it, nothing of git is written.

| Flag                | Effect                                                                                   |
| ------------------- | ---------------------------------------------------------------------------------------- |
| `--kind <bin\|lib>` | Write an executable (`bin`, the default) or a library (`lib`)                            |
| `--name <id>`       | Set the project id. The default is the directory's name, with each `-` written as `_`    |
| `--git`             | Make a repository and a `.gitignore`                                                     |
| `--no-std`          | No std, no `dep/`, nothing read from the network, and an empty entry. Only for a library |

## Build output

`mach build` writes under `out/` by default, one directory per target and profile. This is configurable in your `mach.toml`. `mach clean .` removes what builds write.

```sh
mach build .
mach build . -p release
```

```text
out/
  linux-x86_64/
    debug/
      bin/demo
    release/
      bin/demo
```

Object files, caches, and extra build artifacts (like IR or assembly output, if requested) sit beside each `bin/`.

## Module paths

Every source file is a module. Its path is the project id, then the file's path under `src`, with `.` between the parts.

| File                     | Module               |
| ------------------------ | -------------------- |
| `src/config.mach`        | `demo.config`        |
| `src/shapes/circle.mach` | `demo.shapes.circle` |
| `src/bin/main.mach`      | `demo.bin.main`      |
| `dep/std/src/print.mach` | `std.print`          |

A module is named by its full path everywhere, inside its own project too. [Modules](modules.md) covers importing one.

## Entries

An entry is the file a build starts from. Each artifact in the manifest names one, relative to `src`.

| Entry               | Written by             | Builds                         |
| ------------------- | ---------------------- | ------------------------------ |
| `src/bin/main.mach` | `mach init`            | An executable, under `bin/`    |
| `src/lib/<id>.mach` | `mach init --kind lib` | A static library, under `lib/` |

- These names are conventions. The compiler gives no meaning to `bin`, `lib`, `main`, or their locations in your project. These are configurable in your project file.
- A build compiles the entry and every module it reaches through imports. A file no entry reaches is not compiled, so an error in it goes unreported.
- A project can declare several artifacts, each with its own entry.
- The function a program starts at is marked by an attribute, shown in [Hello world](hello-world.md). The compiler knows nothing about entry points. `std.runtime` provides the symbol the linker starts at, and calls your `main`.

The full rules are in the reference for [files](../language/files.md) and [modules](../language/modules.md).
