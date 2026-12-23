[mach](../../README.md) / [host](../README.md) / [subprocess](README.md) / **absent**

# mach.host.subprocess.absent

the supervisor of a host that starts no process. an owner here never holds a child: its one
spawn is refused, it is never running, and everything that needs a running child refuses with
the same cause, so the diagnostic a command ends with names what the host cannot do

Source: [`src/host/subprocess/absent.mach`](../../../../src/host/subprocess/absent.mach)

Uses types from [`mach.base.diagnostic.kind`](../../base/diagnostic/kind.md), [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Error`](#error) | `rec` | the one refusal of this member, named with the pathname the caller gave |
| [`OwnedSubprocess`](#ownedsubprocess) | `rec` | the owner of a child that is never started |

| Functions | |
| :--- | :--- |
| [`refusal`](#refusal) | the machine's refusal `e` to `verb` the child, an environment failure under `k` naming the child and, when `cwd` is given, the directory it would have run in |
| [`refusal_of`](#refusal_of) | the machine's refusal `e` of `op`, which names the child as its caller knows it |
| [`reason`](#reason) | what refused in `e`, static, for a line that names the child itself |
| [`unable`](#unable) | the refusal every spawn here meets, named by `identity`, so a command that would start a process can say so before it does the work that leads up to one |
| [`init`](#init) | make `p` a fresh owner with nothing spawned |
| [`bound`](#bound) | record the bound a child would have run under |
| [`expired`](#expired) | false: no child ran to outlive its bound |
| [`dnit`](#dnit) | nothing to release: an owner here holds only borrowed text |
| [`spawn`](#spawn) | refuse the spawn: the host starts no process |
| [`spawn_shell`](#spawn_shell) | refuse the spawn: the host starts no process |
| [`spawn_native`](#spawn_native) | refuse the spawn: the host starts no process |
| [`running`](#running) | false: no owner here ever holds a child |
| [`wait`](#wait) | refuse the wait: no child is ever running |
| [`wait_any`](#wait_any) | refuse the wait: no owner holds a running child |
| [`finish_capture`](#finish_capture) | refuse the read back: no child wrote a capture |
| [`abandon_capture`](#abandon_capture) | nothing to close: no capture was opened |
| [`capture_take`](#capture_take) | empty: no child wrote a capture |
| [`timeout`](#timeout) | refuse the termination: no child is ever running |
| [`cancel`](#cancel) | refuse the termination: no child is ever running |

---

## Types

### Error

```mach
pub rec Error {
    identity: str;
}
```

the one refusal of this member, named with the pathname the caller gave

| Field | Type | |
| :--- | :--- | :--- |
| `identity` | `str` | the pathname of the child that was not started, borrowed from the caller |

### OwnedSubprocess

```mach
pub rec OwnedSubprocess {
    terminal: SubprocessTerminal;
    pathname: str;
    timeout:  std.chrono.duration.Duration;
}
```

the owner of a child that is never started

| Field | Type | |
| :--- | :--- | :--- |
| `terminal` | `SubprocessTerminal` | STATE_UNSTARTED, then STATE_SPAWN_FAILURE once its spawn was refused |
| `pathname` | `str` | the pathname its spawn was given, naming its refusals, borrowed from the caller |
| `timeout` | `std.chrono.duration.Duration` | the bound `bound` was given |

## Functions

### refusal

```mach
pub fun refusal(a: *std.allocator.Allocator, k: mach.base.diagnostic.kind.Kind, verb: str, e: Error, cwd: str) mach.base.fail.Fail
```

the machine's refusal `e` to `verb` the child, an environment failure under `k` naming the child
and, when `cwd` is given, the directory it would have run in

### refusal_of

```mach
pub fun refusal_of(a: *std.allocator.Allocator, k: mach.base.diagnostic.kind.Kind, op: mach.base.fail.Op, e: Error) mach.base.fail.Fail
```

the machine's refusal `e` of `op`, which names the child as its caller knows it

### reason

```mach
pub fun reason(e: Error) str
```

what refused in `e`, static, for a line that names the child itself

### unable

```mach
pub fun unable(identity: str) opt[Error]
```

the refusal every spawn here meets, named by `identity`, so a command that would start a
process can say so before it does the work that leads up to one

### init

```mach
pub fun init(p: *OwnedSubprocess)
```

make `p` a fresh owner with nothing spawned

### bound

```mach
pub fun bound(p: *OwnedSubprocess, timeout: std.chrono.duration.Duration) err[Error]
```

record the bound a child would have run under

### expired

```mach
pub fun expired(p: *OwnedSubprocess) bool
```

false: no child ran to outlive its bound

### dnit

```mach
pub fun dnit(a: *std.allocator.Allocator, p: *OwnedSubprocess)
```

nothing to release: an owner here holds only borrowed text

### spawn

```mach
pub fun spawn(a: *std.allocator.Allocator, p: *OwnedSubprocess, pathname: str, argv: **u8, envp: std.system.os.Environment,
    options: SpawnOptions) err[Error]
```

refuse the spawn: the host starts no process

### spawn_shell

```mach
pub fun spawn_shell(a: *std.allocator.Allocator, p: *OwnedSubprocess, command: str, operands: **u8, envp: std.system.os.Environment, cwd: str) err[Error]
```

refuse the spawn: the host starts no process

### spawn_native

```mach
pub fun spawn_native(a: *std.allocator.Allocator, p: *OwnedSubprocess, pathname: str, argv: **u8, envp: std.system.os.NativeEnvironment,
    options: SpawnOptions) err[Error]
```

refuse the spawn: the host starts no process

### running

```mach
pub fun running(p: *OwnedSubprocess) bool
```

false: no owner here ever holds a child

### wait

```mach
pub fun wait(a: *std.allocator.Allocator, p: *OwnedSubprocess) res[SubprocessTerminal, Error]
```

refuse the wait: no child is ever running

### wait_any

```mach
pub fun wait_any(a: *std.allocator.Allocator, owners: *OwnedSubprocess, count: u32, interruptible: bool) res[*OwnedSubprocess, Error]
```

refuse the wait: no owner holds a running child

### finish_capture

```mach
pub fun finish_capture(a: *std.allocator.Allocator, p: *OwnedSubprocess, retain: bool) res[CaptureIoResult, Error]
```

refuse the read back: no child wrote a capture

### abandon_capture

```mach
pub fun abandon_capture(p: *OwnedSubprocess)
```

nothing to close: no capture was opened

### capture_take

```mach
pub fun capture_take(p: *OwnedSubprocess) Vector[u8]
```

empty: no child wrote a capture

### timeout

```mach
pub fun timeout(a: *std.allocator.Allocator, p: *OwnedSubprocess, grace: std.chrono.duration.Duration) res[SubprocessTerminal, Error]
```

refuse the termination: no child is ever running

### cancel

```mach
pub fun cancel(a: *std.allocator.Allocator, p: *OwnedSubprocess, grace: std.chrono.duration.Duration) res[SubprocessTerminal, Error]
```

refuse the termination: no child is ever running

