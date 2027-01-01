[mach](../README.md) / [compile](README.md) / **jobs**

# mach.compile.jobs

jobs that type over the session's frozen stores, on the crew's threads or the owner's

the session's type table and interner freeze while jobs run. each job types in a layer of its own
(mach.compile.layer), so which thread runs it, and when, is no part of what it makes. the owner merges
the layers into the session's tables in the jobs' order, whatever order they finish in, so an id
depends on the sources alone. a job whose layer held something new then rewrites what it left to the
ids the merge gave, back on a thread

a job may read what another left, in that job's layer. it starts once those it waits for are over,
and what it reads is rewritten only once every job waiting for it is over

Source: [`src/compile/jobs.mach`](../../../src/compile/jobs.mach)

Uses types from [`mach.base.fail`](../base/fail.md), [`mach.compile.layer`](layer.md), [`mach.compile.project`](project.md), [`mach.type.query.extent`](../type/query/extent.md), [`mach.type.remap`](../type/remap.md).

| Type | | |
| :--- | :--- | :--- |
| [`Job`](#job) | `rec` | one job |
| [`Watch`](#watch) | `rec` | who hears of each job that is over, on the owner's thread |

| Functions | |
| :--- | :--- |
| [`job_make`](#job_make) | a job that waits for none |
| [`job_dnit`](#job_dnit) | release a job, which no run holds |
| [`job_wait`](#job_wait) | has the job at `at` wait for the one at `on`, which comes before it |
| [`run`](#run) | run `count` jobs to their end and merge what they made into the session's stores |

---

## Types

### Job

```mach
pub rec Job {
    ctx:     ptr;
    work:    fun(*Job);
    rewrite: fun(*Job) err[mach.base.fail.Fail];
    weight:  u64;
    diags:   ptr;
    reads:   Vector[u32];
    waiters: Vector[u32];
    waits:   u32;
    layer:   *mach.compile.layer.Layer;
    laying:  *mach.type.query.extent.Laying;
    remap:   mach.type.remap.Remap;
    failure: err[mach.base.fail.Fail];
    over:    bool;
    merged:  bool;
    readers: u32;
    due:     u64;
    run:     *Run;
}
```

one job

`work` types, and `rewrite` takes what it left to the session's ids. either may run on any thread, and
neither is told of the other jobs: a failure is kept where the job's owner finds it

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | its owner's record of it |
| `work` | `fun(*Job)` | does the job in the stores `layer` holds |
| `rewrite` | `fun(*Job) err[mach.base.fail.Fail]` | rewrites through `remap` what the job left, called only when its layer held something new |
| `weight` | `u64` | about how long it takes, in any unit its siblings share |
| `diags` | `ptr` | the diagnostic store it reports into, nil for none |
| `reads` | `Vector[u32]` | the jobs whose leavings it reads, by index, which it waits for |
| `waiters` | `Vector[u32]` | the jobs that read what it leaves |
| `waits` | `u32` | how many of `reads` are not over yet |
| `layer` | `*mach.compile.layer.Layer` | what it types in, nil before it starts and once nothing reads it |
| `laying` | `*mach.type.query.extent.Laying` | how types are laid out, while it runs |
| `remap` | `mach.type.remap.Remap` | where its layer's ids landed, held from the merge until what it left is rewritten |
| `failure` | `err[mach.base.fail.Fail]` | the failure to make or rewrite its layer, which is the run's |
| `over` | `bool` | `work` returned |
| `merged` | `bool` | its layer is merged |
| `readers` | `u32` | how many of its waiters are not over yet |
| `due` | `u64` | about how long it and the longest chain of jobs waiting for it take |

### Watch

```mach
pub rec Watch {
    ctx:  ptr;
    told: fun(ptr, *Job);
}
```

who hears of each job that is over, on the owner's thread

| Field | Type | |
| :--- | :--- | :--- |
| `ctx` | `ptr` | passed to `told` |
| `told` | `fun(ptr, *Job)` | told the job. nil hears nothing |

## Functions

### job_make

```mach
pub fun job_make(a: *std.allocator.Allocator, ctx: ptr, work: fun(*Job), rewrite: fun(*Job) err[mach.base.fail.Fail], weight: u64) Job
```

a job that waits for none

| Parameter | |
| :--- | :--- |
| `a` | what the list of its waiters is held in |
| `ctx` | its owner's record of it |
| `work` | does the job |
| `rewrite` | takes what it left to the session's ids |
| `weight` | about how long it takes |
| **returns** | the job, released with `job_dnit` |

### job_dnit

```mach
pub fun job_dnit(j: *Job)
```

release a job, which no run holds

| Parameter | |
| :--- | :--- |
| `j` | the job |

### job_wait

```mach
pub fun job_wait(jobs: *Job, at: u32, on: u32) err[mach.base.fail.Fail]
```

has the job at `at` wait for the one at `on`, which comes before it

| Parameter | |
| :--- | :--- |
| `jobs` | the jobs |
| `at` | the one that waits |
| `on` | the one it reads, named to it once |
| **returns** | ok, or the refused allocation |

### run

```mach
pub fun run(p: *mach.compile.project.Project, jobs: *Job, count: u32, watch: Watch) err[mach.base.fail.Fail]
```

run `count` jobs to their end and merge what they made into the session's stores. no job fails the
run: what one could not do is in its owner's record

| Parameter | |
| :--- | :--- |
| `p` | the project, in an open operation with no codegen pass under way |
| `jobs` | the jobs, each after every one it waits for, which do not move. their layers merge in this order |
| `count` | how many |
| `watch` | hears of each job as it ends |
| **returns** | ok, every result naming the session's ids, or the failure of a store, after which results are only released |

