[mach](../README.md) / [lsp](README.md) / **build**

# mach.lsp.build

a single-slot worker for work that must not run on the analysis thread

A project rebuild is seconds of compiler work. Run on the analysis thread it
stops the server answering anything - a hover, a completion, a cancellation,
the next keystroke - for its whole duration, which is the latency the person
actually feels. So the rebuild runs here instead, and the analysis thread
keeps serving the snapshot it already has until the new one is ready.

The ownership rule is the entire safety argument, so it is stated rather than
implied: `submit` transfers its input to this worker and the submitter must
not touch it again. `run` may read nothing but that input and must return a
freshly owned result, and `take` transfers that result back. Nothing else is
shared, so the worker needs no access to the workspace, the document store,
or the transport, and nothing it does can be observed half-finished.

One slot, not a queue. A second build of the same root would only be thrown
away by the first one's result, so the caller coalesces instead: finish, swap,
and schedule again only if the input advanced meanwhile.

Source: [`src/lsp/build.mach`](../../../src/lsp/build.mach)

| Type | | |
| :--- | :--- | :--- |
| [`RunFn`](#runfn) | `def` | the work itself, run on the worker thread |
| [`WakeFn`](#wakefn) | `def` | how the worker tells the analysis thread a result is waiting |
| [`Builder`](#builder) | `rec` | the worker thread and the one input/result slot it serves |

| Functions | |
| :--- | :--- |
| [`init`](#init) | construct an idle builder |
| [`start`](#start) | spawn the worker thread |
| [`submit`](#submit) | hand `input` to the worker, transferring ownership |
| [`take`](#take) | collect a finished result, transferring ownership back |
| [`wait`](#wait) | collect the result of the build in flight, waiting for it to finish |
| [`busy`](#busy) | whether a build is submitted, running, or finished but uncollected |
| [`close`](#close) | refuse further submissions and wake the worker so it exits |
| [`join`](#join) | close the builder and wait for a build already running to finish |
| [`dnit`](#dnit) | join the worker and report any uncollected result so the caller can free it |

---

## Types

### RunFn

```mach
pub def RunFn: fun(ptr) ptr
```

the work itself, run on the worker thread

Takes ownership of the submitted input and returns an owned result, or nil
when it could not produce one. It runs with no lock held and must reach no
state the analysis thread can also reach.

### WakeFn

```mach
pub def WakeFn: fun(ptr)
```

how the worker tells the analysis thread a result is waiting

Called on the worker thread with no lock held, so it must do nothing but
wake: the analysis thread is what actually looks at the result.

### Builder

```mach
pub rec Builder {
    lock:     std.sync.mutex.Mutex;
    pending:  ptr;
    result:   ptr;
    busy:     bool;
    seq:      u32;
    runs:     u32;
    closed:   bool;
    f:        RunFn;
    wake:     WakeFn;
    wake_ctx: ptr;
    th:       std.sync.thread.Thread;
    live:     bool;
}
```

the worker thread and the one input/result slot it serves

`lock` guards `pending`, `result`, `busy`, and `closed`. `seq` is the futex
word the worker sleeps on, written under the lock and read without it so a
waiter can compare against a value sampled before locking.

| Field | Type | |
| :--- | :--- | :--- |
| `lock` | `std.sync.mutex.Mutex` | guards the slot |
| `pending` | `ptr` | submitted input awaiting the worker, or nil |
| `result` | `ptr` | finished result awaiting collection, or nil |
| `busy` | `bool` | input is submitted or running and not yet collected |
| `seq` | `u32` | futex word, advanced on submit and on close |
| `runs` | `u32` | futex word, advanced when a run ends, which `wait` sleeps on |
| `closed` | `bool` | no further submissions, and the worker should exit |
| `f` | `RunFn` | the work |
| `wake` | `WakeFn` | called once per finished result |
| `wake_ctx` | `ptr` | opaque context handed to `wake` |
| `th` | `std.sync.thread.Thread` | the worker thread handle |
| `live` | `bool` | whether `th` was spawned and still needs joining |

## Functions

### init

```mach
pub fun init(b: *Builder, f: RunFn, wake: WakeFn, ctx: ptr)
```

construct an idle builder

| Parameter | |
| :--- | :--- |
| `b` | builder to initialize |
| `f` | the work to run per submission |
| `wake` | called on the worker thread once a result is ready |
| `ctx` | opaque context handed to `wake` |

### start

```mach
pub fun start(b: *Builder) bool
```

spawn the worker thread

| Parameter | |
| :--- | :--- |
| `b` | the initialized builder |
| **returns** | true when the thread started |

### submit

```mach
pub fun submit(b: *Builder, input: ptr) bool
```

hand `input` to the worker, transferring ownership

Refused while a build is in flight or a finished result is still waiting to be
collected: the slot holds one build, and a caller that loses this race has a
newer input than the one running, which it re-submits after collecting.

| Parameter | |
| :--- | :--- |
| `b` | the builder |
| `input` | owned input for `f`, untouched by the caller once accepted |
| **returns** | true when accepted |

### take

```mach
pub fun take(b: *Builder) ptr
```

collect a finished result, transferring ownership back

Never blocks. nil means no result is ready, whether or not a build is running.

### wait

```mach
pub fun wait(b: *Builder) ptr
```

collect the result of the build in flight, waiting for it to finish

| Parameter | |
| :--- | :--- |
| `b` | the builder |
| **returns** | the result, owned by the caller as `take` returns it, or nil when no build is in flight or the one that was produced nothing |

### busy

```mach
pub fun busy(b: *Builder) bool
```

whether a build is submitted, running, or finished but uncollected

### close

```mach
pub fun close(b: *Builder)
```

refuse further submissions and wake the worker so it exits

### join

```mach
pub fun join(b: *Builder)
```

close the builder and wait for a build already running to finish

A running build owns its input and is writing into memory it allocated, so
there is nothing to abandon it into: the compiler offers no way to interrupt
an analysis, and returning while it still runs would leave a thread writing
to storage the caller is about to release. The wait is one build.

### dnit

```mach
pub fun dnit(b: *Builder) ptr
```

join the worker and report any uncollected result so the caller can free it

The result is the caller's type, so releasing it is the caller's job. this
only guarantees the worker has stopped first.

