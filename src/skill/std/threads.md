# std threads, sync, atomics, channels

## Where threads exist

A static linux executable, macOS and Windows get threads from std and the system. On linux, a dynamic executable, a shared library or anything linking a C library must link a host-thread backend package (depend on one and import a module of it, exactly one per link), or `spawn` returns `unsupported`. That covers the threads `std.log`, `std.io.runtime` and `std.sync.worker_pool` start.

## Threads

| Call (`std.sync.thread`) | Entry |
|---|---|
| `thread.spawn(f, ?t)` | `fun()` |
| `thread.spawn_with(f, arg, ?t)` | `fun(*u8)`, `arg` borrowed until `f` returns |
| `thread.spawn_owned(f, arg, destroy, ?t)` | `destroy(arg)` runs once after `f`, or before a refused spawn returns |
| `spawn_config`, `spawn_with_config`, `spawn_owned_with_config` | also a `thread.Config` set by `config_default(?c)`: stack reserve and commit, `name` (15 bytes), `priority` (`normal`, `background`) |
| `thread.join(?t)`, `thread.detach(?t)`, `thread.is_done(?t)` | finish the handle |

All spawns, `join` and `detach` give `thread.Operation` = `err[ThreadError]`: `invalid`, `exhausted`, `unsupported`, `native: io_error.Error`. The default stack is 2 MiB. Pinning: `thread.allowed_cpus`, `pin_current_to(cpu)`, `set_current_affinity` (none on darwin).

## Sync primitives

All live in caller storage and allocate nothing. None is fair, every wait may wake spuriously.

| Need | Calls | Rules |
|---|---|---|
| lock | `mutex.make()`, `lock`, `unlock`, `try_lock` | a `Mutex` is a `u32`, zeroed is unlocked. Not recursive |
| atomics | `atomic.load`, `store`, `fetch_add`, `fetch_sub`, `exchange`, `cas(p, ?expected, desired)` on `*i64` | all sequentially consistent. A failed `cas` writes the current value to `expected`. `_word` forms take `*usize`, `_u32` forms `*u32`. `fence`, `spin_hint` |
| one-time init | `once.make()`, `once.run(?o, ctx, init)` with `fun(ptr) err[i64]` | a failure is sticky, recursion deadlocks |
| condition | `condition.make()`, `wait(?c, ?m)`, `wait_until(?c, ?m, deadline)`, `signal`, `broadcast` | hold the mutex and wait in a loop on the predicate |
| counting | `semaphore.make(?s, initial, limit)`, `wait`, `try_wait`, `release` | `release` past `limit` returns `overflow` |

## Channels

`std.sync.channel` is a bounded queue for any number of senders and receivers over your `[N]T` storage.

| Call | Gives |
|---|---|
| `channel.make[T](?ch, ?storage[0], cap)` | `channel.Operation` |
| `send`, `try_send`, `send_until`, `send_scoped(?ch, ?scope, v)` | `channel.Status[T]`: `sent`, `full`, `closed`, `timed_out`, `cancelled`, `invalid`. You keep the value unless `sent` |
| `receive`, `try_receive`, `receive_until`, `receive_scoped` | `received: T`, `empty`, `closed`, `timed_out`, `cancelled`, `invalid` |
| `channel.close[T](?ch)` | wakes everyone. Queued values are still received before `closed` |
| `close_abort`, `remove` | take queued values back |
| `channel.dnit[T](?ch)` | only once closed, drained and with no callers inside |

Deadlines are `time.Instant`.

```mach
use std.print;
use std.runtime;
use std.sync.atomic;
use std.sync.channel;
use std.sync.channel.Channel;
use std.sync.mutex;
use std.sync.mutex.Mutex;
use std.sync.thread;

rec Shared {
    queue: Channel[i64];
    lock:  Mutex;
    total: i64;
    hits:  i64;
}

fun work(arg: *u8) {
    val s: *Shared = arg::*Shared;
    for {
        val got: channel.Status[i64] = channel.receive[i64](?s.queue);
        if (!sel got.received) { brk; }
        mutex.lock(?s.lock);
        s.total = s.total + got.received;
        mutex.unlock(?s.lock);
        atomic.fetch_add(?s.hits, 1);
    }
}

#[symbol("main")]
fun main(argc: i64, argv: **u8) i64 {
    var slots:  [8]i64;
    var shared: Shared;
    shared.lock  = mutex.make();
    shared.total = 0;
    shared.hits  = 0;
    val made: channel.Operation = channel.make[i64](?shared.queue, ?slots[0], 8);
    if (sel made.err) { ret 1; }

    var t1: thread.Thread;
    var t2: thread.Thread;
    val s1: thread.Operation = thread.spawn_with(work, (?shared)::*u8, ?t1);
    # wrong: val s1: thread.Operation = thread.spawn_with(work, ?shared, ?t1);   -> type.mismatch
    if (sel s1.err) { ret 2; }
    val s2: thread.Operation = thread.spawn_with(work, (?shared)::*u8, ?t2);
    if (sel s2.err) { ret 3; }

    var i: i64 = 0;
    for (i < 100) {
        val put: channel.Status[i64] = channel.send[i64](?shared.queue, i);
        if (!sel put.sent) { brk; }
        i = i + 1;
    }
    channel.close[i64](?shared.queue);
    thread.join(?t1);
    thread.join(?t2);
    channel.dnit[i64](?shared.queue);
    print.printlnf("total {} hits {}", shared.total, atomic.load(?shared.hits));
    # prints: total 4950 hits 100
    ret 0;
}
```

## Thread pool

`worker_pool.make(?pool, ?tasks[0], qcap, ?threads[0], ?workers[0], n)` over your arrays of `Task`, `thread.Thread` and `Worker`. A `Task{context, fn_run}` runs `fun(ptr) bool`, false counting as failed. `submit`, `try_submit`, `submit_until` and `submit_scoped(?pool, ?scope, task)` return a `worker_pool.Status` (`accepted`, `queue_full`, `pool_closed`, ...). `shutdown_drain(?pool)` or `shutdown_abort`, then `dnit`. A task must not join its own pool.

## Cancellation

`std.sync.cancel` is a tree of caller-owned scopes with optional deadlines: `make_root(?scope, opt[time.Instant].none{})`, `make_child(?child, ?parent, deadline)` (inherits the earliest ancestor deadline), `cancel(?scope)` (the whole subtree), `reason(?scope)` (`active`, `cancelled`, `timed_out`, ...), `wait`, `attach(?scope, ?registration, callback, ctx)` after `registration_make(?registration)`. Destroy with `dnit`, which answers `busy` while used, or `dnit_wait`. `send_scoped`, `receive_scoped`, `submit_scoped` and `exec.wait_within` accept a scope.
