[mach](../../README.md) / [cli](../README.md) / [cmd](README.md) / **lsp**

# mach.cli.cmd.lsp

`mach lsp`, which serves the Language Server Protocol over stdin and stdout, where the host
can: both members export one `run`, and the command line holds the command on every host

Source: [`src/cli/cmd/lsp.mach`](../../../../src/cli/cmd/lsp.mach)

| Forwards | |
| :--- | :--- |
| [`COMMAND`](#command), [`POLICY`](#policy), [`run`](#run) | |

---

## Forwards

### COMMAND

Forwards [`mach.cli.cmd.lsp.shape.COMMAND`](lsp/shape.md#constants).

```mach
pub val COMMAND: std.args.Command = std_args.Command{name: "lsp", aliases: args.NO_WORDS, help: "serve the Language Server Protocol on stdin and stdout", usage: "", flags: Slice[*std_args.Flag]{data: ?FLAGS[0], size: FLAGS_N}, commands: args.NO_COMMANDS, operand_min: 0, operand_max: 0, passthrough: false}
```

`mach lsp`

### POLICY

Forwards [`mach.cli.cmd.lsp.shape.POLICY`](lsp/shape.md#constants).

```mach
pub val POLICY: mach.cli.args.Policy = args.Policy{refused: args.NO_FLAGS, refusal: "", conflicts: args.NO_CONFLICTS}
```

what mach holds `mach lsp` to beyond the parse

### run

Forwards the first of these whose condition holds:

- [`mach.cli.cmd.lsp.serving.run`](lsp/serving.md#run), where `capability.HAS_CLOCK && capability.HAS_FILES && capability.HAS_PAGES && capability.HAS_PROCESS && capability.HAS_THREADS`
- [`mach.cli.cmd.lsp.absent.run`](lsp/absent.md#run), otherwise

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

`mach lsp [--worker]`

