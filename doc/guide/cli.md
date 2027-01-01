# CLI

`mach` is the compiler and the project tool. Every command names the project it works on, so the working directory never decides what is built.

## Command line

```text
mach <command> [options] <path>
```

```sh
mach build . -t linux-aarch64 -p release
```

- `<path>` is a project directory or its `mach.toml`, and it is required.
- A flag's value is the next argument or follows `=`, as `--report json` or `--report=json`.
- `mach <command> --help` lists every flag of a command.

## Commands

| Command | What it does |
|---|---|
| `build` | Compile a project, or one entry file |
| `check` | Type-check a project or one entry file without building it, or check one file's syntax |
| `run` | Run an executable a build already wrote |
| `test` | Build the project's tests and run them |
| `fmt` | Format source in the canonical layout |
| `migrate` | Rewrite a project from the previous major's spelling |
| `clean` | Remove the project's build output |
| `dep` | Manage the project's dependencies |
| `init` | Create a project |
| `doc` | Write reference documentation from the doc comments |
| `project` | Show and change the project manifest |
| `info` | Show the host target, or every target with `mach info targets` |
| `lsp` | Serve the Language Server Protocol to an editor |
| `skill` | Show the agent skills this compiler carries |
| `help` | Show a command's help |

## Selection

A build cell is one artifact for one target in one profile. `build`, `check`, `test` and `run` choose cells with the same three flags.

| Flag | Selects | With no flag |
|---|---|---|
| `-a, --artifact <pattern>` | `[artifact.<name>]` tables | Those marked `default = true`, or all |
| `-t, --target <pattern>` | `[target.<name>]` tables | The declared target matching the host |
| `-p, --profile <pattern>` | `[profile.<name>]` tables | The only profile, or the one marked `default = true` |

A pattern is a declared name or a glob, quoted so the shell leaves it alone: `-t 'linux-*'`. `--all` selects everything on each axis no flag names. `run` takes exactly one cell and has no `--all`.

`build`, `check`, `test` and `fmt` take `-v` to show each phase as it closes and `-q` to print errors only.

## `build`

```sh
mach build .
mach build . -t windows-x86_64 -p release
mach build hello.mach --source std=dep/std
```

A build compiles every module the artifact's entry reaches and links the result at the artifact's `out` path. Objects are cached, so the next build recompiles only what changed. The last line is an entry build: one file with no manifest, where `--source` binds a module prefix to a directory. On x86-64 linux and windows it is built for `x86-64-v3`, as a new project is, and `--isa x86-64` builds it for every x86-64 processor.

| Flag | Effect |
|---|---|
| `-o, --output <path>` | Write the linked artifact here. The selection must be one cell |
| `-O, --optimize`, `--no-optimize` | Override the profile's `optimize` |
| `--debug`, `--no-debug` | Override the profile's `debug` |
| `--checks`, `--no-checks` | Override the profile's `checks` |
| `--emit <asm\|ir\|ir-opt\|obj\|exe>` | A product to write. The default is `exe`. `ir` and `ir-opt` write each module's mirl text as a `.mirl` file under `ir/<artifact>/` and `ir-opt/<artifact>/`, and `asm` its masc listing as a `.masc` file under `asm/<artifact>/` |
| `--native` | Add every instruction set extension this machine's processor has. `check` and `test` take it too |
| `--no-cache` | Rebuild without reusing cached objects |
| `--plan` | Print the build plan without building |

In a project, `-O`, `--debug` and `--checks` change the selected profile, so the build must say where the different result goes: `mach build . -O -o out/fast`. So must one with `--native`: `mach build . --native -w out/native`.

## `check`

```sh
mach check .
mach check hello.mach --source std=dep/std
mach check --syntax src/bin/main.mach
mach check --syntax -
```

`check` type-checks the source the selected artifacts reach and writes nothing, so it is the fast loop while editing. `--declassified` lists every [declassification](secrecy.md) in the project.

The second line checks one entry file with no manifest. It takes what an entry build takes, `--source`, `-t`, `--kind`, `--linkage` and the narrowing flags `--env`, `--abi`, `--isa`, `--ext` and `--code-model`, so anything that builds can be checked.

`--syntax` only lexes and parses one file, or stdin for `-`, which diagnostics name `<stdin>`. It reads no project, source root or target and takes no selection or entry flag, so it suits an editor or a tool checking a buffer before it is saved. A name that resolves nowhere or a type that does not match passes it and fails a full `check`. Stdin is read by `--syntax` alone, since a full check names the entry's module by its path.

`check` stops before code generation, so what only the code generator sees is reported by `mach build` alone: the reading of an `asm` block's instructions (`asm.syntax` for an instruction, `asm.extension` and `asm.unsupported`, where `check` judges the block's head, operands and braces), a shader's SPIR-V and `op.*` refusals, the constant-time checks of encoded code (`secret.unverifiable` and `secret.target_*`), and the link (`link.*`). A clean `check` is not a clean build.

