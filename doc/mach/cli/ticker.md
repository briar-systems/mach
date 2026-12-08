[mach](../README.md) / [cli](README.md) / **ticker**

# mach.cli.ticker

a thread that calls back on a period, where the host has a thread to give. both members export
one ticker, and on a host with no threads none starts, as where the host refuses the thread

Source: [`src/cli/ticker.mach`](../../../src/cli/ticker.mach)

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `Ticker` | `rec` | [`mach.cli.ticker.threaded.Ticker`](ticker/threaded.md#ticker) or [`mach.cli.ticker.absent.Ticker`](ticker/absent.md#ticker) | a running ticker, which must not move while it runs |
| `start` | `fun` | [`mach.cli.ticker.threaded.start`](ticker/threaded.md#start) or [`mach.cli.ticker.absent.start`](ticker/absent.md#start) | start `tick(ctx)` every `period` under `lock`, which the caller does not hold |
| `stop` | `fun` | [`mach.cli.ticker.threaded.stop`](ticker/threaded.md#stop) or [`mach.cli.ticker.absent.stop`](ticker/absent.md#stop) | stop a started ticker, returning once its thread has ended |

