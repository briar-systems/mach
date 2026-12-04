[mach](../README.md) / [lsp](README.md) / **progress**

# mach.lsp.progress

telling the person that analysis is running

A cold project load is seconds during which the server answers nothing and
says nothing. From the outside that is indistinguishable from a server that
has hung, and the request deadline does not bound a load (`sideband`), so a
progress report is what tells the person it is working.

Only the cold load reports. A revalidation is a few hundred milliseconds, and
a spinner that appears and vanishes on every keystroke is worse than none: it
trains the reader to ignore the one that matters.

The token is created and used without waiting for the client's answer.
`window/workDoneProgress/create` is a request, and the thread that would wait
for its response is the thread that reads responses, so waiting is not
available here. A client that refuses the token ignores the reports that
follow, which is the same outcome as not sending them - so the cost of not
waiting is nothing, while the cost of waiting would be the deadlock.

Source: [`src/lsp/progress.mach`](../../../src/lsp/progress.mach)

| Functions | |
| :--- | :--- |
| [`configure`](#configure) | record what the client advertised at `initialize` |
| [`active`](#active) | whether reports will be sent |
| [`start`](#start) | open a progress report, returning its owned token, or nil when none was sent |
| [`finish`](#finish) | close a progress report and release its token |

---

## Functions

### configure

```mach
pub fun configure(supported: bool)
```

record what the client advertised at `initialize`

| Parameter | |
| :--- | :--- |
| `supported` | the value of `capabilities.window.workDoneProgress` |

### active

```mach
pub fun active() bool
```

whether reports will be sent

### start

```mach
pub fun start(alloc: *Allocator, title: str) str
```

open a progress report, returning its owned token, or nil when none was sent

The caller owns the token and must pass it back to `finish`; a nil token is a
report that was never opened and `finish` accepts it, so a caller does not
have to test whether progress is on.

| Parameter | |
| :--- | :--- |
| `alloc` | allocator for the token |
| `title` | what the person is told is happening |
| **returns** | the owned token, or nil |

### finish

```mach
pub fun finish(alloc: *Allocator, token: str, note: str)
```

close a progress report and release its token

A nil token is a report that was never opened, which is the normal case when
the client does not support progress.

| Parameter | |
| :--- | :--- |
| `alloc` | allocator the token came from |
| `token` | the token from `start`, consumed |
| `note` | a closing message, or nil |