## `run`

```sh
mach run . -- one two
```

`run` launches the program a build wrote for one cell. It never builds, so after an edit it runs the old program until the next `mach build`. Arguments after `--` go to the program, and the program's exit status is the command's.

| Flag | Effect |
|---|---|
| `--runner <cmd>` | Launch the program through a command, such as `wine` |
| `--timeout <duration>` | Stop the program after a duration such as `30s` |

Under `--timeout` the program runs in its own process group, so that stopping it stops what it started too. That group has the terminal while the program runs: the program can read it, and Ctrl-C and Ctrl-Z there reach the program and not `mach`. A signal sent to `mach` itself stops the program as well.

## `test`

```sh
mach test . --filter is_leap
```

`test` builds the tests the selected artifact reaches and runs each in its own process. [Testing](testing.md) covers writing them.

| Flag | Effect |
|---|---|
| `--filter <substr>` | Run only the tests whose name contains the substring |
| `--list` | List the tests without running them |
| `--include-deps` | Also run the tests of dependencies |
| `--timeout <duration>` | Stop each test after a duration. The default is `60s` |

## `fmt`

```sh
mach fmt .
mach fmt src/bin/main.mach
mach fmt --check .
```

There is one layout and no configuration. A project path formats that project's own source in place, a file path formats one file, and `-` formats stdin to stdout. `--check` writes nothing and exits 1 when a file would change.

## `lsp`

```sh
mach lsp
```

The language server, on stdin and stdout. It takes no path: an editor starts it and names the workspace itself. [Editor support](editor.md) covers its configuration and tracing.

## `skill`

```sh
mach skill                   # the core skill and the index of topics
mach skill cli               # one topic
mach skill gpu/handles       # one reference of a topic
mach skill --export skills   # every skill as skills/<name>/SKILL.md
```

The skills an agent reads to use the language and this compiler. They are part of the compiler, so they always describe the release that prints them. A skill holds what most work in its topic needs, and ends with an index of its references, which hold the tables and the detail. `--export` writes each as an agent skill directory with `name` and `description` frontmatter: the core as `mach`, ending with the index of topics, and each topic as `mach-<topic>`. References go under `references/` beside the `SKILL.md`, which stays under 24,000 bytes, as some agents read no more. The topics are `cli`, `std`, `comptime`, `asm`, `ffi`, `secrecy` and `gpu`. An unknown topic or reference is refused naming those there are.

## `dep`

```sh
mach dep add . std --git https://github.com/briar-systems/mach-std
mach dep pull .
```

`mach dep <subcommand> <path>` manages what is checked out under `dep/`. The subcommands are `list`, `add`, `remove`, `update`, `pull`, `outdated` and `verify`, described in [Dependencies](dependencies.md). A build never fetches, so `mach dep pull .` comes first in a fresh clone.

## `init`

```sh
mach init demo
```

`init` creates the directory with a complete `mach.toml`, the entry `src/bin/main.mach`, and std pinned in `mach.toml` and realized under `dep/std`. The result builds and runs with no edits. It makes no git repository and no git file unless `--git` asks for one.

| Flag | Effect |
|---|---|
| `--kind <bin\|lib>` | `bin` (the default) makes an executable with the entry `src/bin/main.mach`. `lib` makes a `static` library with the entry `src/lib/<id>.mach` |
| `--name <id>` | The project id. The default is the directory name |
| `--no-std` | Declare no std, so nothing is read from the network, and write an empty entry. Only with `--kind lib` |
| `--git` | Make the directory a git repository with a `.gitignore` of `/out/` and `/dep/` |

The flags compose: `mach init mylib --kind lib --no-std --git` makes a library with no dependency in a new repository.

## Reports

Every command takes `--report <human|json|lines>`. `json` turns stderr into records, one JSON object per line: each diagnostic, each test result, `mach info`'s rows and a closing summary. `lines` writes the same records as tab-separated `key=value` fields. The records are the stable interface for editors, CI and scripts.

```sh
mach check . --report json
```

```text
{"schema":4,"record":"summary","errors":0,"warnings":0,"notes":0,"outcome":"success","exit_code":0}
```

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Success. For `test`, every test that ran passed or skipped |
| `1` | A refusal: a usage error, a bad manifest, a compile error, a failed test, a file that differs under `--check` |
| `2` | An internal failure of the compiler |
| `3` | A failure of the environment, such as a directory that cannot be written |

A build of several cells attempts each one and exits with the worst result. `mach run` exits with the program's own status.

The full rules are in the reference for [selection and builds](../language/build.md), [the readout](../language/readout.md) and [report records](../language/report-records.md).
