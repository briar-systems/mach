[mach](../README.md) / [lsp](README.md) / **jobs**

# mach.lsp.jobs

a single-consumer job queue handing message bodies to an analysis thread

the protocol loop must keep reading while the compiler works. a cold project
analysis takes seconds, and running it on the reading thread means the server
cannot see a cancellation, a newer edit, or a shutdown until it finishes -
which is how an editor concludes the server is dead and restarts it, only to
pay the same cost again.

so the reading thread owns stdin and this queue, and one worker thread owns
everything the compiler touches: the sessions, the snapshots, the document
registry, and the feature handlers. exactly one thread ever reaches compiler
state, so nothing there needs locking. the queue is the only shared structure
and the only thing a lock protects.

the worker blocks on a futex rather than polling, so an idle server costs no
CPU: `seq` advances on every push and on stop, and a waiter that saw the old
value sleeps until someone bumps it.

Source: [`src/lsp/jobs.mach`](../../../src/lsp/jobs.mach)

| Type | | |
| :--- | :--- | :--- |
| [`JobFn`](#jobfn) | `def` | what the worker does with one dequeued body |
| [`SignalFn`](#signalfn) | `def` | what the worker does when something other than a client message wakes it |
| [`Queue`](#queue) | `rec` | the queue and the worker thread draining it |
| [`Cancels`](#cancels) | `rec` | ids of requests the client has withdrawn |
| [`OwedFn`](#owedfn) | `def` | whether the worker still owes an answer, past the job that brought it, to the request with this id |

| Functions | |
| :--- | :--- |
| [`init`](#init) | construct an empty queue over `alloc` |
| [`start`](#start) | spawn the worker thread draining `q` into `f` |
| [`push`](#push) | copy `body` onto the queue and wake the worker |
| [`signal`](#signal) | ask the worker to run its signal callback once |
| [`close`](#close) | refuse further pushes and wake the worker so it drains and exits |
| [`join`](#join) | close the queue and wait for the worker to finish the jobs already queued |
| [`dnit`](#dnit) | release the ring and any body still queued |
| [`depth`](#depth) | how many messages are waiting |
| [`accepted`](#accepted) | the number of the newest job the queue has accepted, 0 before the first |
| [`taken`](#taken) | the number of the job the worker took last, 0 before the first |
| [`cancels_init`](#cancels_init) | make `c` an empty set over `alloc`, which must outlive it |
| [`cancels_dnit`](#cancels_dnit) | release every record and the set's storage |
| [`cancel_add`](#cancel_add) | remember that `id_token` has been withdrawn |
| [`cancel_has`](#cancel_has) | whether `id_token` was cancelled, leaving the record for `cancel_take` |
| [`cancel_take`](#cancel_take) | whether `id_token` was cancelled, removing the record if so |
| [`cancels_retire`](#cancels_retire) | drop every record whose request is over: each job it could name is done, and its request is not kept for later |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TAKE_JOB` | `u8` | `0` | what `pop_blocking` handed back |
| `TAKE_SIGNAL` | `u8` | `1` | a signal and no job |
| `TAKE_CLOSED` | `u8` | `2` | the queue is closed and empty |

## Types

### JobFn

```mach
pub def JobFn: fun(ptr, str, usize)
```

what the worker does with one dequeued body

ctx is the opaque pointer handed to `start`, and body is owned by the callback
for the duration of the call and released by the queue afterwards.

### SignalFn

```mach
pub def SignalFn: fun(ptr)
```

what the worker does when something other than a client message wakes it

The analysis thread has exactly one wait point, so work that completes off it
- a project rebuild finishing on the build worker - has to arrive here or not
at all. A signal carries no payload: it says only that the analysis thread
should look at state it already owns.

### Queue

```mach
pub rec Queue {
    alloc:  *Allocator;
    lock:   std.sync.mutex.Mutex;
    jobs:   *Job;
    cap:    usize;
    head:   usize;
    count:  usize;
    taken:  u64;
    seq:    u32;
    closed: bool;
    woken:  bool;
    th:     std.sync.thread.Thread;
    live:   bool;
}
```

the queue and the worker thread draining it

`lock` guards `jobs`, `head`, `count`, `taken`, and `closed`. `seq` is the futex word
the worker sleeps on and is written under the lock but read without it, so a
waiter can compare against a value it sampled before locking.

| Field | Type | |
| :--- | :--- | :--- |
| `alloc` | `*Allocator` | allocator backing the ring and every queued body |
| `lock` | `std.sync.mutex.Mutex` | guards the ring and `closed` |
| `jobs` | `*Job` | ring of `cap` slots |
| `cap` | `usize` | ring length |
| `head` | `usize` | index of the next job to pop |
| `count` | `usize` | queued jobs |
| `taken` | `u64` | jobs handed to the worker since `init`. jobs are numbered from 1 in push order, so this is also the number of the job the worker took last |
| `seq` | `u32` | futex word, advanced on every push, signal, and close |
| `closed` | `bool` | no further pushes are accepted and the worker should drain and exit |
| `woken` | `bool` | a signal is pending, which collapses, since it carries no payload |
| `th` | `std.sync.thread.Thread` | the worker thread handle |
| `live` | `bool` | whether `th` was spawned and still needs joining |

### Cancels

```mach
pub rec Cancels {
    lock:    std.sync.mutex.Mutex;
    entries: Vector[Cancel];
    alloc:   *Allocator;
}
```

ids of requests the client has withdrawn

The reading thread records a cancellation the moment it arrives. The worker
consults this before starting queued work. That ordering is the entire point:
a cancellation handled in queue order would be dequeued after the request it
withdraws had already run, which is no cancellation at all.

Many cancellations cross the answer they are about, so many name a request
that is already done and no lookup will ever consume them. `cancels_retire`
drops those: a record outlives the jobs accepted before it only while its
request is held. That bounds the set by what the client sends during one job,
so it needs no cap, and records nobody wants never cost a live request its
cancellation.

Ids are stored as their wire token text, so a string id and the number that
spells the same digits stay distinct. The set is small and short-lived, so a
linear scan is the right structure.

| Field | Type | |
| :--- | :--- | :--- |
| `lock` | `std.sync.mutex.Mutex` | guards `entries` |
| `entries` | `Vector[Cancel]` | the withdrawals still on record, one per id, in no order |
| `alloc` | `*Allocator` | the allocator backing the ids |

### OwedFn

```mach
pub def OwedFn: fun(ptr, str) bool
```

whether the worker still owes an answer, past the job that brought it, to the request with this id

## Functions

### init

```mach
pub fun init(q: *Queue, alloc: *Allocator) bool
```

construct an empty queue over `alloc`

| Parameter | |
| :--- | :--- |
| `q` | queue to initialize |
| `alloc` | allocator backing the ring and queued bodies, which must outlive the queue |
| **returns** | true on success |

### start

```mach
pub fun start(q: *Queue, f: JobFn, sf: SignalFn, fx: ptr) bool
```

spawn the worker thread draining `q` into `f`

`f` runs on the worker for every pushed body, in push order, one at a time.

| Parameter | |
| :--- | :--- |
| `q` | the initialized queue |
| `f` | per-job callback |
| `sf` | per-signal callback, run when something off-thread asks for attention |
| `fx` | opaque context handed to `f` and `sf` |
| **returns** | true when the thread started |

### push

```mach
pub fun push(q: *Queue, body: str, len: usize) bool
```

copy `body` onto the queue and wake the worker

The body is copied because the caller's frame owns the transport buffer and
reuses it for the next frame.

| Parameter | |
| :--- | :--- |
| `q` | the queue |
| `body` | nul-terminated message body |
| `len` | body length in bytes |
| **returns** | true when queued, false when closed or out of memory |

### signal

```mach
pub fun signal(q: *Queue)
```

ask the worker to run its signal callback once

Safe from any thread and from a thread that owns no allocator: a signal takes
no memory and collapses with any other still pending, so a producer that
finishes twice before the worker looks costs one callback, not two.

| Parameter | |
| :--- | :--- |
| `q` | the queue |

### close

```mach
pub fun close(q: *Queue)
```

refuse further pushes and wake the worker so it drains and exits

| Parameter | |
| :--- | :--- |
| `q` | the queue |

### join

```mach
pub fun join(q: *Queue)
```

close the queue and wait for the worker to finish the jobs already queued

Every accepted message is handled before this returns, so a shutdown does not
strand a reply the client is waiting for.

| Parameter | |
| :--- | :--- |
| `q` | the queue |

### dnit

```mach
pub fun dnit(q: *Queue)
```

release the ring and any body still queued

| Parameter | |
| :--- | :--- |
| `q` | the queue |

### depth

```mach
pub fun depth(q: *Queue) usize
```

how many messages are waiting

A sample, not a reservation: the worker may pop between the read and its use.

| Parameter | |
| :--- | :--- |
| `q` | the queue |
| **returns** | the queued message count |

### accepted

```mach
pub fun accepted(q: *Queue) u64
```

the number of the newest job the queue has accepted, 0 before the first

### taken

```mach
pub fun taken(q: *Queue) u64
```

the number of the job the worker took last, 0 before the first

### cancels_init

```mach
pub fun cancels_init(c: *Cancels, alloc: *Allocator)
```

make `c` an empty set over `alloc`, which must outlive it

### cancels_dnit

```mach
pub fun cancels_dnit(c: *Cancels)
```

release every record and the set's storage

### cancel_add

```mach
pub fun cancel_add(c: *Cancels, id_token: str, after: u64) bool
```

remember that `id_token` has been withdrawn

| Parameter | |
| :--- | :--- |
| `c` | the set |
| `id_token` | the request id as it appeared on the wire |
| `after` | the newest job accepted before the withdrawal, as `accepted` gives it |
| **returns** | true when recorded, false when out of memory |

### cancel_has

```mach
pub fun cancel_has(c: *Cancels, id_token: str) bool
```

whether `id_token` was cancelled, leaving the record for `cancel_take`

| Parameter | |
| :--- | :--- |
| `c` | the set |
| `id_token` | a request id as it appeared on the wire |
| **returns** | true when the id is withdrawn |

### cancel_take

```mach
pub fun cancel_take(c: *Cancels, id_token: str) bool
```

whether `id_token` was cancelled, removing the record if so

| Parameter | |
| :--- | :--- |
| `c` | the set |
| `id_token` | a request id as it appeared on the wire |
| **returns** | true when the id was withdrawn, which forgets it |

### cancels_retire

```mach
pub fun cancels_retire(c: *Cancels, done: u64, owed: OwedFn, fx: ptr)
```

drop every record whose request is over: each job it could name is done, and
its request is not kept for later. runs on the worker, which alone knows both

| Parameter | |
| :--- | :--- |
| `c` | the set |
| `done` | the newest job the worker has finished |
| `owed` | whether a request is kept for later |
| `fx` | opaque context handed to `owed` |

