[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **dep**

# mach.cli.cmd.dep

`mach dep` and its actions: list, info, add, remove, update, pull, outdated and verify

each action's flags are read here and its work is the package manager's (mach.package).

`mach dep info` judges each release three ways. `compiler` is whether the compiler range its
manifest states admits this mach. `range` is whether the root's declared range holds it.
`closure` is whether every other requirer's range holds it, each checked against the release
directly rather than by resolving again. a release the source takes as no candidate is marked
`excluded`, with a sentence naming why: its tag ships no mach.toml, its mach.toml is not valid
TOML or does not load (with the load's own message), or its [project].version does not match
the tag. `closure` is checked only against the closure's projects whose copy is at its pin: when
one is missing, stale or unreadable, `closure` is `-` (null in records) for every release, never
`ok`, and a sentence names each such project and points at `mach dep pull`. `latest` marks the
highest candidate that is no pre-release, in the view of a remote; a declared dependency marks
its `pinned` release instead. commits are shown by their first 12 characters, as `dep list`
shows pins.

Source: [`src/cli/cmd/dep.mach`](../../../../src/cli/cmd/dep.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach dep`: route to one action: list, info, add, remove, update, pull, verify or outdated, each a command over the dependency manager (mach.package) that renders what it reports |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LIST` | `std.args.Command` | `std_args.Command{...}` | `mach dep list` |
| `ADD` | `std.args.Command` | `std_args.Command{...}` | `mach dep add` |
| `REMOVE` | `std.args.Command` | `std_args.Command{...}` | `mach dep remove` |
| `UPDATE` | `std.args.Command` | `std_args.Command{...}` | `mach dep update` |
| `PULL` | `std.args.Command` | `std_args.Command{...}` | `mach dep pull` |
| `OUTDATED` | `std.args.Command` | `std_args.Command{...}` | `mach dep outdated` |
| `INFO` | `std.args.Command` | `std_args.Command{...}` | `mach dep info` |
| `VERIFY` | `std.args.Command` | `std_args.Command{...}` | `mach dep verify` |
| `ADD_POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach dep add` to beyond the parse |
| `UPDATE_POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach dep update` to beyond the parse |
| `VERIFY_POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach dep verify` to beyond the parse |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach dep` and its other actions to beyond the parse |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach dep` |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach dep`: route to one action: list, info, add, remove, update, pull, verify or outdated, each a
command over the dependency manager (mach.package) that renders what it reports

| Parameter | |
| :--- | :--- |
| `cx` | the call, its action read and its operands counted |
| **returns** | exit.OK, the code `exit.of` maps the action's rendered failure to, or the failure that kept the action from starting |

