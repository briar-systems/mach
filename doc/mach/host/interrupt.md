[mach](../README.md) / [host](README.md) / **interrupt**

# mach.host.interrupt

the process's interrupt, where the host can deliver one. both members export one surface: the
signals or console events caught while a command holds something it must release, and on a
host that delivers no such event an interrupt that is never taken

Source: [`src/host/interrupt.mach`](../../../src/host/interrupt.mach)

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `queue` | `fun` | [`mach.host.interrupt.events.queue`](interrupt/events.md#queue) | the wait queue a caught event wakes, which only a host with events has |
| `hold` | `fun` | [`mach.host.interrupt.events.hold`](interrupt/events.md#hold) or [`mach.host.interrupt.absent.hold`](interrupt/absent.md#hold) | catch the ending events from here until the matching `release` |
| `release` | `fun` | [`mach.host.interrupt.events.release`](interrupt/events.md#release) or [`mach.host.interrupt.absent.release`](interrupt/absent.md#release) | end one hold; the last restores the default handling, and an event caught before it stays taken |
| `taken` | `fun` | [`mach.host.interrupt.events.taken`](interrupt/events.md#taken) or [`mach.host.interrupt.absent.taken`](interrupt/absent.md#taken) | whether an ending event has been caught, now or earlier in the process |
| `watch_resize` | `fun` | [`mach.host.interrupt.events.watch_resize`](interrupt/events.md#watch_resize) or [`mach.host.interrupt.absent.watch_resize`](interrupt/absent.md#watch_resize) | deliver terminal resizes too until the last release, which `woken` reports and which end nothing |
| `waitable` | `fun` | [`mach.host.interrupt.events.waitable`](interrupt/events.md#waitable) or [`mach.host.interrupt.absent.waitable`](interrupt/absent.md#waitable) | what a wait can watch beside its own objects to end on a caught event or a resize; after it ends a wait, `woken` takes what woke it |
| `woken` | `fun` | [`mach.host.interrupt.events.woken`](interrupt/events.md#woken) or [`mach.host.interrupt.absent.woken`](interrupt/absent.md#woken) | take what woke a wait on the waitable, so it is not ready again for the same event |
| `name` | `fun` | [`mach.host.interrupt.events.name`](interrupt/events.md#name) or [`mach.host.interrupt.absent.name`](interrupt/absent.md#name) | the name of the event taken, none while none was: the signal on linux and darwin, the console or service event on windows |
| `status` | `fun` | [`mach.host.interrupt.events.status`](interrupt/events.md#status) or [`mach.host.interrupt.absent.status`](interrupt/absent.md#status) | the exit status of a process ended by the event taken, none while none was: 128 plus the signal's number, as a shell reports a process the signal ended, and the console's own status on windows |

