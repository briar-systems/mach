[mach](../README.md) / [compile](README.md) / **wake**

# mach.compile.wake

the wait one thread ends for another, where the host has a second thread. both members export one
signal, and on a host with one thread nothing can end a wait, so it is refused where it would start

Source: [`src/compile/wake.mach`](../../../src/compile/wake.mach)

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `Wake` | `rec` | [`mach.compile.wake.threaded.Wake`](wake/threaded.md#wake) or [`mach.compile.wake.absent.Wake`](wake/absent.md#wake) |  |
| `make` | `fun` | [`mach.compile.wake.threaded.make`](wake/threaded.md#make) or [`mach.compile.wake.absent.make`](wake/absent.md#make) |  |
| `all` | `fun` | [`mach.compile.wake.threaded.all`](wake/threaded.md#all) or [`mach.compile.wake.absent.all`](wake/absent.md#all) | wake every thread waiting on `w` |
| `wait` | `fun` | [`mach.compile.wake.threaded.wait`](wake/threaded.md#wait) or [`mach.compile.wake.absent.wait`](wake/absent.md#wait) | wait under `lock`, which the caller holds, until another thread wakes `w` |

