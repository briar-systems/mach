[mach](../README.md) / [lsp](README.md) / **sideband**

# mach.lsp.sideband

what the worker tells the supervisor about its own work (#284)

The request deadline exists to end a worker stuck in code that cannot be
interrupted. From outside, a worker loading a project, or holding a request
for a build (#251), looks exactly like one that is stuck: a request is
outstanding and nothing comes back. Only the worker knows the difference, so
it says so, on the stream it already writes, as notifications in a private
namespace. The supervisor consumes every one of them. A client never sees
them, which is why their shape is free to change in any release.

  $/mach/next     {}                          the worker took up its next message
  $/mach/loading  {"loading": bool}           a project load started or ended
  $/mach/held     {"id": \<id>, "held": bool}  a request was held or resumed

The deadline bounds one message's handling while a request waits, so a
request queued behind other work is not charged for it, and a message stuck
in compiler code is still caught once a request waits behind it.

A load is not bounded by the deadline. mach's front end reports no progress
while it analyses, so nothing outside it can tell a long load from a stuck
one, and ending a load that was about to finish is the worse mistake: the
replacement reloads under the same deadline and is ended too.

Source: [`src/lsp/sideband.mach`](../../../src/lsp/sideband.mach)

| Functions | |
| :--- | :--- |
| [`owns`](#owns) | whether a method belongs to the sideband |
| [`next`](#next) | tell the supervisor the worker took up its next piece of work |
| [`loading`](#loading) | tell the supervisor a project load started or ended |
| [`held`](#held) | tell the supervisor a request was held for a build, or resumed from one |

| Constants | |
| :--- | :--- |
| [`NEXT`](#constants), [`LOADING`](#constants), [`HELD`](#constants) | |
| [`PREFIX`](#constants) | the prefix every sideband method starts with |

---

## Functions

### owns

```mach
pub fun owns(method: str) bool
```

whether a method belongs to the sideband

### next

```mach
pub fun next(alloc: *Allocator)
```

tell the supervisor the worker took up its next piece of work

### loading

```mach
pub fun loading(alloc: *Allocator, on: bool)
```

tell the supervisor a project load started or ended

### held

```mach
pub fun held(alloc: *Allocator, id: str, on: bool)
```

tell the supervisor a request was held for a build, or resumed from one

| Parameter | |
| :--- | :--- |
| `id` | the request's id token as it appeared on the wire |
| `on` | true when held, false when resumed |

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `NEXT` | `str` | `"$/mach/next"` |  |
| `LOADING` | `str` | `"$/mach/loading"` |  |
| `HELD` | `str` | `"$/mach/held"` |  |
| `PREFIX` | `str` | `"$/mach/"` | the prefix every sideband method starts with |

