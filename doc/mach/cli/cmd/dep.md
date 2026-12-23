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
highest candidate that is no pre-release, in the view of a remote. a declared dependency marks
its `pinned` release instead. commits are shown by their first 12 characters, as `dep list`
shows pins.

Source: [`src/cli/cmd/dep.mach`](../../../../src/cli/cmd/dep.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md), [`mach.cli.report`](../report.md), [`mach.package.closure`](../../package/closure.md), [`mach.package.report`](../../package/report.md), [`mach.session`](../../session.md).

| Type | | |
| :--- | :--- | :--- |
| [`Action`](#action) | `rec` | one dependency action: the session it runs in, the report the package manager writes to and, where the action works the closure itself, the operation open on it |

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach dep`: route to one action: list, info, add, remove, update, pull, verify or outdated, each a command over the dependency manager (mach.package) that renders what it reports |
| [`action_begin`](#action_begin) | start `act`'s session and report and, when `root` is given, an operation on the project there |
| [`action_end`](#action_end) | end `act`'s operation, if it has one open, and render how the action ran |
| [`action_dnit`](#action_dnit) | release what `act` holds |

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

## Types

### Action

```mach
pub rec Action {
    s:    mach.session.Session;
    rep:  mach.package.report.Report;
    op:   mach.package.closure.Operation;
    open: bool;
}
```

one dependency action: the session it runs in, the report the package manager writes to and,
where the action works the closure itself, the operation open on it. it holds pointers into
itself, so it is filled in place by `action_begin` and never copied

| Field | Type | |
| :--- | :--- | :--- |
| `s` | `mach.session.Session` | the session, running git in the caller's environment |
| `rep` | `mach.package.report.Report` | the report, rendered into the command's own |
| `op` | `mach.package.closure.Operation` | the operation on the project's closure, live while `open` |
| `open` | `bool` | `op` has yet to be ended |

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

### action_begin

```mach
pub fun action_begin(act: *Action, a: *std.allocator.Allocator, r: *mach.cli.report.Report, environ: std.system.os.Environment, root: str) err[mach.base.fail.Fail]
```

start `act`'s session and report and, when `root` is given, an operation on the project there

| Parameter | |
| :--- | :--- |
| `act` | filled in, released with `action_dnit` |
| `a` | owns what the action allocates |
| `r` | the command's report |
| `environ` | the environment git runs in |
| `root` | the project whose closure the action works, nil for one that opens no operation |
| **returns** | the failure that kept the action from starting, nothing then held |

### action_end

```mach
pub fun action_end(act: *Action, ran: err[mach.base.fail.Fail]) i64
```

end `act`'s operation, if it has one open, and render how the action ran

| Parameter | |
| :--- | :--- |
| `act` | the action |
| `ran` | how its work went |
| **returns** | exit.OK, or the code `exit.of` maps the rendered failure to |

### action_dnit

```mach
pub fun action_dnit(act: *Action)
```

release what `act` holds. an operation left open, by a return that reports its own failure, is
released with it

| Parameter | |
| :--- | :--- |
| `act` | the action |

