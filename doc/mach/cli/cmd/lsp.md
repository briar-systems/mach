[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **lsp**

# mach.cli.cmd.lsp

`mach lsp`, which serves the Language Server Protocol over stdin and stdout

the process a client starts is the supervisor: it owns the client's stdio and runs no
compiler code, so a front-end fault is a worker exit it survives and explains. it starts
this command again with `--worker` for the analysis worker. nothing but the protocol is
written to stdout.

Source: [`src/cli/cmd/lsp.mach`](../../../../src/cli/cmd/lsp.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.cli.args`](../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach lsp [--worker]` |

| Constants | |
| :--- | :--- |
| [`COMMAND`](#constants) | `mach lsp` |
| [`POLICY`](#constants) | what mach holds `mach lsp` to beyond the parse |

---

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach lsp [--worker]`

| Parameter | |
| :--- | :--- |
| `cx` | the call |
| **returns** | the server's exit code: 0 after `shutdown` then `exit`, 1 for any other ending |

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `std.args.Command` | `std_args.Command{name: "lsp", aliases: args.NO_WORDS, help: "serve the Language Server Protocol on stdin and stdout", usage: "", flags: Slice[*std_args.Flag]{data: ?FLAGS[0], size: FLAGS_N}, commands: args.NO_COMMANDS, operand_min: 0, operand_max: 0, passthrough: false}` | `mach lsp` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{refused: args.NO_FLAGS, refusal: "", conflicts: args.NO_CONFLICTS}` | what mach holds `mach lsp` to beyond the parse |

