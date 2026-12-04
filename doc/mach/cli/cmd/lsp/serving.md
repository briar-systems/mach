[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / [lsp](README.md) / **serving**

# mach.cli.cmd.lsp.serving

`mach lsp` on a host that can serve

the process a client starts is the supervisor: it owns the client's stdio and runs no
compiler code, so a front-end fault is a worker exit it survives and explains. it starts
this command again with `--worker` for the analysis worker. nothing but the protocol is
written to stdout.

Source: [`src/cli/cmd/lsp/serving.mach`](../../../../../src/cli/cmd/lsp/serving.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md), [`mach.cli.args`](../../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | `mach lsp [--worker]` |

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

