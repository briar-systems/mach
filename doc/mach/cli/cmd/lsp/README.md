[mach](../../../README.md) / [cli](../../README.md) / [cmd](../README.md) / **lsp**

# mach.cli.cmd.lsp

`mach lsp`, which serves the Language Server Protocol over stdin and stdout, where the host
can: both members export one `run`, and the command line holds the command on every host

The directory's root module is [`mach.cli.cmd.lsp`](../lsp.md).

| Module | |
| :--- | :--- |
| [`absent`](absent.md) | `mach lsp` on a host that cannot serve: the server runs its analysis in a second process and its builds on threads, so where the host has neither the command is refused and says why |
| [`serving`](serving.md) | `mach lsp` on a host that can serve |
| [`shape`](shape.md) | what `mach lsp` is to the command line on every host, one that cannot serve included |

