[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / [lsp](README.md) / **shape**

# mach.cli.cmd.lsp.shape

what `mach lsp` is to the command line on every host, one that cannot serve included

Source: [`src/cli/cmd/lsp/shape.mach`](../../../../../src/cli/cmd/lsp/shape.mach)

Uses types from [`mach.cli.args`](../../args.md).

| Constants | |
| :--- | :--- |
| [`WORKER`](#constants) | `--worker`: run as the analysis worker the supervisor starts, not for a client to give |
| [`COMMAND`](#constants) | `mach lsp` |
| [`POLICY`](#constants) | what mach holds `mach lsp` to beyond the parse |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `WORKER` | `std.args.Flag` | `std_args.Flag{long: "worker", short: 0, value: nil, repeat: false, negatable: false, help: "run as the analysis worker (started by the server itself)"}` | `--worker`: run as the analysis worker the supervisor starts, not for a client to give |
| `COMMAND` | `std.args.Command` | `std_args.Command{name: "lsp", aliases: args.NO_WORDS, help: "serve the Language Server Protocol on stdin and stdout", usage: "", flags: Slice[*std_args.Flag]{data: ?FLAGS[0], size: FLAGS_N}, commands: args.NO_COMMANDS, operand_min: 0, operand_max: 0, passthrough: false}` | `mach lsp` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{refused: args.NO_FLAGS, refusal: "", conflicts: args.NO_CONFLICTS}` | what mach holds `mach lsp` to beyond the parse |

