[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **init**

# mach.cli.cmd.init

`mach init`, which scaffolds a project: its manifest, entry file and std dependency

the entry is `src/bin/main.mach` with a bin artifact, or under `--kind lib`
`src/lib/<id>.mach` with a static artifact. std is declared at the selection the running
compiler states for it, a followed ref as written or the caret range of the newest release in
a stated range, resolved before anything is written, so a project is made whole or not at
all, and is then pinned and realized. `--no-std` declares no dependency, reads nothing from
the network and writes an entry that uses nothing. `--git` makes the project a repository
that ignores its work directory and its dependency root, and without it no git file is made.

Source: [`src/cli/cmd/init.mach`](../../../../src/cli/cmd/init.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach init`: scaffold a project |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `std.args.Command` | `std_args.Command{name: "init", aliases: args.NO_WORDS, help: "create a project", usage: "<dir>", flags: Slice[*std_args.Flag]{data: ?FLAGS[0], size: FLAGS_N}, commands: args.NO_COMMANDS, operand_min: 1, operand_max: 1, passthrough: false}` | `mach init` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{refused: args.NO_FLAGS, refusal: "", conflicts: args.NO_CONFLICTS}` | what mach holds `mach init` to beyond the parse |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach init`: scaffold a project. the positional names the directory and, unless `--name` is given, the project id: the directory's name, with each '-'
written as '_' where the name is not a project id as written. an absent directory is created
whole; an existing one is filled in, and `--force` allows overwriting mach.toml and the entry
file. the entry is src/bin/main.mach and a bin artifact, or with `--kind lib` src/lib/\<id>.mach
and a static artifact. std is declared at the selection this compiler states for it, a range
being resolved before anything is written, and is pinned and realized once the project is.
`--no-std` declares no dependency, reads nothing from the network and makes only a library.
with `--git` the project is made a repository unless it stands in one, and a `.gitignore`
naming its work directory and its dependency root is written where none is. `--quiet` leaves
out the results

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | exit.OK, or the failure: a user one for an invalid id or a refused overwrite, otherwise the class of the failure that resolving, initializing git or checking out met |

