[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / [lsp](README.md) / **shape**

# mach.cli.cmd.lsp.shape

what `mach lsp` is to the command line on every host, one that cannot serve included

Source: [`src/cli/cmd/lsp/shape.mach`](../../../../../src/cli/cmd/lsp/shape.mach)

Uses types from [`mach.cli.args`](../../args.md).

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `WORKER` | `std.args.Flag` | `std_args.Flag{...}` | `--worker`: run as the analysis worker the supervisor starts, not for a client to give |
| `COMMAND` | `std.args.Command` | `std_args.Command{...}` | `mach lsp` |
| `POLICY` | `mach.cli.args.Policy` | `args.Policy{...}` | what mach holds `mach lsp` to beyond the parse |

