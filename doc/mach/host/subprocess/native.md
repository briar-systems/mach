[mach](../../README.md) / [host](../README.md) / [subprocess](README.md) / **native**

# mach.host.subprocess.native

supervised child processes

an OwnedSubprocess owns one child from spawn to reap. it moves through
STATE_UNSTARTED, then STATE_RUNNING or STATE_SPAWN_FAILURE, then
STATE_EXITED or STATE_SIGNALED as the terminal is observed, and ends in
STATE_REAPED. each step happens at most once: an owner spawns once, observes
one terminal and reaps once, so a child is never waited on twice and a pid
is never reused under a stale owner. wait, wait_any, timeout and cancel are
the ways to reach the terminal. a capture, when the spawn asked for one, is
a file the child writes and the owner reads back after the child is done.

Source: [`src/host/subprocess/native.mach`](../../../../src/host/subprocess/native.mach)

Uses types from [`mach.base.diagnostic.kind`](../../base/diagnostic/kind.md), [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Request`](#request) | `def` | the termination a supervisor asked for |
| [`Error`](#error) | `rec` | a refusal of this module |
| [`OwnedSubprocess`](#ownedsubprocess) | `rec` | the owner of one supervised child, made by init and released by dnit |

| Functions | |
| :--- | :--- |
| [`failure`](#failure) | the refusal `cause`, named by `identity` |
| [`refusal`](#refusal) | the machine's refusal `e` to `verb` the child, an environment failure under `k` naming the child and, when `cwd` is given, the directory it runs in; an allocation refusal is internal |
| [`refusal_of`](#refusal_of) | the machine's refusal `e` of `op`, which names the child as its caller knows it (a runner, a build step); an allocation refusal is internal |
| [`reason`](#reason) | what refused in `e`, static, for a line that names the child itself (a test that could not be launched); a failure goes through `refusal` |
| [`unable`](#unable) | none: this host starts processes, so nothing is refused before a spawn is tried |
| [`resolve`](#resolve) | the program `name` names on PATH, as a path a spawn takes |
| [`init`](#init) | make `p` a fresh owner with nothing spawned |
| [`bound`](#bound) | give `p` a deadline `timeout` from now, which wait_any enforces |
| [`expired`](#expired) | whether the child was terminated for outliving its deadline |
| [`dnit`](#dnit) | release what `p` owns: its pathname, and its capture file and identity |
| [`spawn`](#spawn) | start a child under `p`, which must be fresh from init: an owner spawns at most once, even when the spawn fails |
| [`spawn_shell`](#spawn_shell) | start the host shell under `p`, which must be fresh from init, on `command`, shell text, with each of `operands` appended as one literal word quoted in that shell's grammar: `/bin/sh -c` on posix and `%ComSpec% /s /c` on windows, the interpreter std's shell spawn names |
| [`spawn_native`](#spawn_native) | spawn with the child's environment in native units, so an inherited variable with no UTF-8 spelling reaches it unit for unit |
| [`running`](#running) | whether `p` holds a child that has not ended, which a cancel or a timeout can stop |
| [`wait`](#wait) | block until the running child of `p` ends, and reap it |
| [`wait_any`](#wait_any) | supervise `count` owners until one of them reaches its terminal, and return that one reaped |
| [`finish_capture`](#finish_capture) | read the capture of a finished child back and close it, once |
| [`abandon_capture`](#abandon_capture) | close the capture without reading it back, marking it failed |
| [`capture_bytes`](#capture_bytes) | the captured bytes retained by finish_capture, borrowed from `p` |
| [`capture_dnit`](#capture_dnit) | free the captured bytes and the capture identity of a finished capture, once |
| [`timeout`](#timeout) | terminate the running child for outliving its deadline and reap it |
| [`cancel`](#cancel) | terminate the running child as cancelled and reap it, as timeout does |

---

## Types

### Request

```mach
pub def Request: u8
```

the termination a supervisor asked for

### Error

```mach
pub rec Error {
    identity: str;
    cause:    Cause;
}
```

a refusal of this module

| Field | Type | |
| :--- | :--- | :--- |
| `identity` | `str` | the pathname of the child, or "subprocess" before one is known, borrowed from the owner or the caller |
| `cause` | `Cause` | what refused |

### OwnedSubprocess

```mach
pub rec OwnedSubprocess {
    child:           std.process.exec.Child;
    state:           SubprocessState;
    terminal:        SubprocessTerminal;
    requested:       Request;
    capture:         OwnedCapture;
    has_capture:     bool;
    spawn_attempted: bool;
    reap_count:      u8;
    pathname:        *u8;
    has_deadline:    bool;
    deadline:        std.chrono.time.Instant;
    timeout:         std.chrono.duration.Duration;
    watch:           std.process.exec.ExitWatch;
}
```

the owner of one supervised child, made by init and released by dnit

| Field | Type | |
| :--- | :--- | :--- |
| `child` | `std.process.exec.Child` | the child's handle while it runs |
| `state` | `SubprocessState` | where the owner is in its lifecycle (see STATE_UNSTARTED) |
| `terminal` | `SubprocessTerminal` | how the child ended, once observed |
| `requested` | `Request` | the termination a supervisor asked for |
| `capture` | `OwnedCapture` | the capture file and what was read back from it |
| `has_capture` | `bool` | the spawn asked for a capture |
| `spawn_attempted` | `bool` | spawn has run, so it cannot run again |
| `reap_count` | `u8` | times the child was reaped, never more than one |
| `pathname` | `*u8` | the owned copy of the child's pathname, naming its errors |
| `has_deadline` | `bool` | bound set a deadline |
| `deadline` | `std.chrono.time.Instant` | the instant wait_any times the child out |
| `timeout` | `std.chrono.duration.Duration` | the bound the deadline came from |
| `watch` | `std.process.exec.ExitWatch` | the child's end watched on the queue wait_any blocks on, while it waits |

## Functions

### failure

```mach
pub fun failure(identity: str, cause: Cause) Error
```

the refusal `cause`, named by `identity`

### refusal

```mach
pub fun refusal(a: *std.allocator.Allocator, k: mach.base.diagnostic.kind.Kind, verb: str, e: Error, cwd: str) mach.base.fail.Fail
```

the machine's refusal `e` to `verb` the child, an environment failure under `k`
naming the child and, when `cwd` is given, the directory it runs in; an
allocation refusal is internal

### refusal_of

```mach
pub fun refusal_of(a: *std.allocator.Allocator, k: mach.base.diagnostic.kind.Kind, op: mach.base.fail.Op, e: Error) mach.base.fail.Fail
```

the machine's refusal `e` of `op`, which names the child as its caller knows it
(a runner, a build step); an allocation refusal is internal

### reason

```mach
pub fun reason(e: Error) str
```

what refused in `e`, static, for a line that names the child itself (a test that could not be
launched); a failure goes through `refusal`

### unable

```mach
pub fun unable(identity: str) opt[Error]
```

none: this host starts processes, so nothing is refused before a spawn is tried

### resolve

```mach
pub fun resolve(a: *std.allocator.Allocator, name: str) res[str, Error]
```

the program `name` names on PATH, as a path a spawn takes. the current directory is never searched

| Parameter | |
| :--- | :--- |
| **returns** | the owned path, released with str_free, or the refusal naming `name` |

### init

```mach
pub fun init(p: *OwnedSubprocess)
```

make `p` a fresh owner with nothing spawned

### bound

```mach
pub fun bound(p: *OwnedSubprocess, timeout: std.chrono.duration.Duration) err[Error]
```

give `p` a deadline `timeout` from now, which wait_any enforces

| Parameter | |
| :--- | :--- |
| **returns** | nothing, or the refusal when the timeout is not positive, the clock fails, or the owner is done |

### expired

```mach
pub fun expired(p: *OwnedSubprocess) bool
```

whether the child was terminated for outliving its deadline

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, p: *OwnedSubprocess)
```

release what `p` owns: its pathname, and its capture file and identity. a
second call releases nothing. it does not reap a running child

### spawn

```mach
pub fun spawn(a: *std.allocator.Allocator, p: *OwnedSubprocess, pathname: str, argv: **u8, envp: std.system.os.Environment,
    options: SpawnOptions) err[Error]
```

start a child under `p`, which must be fresh from init: an owner spawns at
most once, even when the spawn fails

the pathname, argv and envp are copied, so the caller's buffers may change
as soon as this returns. the owner keeps the pathname to name the child in
its errors. on failure the owner is in STATE_SPAWN_FAILURE and owns nothing.

| Parameter | |
| :--- | :--- |
| `a` | allocator for the owner's copies, which dnit releases |
| `p` | the owner, from init |
| `pathname` | path to the executable |
| `argv` | null-terminated argument array |
| `envp` | the child's environment, given entries or this process's inherited |
| `options` | directory, stdin, grouping and capture (see SpawnOptions) |
| **returns** | nothing, or the refusal named by the pathname |

### spawn_shell

```mach
pub fun spawn_shell(a: *std.allocator.Allocator, p: *OwnedSubprocess, command: str, operands: **u8, envp: std.system.os.Environment, cwd: str) err[Error]
```

start the host shell under `p`, which must be fresh from init, on `command`, shell text, with
each of `operands` appended as one literal word quoted in that shell's grammar: `/bin/sh -c`
on posix and `%ComSpec% /s /c` on windows, the interpreter std's shell spawn names. this is
git's `sh -c '<command> "$@"' <command> <operands>`, so a command may carry its own quoted
words and arguments. the child inherits this process's standard streams and group

| Parameter | |
| :--- | :--- |
| `a` | allocator for the owner's copy of the line, which dnit releases |
| `p` | the owner, from init |
| `command` | shell text, borrowed |
| `operands` | nil-terminated words, each passed through verbatim |
| `envp` | the child's environment, given entries or this process's inherited |
| `cwd` | working directory for the child, or nil to inherit |
| **returns** | nothing, or the refusal named by the command |

### spawn_native

```mach
pub fun spawn_native(a: *std.allocator.Allocator, p: *OwnedSubprocess, pathname: str, argv: **u8, envp: std.system.os.NativeEnvironment,
    options: SpawnOptions) err[Error]
```

spawn with the child's environment in native units, so an inherited variable
with no UTF-8 spelling reaches it unit for unit. the pathname, argv and
working directory are UTF-8 as spawn takes them, converted once; the
environment is read only during the call. everything else is as spawn

| Parameter | |
| :--- | :--- |
| `envp` | the child's environment, given native entries or this process's inherited |

### running

```mach
pub fun running(p: *OwnedSubprocess) bool
```

whether `p` holds a child that has not ended, which a cancel or a timeout can stop

### wait

```mach
pub fun wait(a: *std.allocator.Allocator, p: *OwnedSubprocess) res[SubprocessTerminal, Error]
```

block until the running child of `p` ends, and reap it

| Parameter | |
| :--- | :--- |
| **returns** | how the child ended, or the refusal when no child is running |

### wait_any

```mach
pub fun wait_any(a: *std.allocator.Allocator, owners: *OwnedSubprocess, count: u32, interruptible: bool) res[*OwnedSubprocess, Error]
```

supervise `count` owners until one of them reaches its terminal, and return
that one reaped

the wait blocks, with no polling, until a running owner's child ends, an
ending event arrives while the process holds the interrupt (mach.host.interrupt,
whose queue the wait blocks on then), the nearest deadline passes, or a
capture is due its check. each pass looks at the interrupt, then every running
owner: a taken interrupt cancels the first running owner where the caller asked
for that, an owner past its own deadline is timed out, and one whose capture
outgrew its limit is cancelled, each with GRACE to stop.

| Parameter | |
| :--- | :--- |
| `owners` | array of `count` owners, some of which may not be running |
| `interruptible` | an ending event cancels the owners, where a caller that passes the event on to its child leaves them running |
| **returns** | the owner that reached its terminal, or the refusal when none is running |

### finish_capture

```mach
pub fun finish_capture(a: *std.allocator.Allocator, p: *OwnedSubprocess, retain: bool) res[CaptureIoResult, Error]
```

read the capture of a finished child back and close it, once

| Parameter | |
| :--- | :--- |
| `retain` | keep the captured bytes for capture_bytes, else only count them |
| **returns** | what happened to the capture, or the refusal while the child runs or after capture_dnit |

### abandon_capture

```mach
pub fun abandon_capture(p: *OwnedSubprocess)
```

close the capture without reading it back, marking it failed

### capture_bytes

```mach
pub fun capture_bytes(p: *OwnedSubprocess, len: *usize) *u8
```

the captured bytes retained by finish_capture, borrowed from `p`

| Parameter | |
| :--- | :--- |
| `len` | receives the byte count, 0 when nothing is retained |
| **returns** | the bytes, or nil when nothing is retained |

### capture_dnit

```mach
pub fun capture_dnit(a: *std.allocator.Allocator, p: *OwnedSubprocess) err[Error]
```

free the captured bytes and the capture identity of a finished capture, once

### timeout

```mach
pub fun timeout(a: *std.allocator.Allocator, p: *OwnedSubprocess, grace: std.chrono.duration.Duration) res[SubprocessTerminal, Error]
```

terminate the running child for outliving its deadline and reap it

the child is asked to stop, its whole group when it has one, and given
`grace` to end before it is killed. a grouped child's group gets the whole
grace even when the child ends sooner, and what is left of it then is
killed as a group.

| Parameter | |
| :--- | :--- |
| `grace` | how long the child has to stop, rounded up to a millisecond |
| **returns** | how the child ended, or the refusal. a refused termination keeps the child running and owned, so the request can be retried |

### cancel

```mach
pub fun cancel(a: *std.allocator.Allocator, p: *OwnedSubprocess, grace: std.chrono.duration.Duration) res[SubprocessTerminal, Error]
```

terminate the running child as cancelled and reap it, as timeout does

