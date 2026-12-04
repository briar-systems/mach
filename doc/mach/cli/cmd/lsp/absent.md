[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / [lsp](README.md) / **absent**

# mach.cli.cmd.lsp.absent

`mach lsp` on a host that cannot serve: the server runs its analysis in a second process and
its builds on threads, so where the host has neither the command is refused and says why

Source: [`src/cli/cmd/lsp/absent.mach`](../../../../../src/cli/cmd/lsp/absent.mach)

Uses types from [`mach.base.fail`](../../../base/fail.md), [`mach.cli.args`](../../args.md).

| Functions | |
| :--- | :--- |
| [`run`](#run) | refuse to serve: the host cannot start the worker |

---

## Functions

### run

```mach
pub fun run(cx: *mach.cli.args.Call) res[i64, mach.base.fail.Fail]
```

refuse to serve: the host cannot start the worker

