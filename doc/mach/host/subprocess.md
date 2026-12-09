[mach](../README.md) / [host](README.md) / **subprocess**

# mach.host.subprocess

supervised child processes, where the host can start one. both members export one surface over
the shapes in mach.host.subprocess.shape. where the host has no process to start, every spawn is
refused, so a command that needs a child ends with a diagnostic that says so

Source: [`src/host/subprocess.mach`](../../../src/host/subprocess.mach)

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `STATE_UNSTARTED` | `val` | [`mach.host.subprocess.shape.STATE_UNSTARTED`](subprocess/shape.md#constants) | fresh from init, nothing spawned |
| `STATE_SPAWN_FAILURE` | `val` | [`mach.host.subprocess.shape.STATE_SPAWN_FAILURE`](subprocess/shape.md#constants) | the one spawn attempt started no child |
| `STATE_EXITED` | `val` | [`mach.host.subprocess.shape.STATE_EXITED`](subprocess/shape.md#constants) | the child exited with a code, and as a terminal kind, ended that way |
| `STATE_SIGNALED` | `val` | [`mach.host.subprocess.shape.STATE_SIGNALED`](subprocess/shape.md#constants) | the child was ended by a signal, and as a terminal kind, ended that way |
| `SubprocessTerminal` | `rec` | [`mach.host.subprocess.shape.SubprocessTerminal`](subprocess/shape.md#subprocessterminal) | how a child ended |
| `CaptureIoResult` | `rec` | [`mach.host.subprocess.shape.CaptureIoResult`](subprocess/shape.md#captureioresult) | what happened to a capture file |
| `SpawnOptions` | `rec` | [`mach.host.subprocess.shape.SpawnOptions`](subprocess/shape.md#spawnoptions) | how spawn starts a child, spawn_options giving the defaults |
| `spawn_options` | `fun` | [`mach.host.subprocess.shape.spawn_options`](subprocess/shape.md#spawn_options) | the options of a plain spawn: this process's directory, its streams and its group, with nothing captured |
| `Error` | `rec` | [`mach.host.subprocess.native.Error`](subprocess/native.md#error) or [`mach.host.subprocess.absent.Error`](subprocess/absent.md#error) | a refusal of this module |
| `refusal` | `fun` | [`mach.host.subprocess.native.refusal`](subprocess/native.md#refusal) or [`mach.host.subprocess.absent.refusal`](subprocess/absent.md#refusal) | the machine's refusal `e` to `verb` the child, an environment failure under `k` naming the child and, when `cwd` is given, the directory it runs in; an allocation refusal is internal |
| `refusal_of` | `fun` | [`mach.host.subprocess.native.refusal_of`](subprocess/native.md#refusal_of) or [`mach.host.subprocess.absent.refusal_of`](subprocess/absent.md#refusal_of) | the machine's refusal `e` of `op`, which names the child as its caller knows it (a runner, a build step); an allocation refusal is internal |
| `reason` | `fun` | [`mach.host.subprocess.native.reason`](subprocess/native.md#reason) or [`mach.host.subprocess.absent.reason`](subprocess/absent.md#reason) | what refused in `e`, static, for a line that names the child itself (a test that could not be launched); a failure goes through `refusal` |
| `unable` | `fun` | [`mach.host.subprocess.native.unable`](subprocess/native.md#unable) or [`mach.host.subprocess.absent.unable`](subprocess/absent.md#unable) | none: this host starts processes, so nothing is refused before a spawn is tried |
| `resolve` | `fun` | [`mach.host.subprocess.native.resolve`](subprocess/native.md#resolve) or [`mach.host.subprocess.absent.resolve`](subprocess/absent.md#resolve) | the program `name` names on PATH, as a path a spawn takes |
| `OwnedSubprocess` | `rec` | [`mach.host.subprocess.native.OwnedSubprocess`](subprocess/native.md#ownedsubprocess) or [`mach.host.subprocess.absent.OwnedSubprocess`](subprocess/absent.md#ownedsubprocess) | the owner of one supervised child, made by init and released by dnit |
| `init` | `fun` | [`mach.host.subprocess.native.init`](subprocess/native.md#init) or [`mach.host.subprocess.absent.init`](subprocess/absent.md#init) | make `p` a fresh owner with nothing spawned |
| `bound` | `fun` | [`mach.host.subprocess.native.bound`](subprocess/native.md#bound) or [`mach.host.subprocess.absent.bound`](subprocess/absent.md#bound) | give `p` a deadline `timeout` from now, which wait_any enforces |
| `expired` | `fun` | [`mach.host.subprocess.native.expired`](subprocess/native.md#expired) or [`mach.host.subprocess.absent.expired`](subprocess/absent.md#expired) | whether the child was terminated for outliving its deadline |
| `dnit` | `fun` | [`mach.host.subprocess.native.dnit`](subprocess/native.md#dnit) or [`mach.host.subprocess.absent.dnit`](subprocess/absent.md#dnit) | release what `p` owns: its pathname, and its capture file and identity |
| `spawn` | `fun` | [`mach.host.subprocess.native.spawn`](subprocess/native.md#spawn) or [`mach.host.subprocess.absent.spawn`](subprocess/absent.md#spawn) | start a child under `p`, which must be fresh from init: an owner spawns at most once, even when the spawn fails |
| `spawn_shell` | `fun` | [`mach.host.subprocess.native.spawn_shell`](subprocess/native.md#spawn_shell) or [`mach.host.subprocess.absent.spawn_shell`](subprocess/absent.md#spawn_shell) | start the host shell under `p`, which must be fresh from init, on `command`, shell text, with each of `operands` appended as one literal word quoted in that shell's grammar: `/bin/sh -c` on posix and `%ComSpec% /s /c` on windows, the interpreter std's shell spawn names |
| `spawn_native` | `fun` | [`mach.host.subprocess.native.spawn_native`](subprocess/native.md#spawn_native) or [`mach.host.subprocess.absent.spawn_native`](subprocess/absent.md#spawn_native) | spawn with the child's environment in native units, so an inherited variable with no UTF-8 spelling reaches it unit for unit |
| `running` | `fun` | [`mach.host.subprocess.native.running`](subprocess/native.md#running) or [`mach.host.subprocess.absent.running`](subprocess/absent.md#running) | whether `p` holds a child that has not ended, which a cancel or a timeout can stop |
| `wait` | `fun` | [`mach.host.subprocess.native.wait`](subprocess/native.md#wait) or [`mach.host.subprocess.absent.wait`](subprocess/absent.md#wait) | block until the running child of `p` ends, and reap it |
| `wait_any` | `fun` | [`mach.host.subprocess.native.wait_any`](subprocess/native.md#wait_any) or [`mach.host.subprocess.absent.wait_any`](subprocess/absent.md#wait_any) | supervise `count` owners until one of them reaches its terminal, and return that one reaped |
| `finish_capture` | `fun` | [`mach.host.subprocess.native.finish_capture`](subprocess/native.md#finish_capture) or [`mach.host.subprocess.absent.finish_capture`](subprocess/absent.md#finish_capture) | read the capture of a finished child back and close it, once |
| `abandon_capture` | `fun` | [`mach.host.subprocess.native.abandon_capture`](subprocess/native.md#abandon_capture) or [`mach.host.subprocess.absent.abandon_capture`](subprocess/absent.md#abandon_capture) | close the capture without reading it back, marking it failed |
| `capture_bytes` | `fun` | [`mach.host.subprocess.native.capture_bytes`](subprocess/native.md#capture_bytes) or [`mach.host.subprocess.absent.capture_bytes`](subprocess/absent.md#capture_bytes) | the captured bytes retained by finish_capture, borrowed from `p` |
| `capture_dnit` | `fun` | [`mach.host.subprocess.native.capture_dnit`](subprocess/native.md#capture_dnit) or [`mach.host.subprocess.absent.capture_dnit`](subprocess/absent.md#capture_dnit) | free the captured bytes and the capture identity of a finished capture, once |
| `timeout` | `fun` | [`mach.host.subprocess.native.timeout`](subprocess/native.md#timeout) or [`mach.host.subprocess.absent.timeout`](subprocess/absent.md#timeout) | terminate the running child for outliving its deadline and reap it |
| `cancel` | `fun` | [`mach.host.subprocess.native.cancel`](subprocess/native.md#cancel) or [`mach.host.subprocess.absent.cancel`](subprocess/absent.md#cancel) | terminate the running child as cancelled and reap it, as timeout does |

