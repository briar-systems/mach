[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **lsp**

# mach.cli.cmd.lsp

`mach lsp`, which serves the Language Server Protocol over stdin and stdout, where the host
can: both members export one `run`, and the command line holds the command on every host

Source: [`src/cli/cmd/lsp.mach`](../../../../src/cli/cmd/lsp.mach)

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `COMMAND` | `val` | [`mach.cli.cmd.lsp.shape.COMMAND`](lsp/shape.md#constants) | `mach lsp` |
| `POLICY` | `val` | [`mach.cli.cmd.lsp.shape.POLICY`](lsp/shape.md#constants) | what mach holds `mach lsp` to beyond the parse |
| `run` | `fun` | [`mach.cli.cmd.lsp.serving.run`](lsp/serving.md#run) or [`mach.cli.cmd.lsp.absent.run`](lsp/absent.md#run) | `mach lsp [--worker]` |

