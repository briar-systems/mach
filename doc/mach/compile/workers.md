[mach](../README.md) / [compile](README.md) / **workers**

# mach.compile.workers

the threads a codegen pass compiles on, where the host has threads to give. both members export
one crew, and on a host with no threads no crew opens, so each caller takes the serial path it
already has for a host that refused it a thread

Source: [`src/compile/workers.mach`](../../../src/compile/workers.mach)

| Functions | |
| :--- | :--- |
| [`each`](#each) | run a task on each of `count` items, on a crew where more than one thread is asked for and one opens, else in order on the caller |

---

## Functions

### each

```mach
pub fun each(a: *std.allocator.Allocator, threads: u32, items: ptr, size: usize, count: u32, run: fun(ptr))
```

run a task on each of `count` items, on a crew where more than one thread is asked for and one opens, else in order
on the caller. every item is run, and what the tasks made is the caller's to read once this returns

| Parameter | |
| :--- | :--- |
| `a` | holds the crew |
| `threads` | the most threads to run on |
| `items` | the first item, the rest behind it. a task writes only its own |
| `size` | the bytes from one item to the next |
| `count` | how many items |
| `run` | the task, handed an item |

## Forwards

| Name | Kind | From | |
| :--- | :--- | :--- | :--- |
| `Crew` | `rec` | [`mach.compile.workers.pooled.Crew`](workers/pooled.md#crew) or [`mach.compile.workers.absent.Crew`](workers/absent.md#crew) | the pool, its storage and the channel of finished indices, all drawn from `a` |
| `open` | `fun` | [`mach.compile.workers.pooled.open`](workers/pooled.md#open) or [`mach.compile.workers.absent.open`](workers/absent.md#open) | a crew of `n` threads for at most `units` tasks, its queue holding `queued` waiting tasks, or false when one cannot be had (storage, or a thread the host refused), the crew then holding nothing |
| `submit` | `fun` | [`mach.compile.workers.pooled.submit`](workers/pooled.md#submit) or [`mach.compile.workers.absent.submit`](workers/absent.md#submit) | `run(ctx)` handed to a thread as task `index`, below `units`, which no other open task holds |
| `finished` | `fun` | [`mach.compile.workers.pooled.finished`](workers/pooled.md#finished) or [`mach.compile.workers.absent.finished`](workers/absent.md#finished) | the index of the next task to finish, waiting for one; none once the channel is closed |
| `finished_now` | `fun` | [`mach.compile.workers.pooled.finished_now`](workers/pooled.md#finished_now) or [`mach.compile.workers.absent.finished_now`](workers/absent.md#finished_now) | the index of a task that finished and was not yet taken, none when there is none now |
| `close` | `fun` | [`mach.compile.workers.pooled.close`](workers/pooled.md#close) or [`mach.compile.workers.absent.close`](workers/absent.md#close) | no task starts after this: those still queued are dropped unrun, and it returns once every task a thread took has finished and every thread has joined |
| `dnit` | `fun` | [`mach.compile.workers.pooled.dnit`](workers/pooled.md#dnit) or [`mach.compile.workers.absent.dnit`](workers/absent.md#dnit) | give back a crew once every finished index was taken, closing one still open first, since its threads read the storage given back here |

