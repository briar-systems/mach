[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **run**

# mach.cli.cmd.run

`mach run`, which launches an already built executable with the arguments after `--`

a runner the target declares, or `--runner`, launches it instead, and a target that is
not the host's and has neither is refused. under `--timeout` the program runs in its
own process group, which has the terminal while it runs, and is stopped when the time
is up, or when mach is interrupted.

Source: [`src/cli/cmd/run.mach`](../../../../src/cli/cmd/run.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach run`: execute the project's already-built binary, forwarding the arguments after `--` to it |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach run` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach run` to beyond the parse |

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach run`: execute the project's already-built binary, forwarding the arguments after
`--` to it. a target that declares a `runner` launches the expanded runner followed by
the arguments instead, and `--runner <cmd>` replaces it for this run with
`<cmd> <binary> <args>`. a target that is not the host's and has neither is refused.
`--timeout <duration>` runs the program in its own process group and terminates it
after the duration, and on an interrupt of mach. the group has the terminal, so the
program reads it and its Ctrl-C reaches the program

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | the program's exit code. 128 plus the signal number when it was killed by a signal. exit.TIMEOUT when the timeout expired. otherwise mach's own failure: a user failure for a usage error or an artifact that is missing or that the system refuses to execute (a malformed image fails the spawn on windows), an environment failure for a wait, an internal one out of memory |

