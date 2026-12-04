[mach](../README.md) / [lsp](README.md) / **frontend**

# mach.lsp.frontend

what the linked compiler frontend needs from the thread it runs on

the server runs the compiler's frontend on the analysis thread and the
rebuild worker. The compiler runs that frontend on a
thread it sizes itself, and its readers refuse an input by the stack left, so
how deep a project may nest follows the reserve. A thread spawned with std's
2 MiB default, or any reserve below the compiler's, refuses in an editor what mach
builds (#345). A reserve is address space, not memory, so holding the
compiler's own size costs nothing until the frontend actually uses it.

Source: [`src/lsp/frontend.mach`](../../../src/lsp/frontend.mach)

| Constants | |
| :--- | :--- |
| [`STACK_RESERVE`](#constants) | the stack reserve of every thread that runs the linked frontend, in bytes |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `STACK_RESERVE` | `usize` | `lstack.WORKER_RESERVE` | the stack reserve of every thread that runs the linked frontend, in bytes |

