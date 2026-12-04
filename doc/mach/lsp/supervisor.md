[mach](../README.md) / [lsp](README.md) / **supervisor**

# mach.lsp.supervisor

crash containment and recovery: the client-facing half of the server

The analysis worker runs the compiler front end over buffers the user is
actively breaking. A front-end defect there is an in-process fault - a bad
dereference, a failed assertion - and `std` exposes no way to trap one, so a
single-process server dies with it. What the client sees is a closed pipe: no
error, no message, no indication of which file or which request was involved.

So the process the editor talks to does not run the compiler. It owns the
client's stdin and stdout, spawns a second copy of this executable with
`--worker`, and relays frames between them. A fault in the worker is then an
ordinary child exit, which the parent survives and can explain.

Surviving is not the same as recovering. The state the worker held - open
documents, their current text, what the client negotiated at `initialize` -
died with it, and the client will not send any of it again. `mirror` keeps the
supervisor's own copy of exactly that, built from the frames the client sent,
so a replacement worker can be brought to the state the dead one was in.

Three threads:

  - the client pump reads the client, records each request, folds each frame
    into the mirror, and writes it to the current worker;
  - the main thread relays worker output, and on the worker's death reaps it,
    spawns a replacement, and arms a replay;
  - the watchdog ends a worker that is stuck, or slow to exit (`watchdog`).

The replay is performed by the client pump rather than by the thread that
spawned the worker, and that is not an arbitrary split. Replaying a session
means writing every open document's full text into the worker's input, which
is far more than a pipe holds; the worker answers with diagnostics for each,
which is far more than the other pipe holds. Whoever writes the replay must
not also be the one draining the answers, or the two block against each other
and the session hangs instead of recovering. The main thread is already
draining, so the pump writes.

The cost of that split is that a replay waits for the client's next frame. An
idle client sees a recovered session on its next keystroke rather than
immediately, which is invisible in practice: the request the worker died on is
answered with an error straight away, and that is what the client reacts to.

Source: [`src/lsp/supervisor.mach`](../../../src/lsp/supervisor.mach)

| Functions | |
| :--- | :--- |
| [`run`](#run) | run as the client-facing supervisor, returning the process exit code |

| Constants | |
| :--- | :--- |
| [`WORKER_FLAG`](#constants) | the argument that selects the worker role |
| [`COMMAND_WORD`](#constants) | the command of `mach` that serves the protocol, which a worker is started under too |
| [`EXIT_WORKER_CRASHED`](#constants) | exit code when the worker died on a signal and could not be recovered, distinct from a clean protocol exit (0) and a transport failure (1) so a wrapper can tell them apart |

---

## Functions

### run

```mach
pub fun run(alloc: *Allocator) i64
```

run as the client-facing supervisor, returning the process exit code

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `WORKER_FLAG` | `str` | `"--worker"` | the argument that selects the worker role |
| `COMMAND_WORD` | `str` | `"lsp"` | the command of `mach` that serves the protocol, which a worker is started under too |
| `EXIT_WORKER_CRASHED` | `i64` | `3` | exit code when the worker died on a signal and could not be recovered, distinct from a clean protocol exit (0) and a transport failure (1) so a wrapper can tell them apart |

