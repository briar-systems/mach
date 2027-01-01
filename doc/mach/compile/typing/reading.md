[mach](../../README.md) / [compile](../README.md) / [typing](README.md) / **reading**

# mach.compile.typing.reading

what one typing job reads of products, and how the owner publishes the product the job made

a job reads each product through the views the owner gathered before any ran, and logs it. it can
compute none. once every job is over the owner replays the log onto the job's own product, which then
depends on what it would have had the owner computed it

Source: [`src/compile/typing/reading.mach`](../../../../src/compile/typing/reading.mach)

Uses types from [`mach.base.fail`](../../base/fail.md), [`mach.compile.project`](../project.md), [`mach.session.query`](../../session/query.md).

| Type | | |
| :--- | :--- | :--- |
| [`Reading`](#reading) | `rec` | the reads of one job |

| Functions | |
| :--- | :--- |
| [`make`](#make) | starts the reads of a job |
| [`dnit`](#dnit) | release the lists of what a job read |
| [`views_gather`](#views_gather) | every product a job may read added to `views`, each acquired in this operation |
| [`late_note`](#late_note) | has the job depend on a product its views do not hold |
| [`record`](#record) | has the product a job made depend on all the job read, on the owner |

---

## Types

### Reading

```mach
pub rec Reading {
    p:     *mach.compile.project.Project;
    views: *mach.session.query.Views;
    log:   mach.session.query.ReadLog;
    late:  Vector[mach.session.query.QueryKey];
    reads: mach.session.query.Reads;
}
```

the reads of one job. `reads` points into it, so it never moves

| Field | Type | |
| :--- | :--- | :--- |
| `p` | `*mach.compile.project.Project` | the project |
| `views` | `*mach.session.query.Views` | the products a job may read |
| `log` | `mach.session.query.ReadLog` | the products it read, in order |
| `late` | `Vector[mach.session.query.QueryKey]` | the products it depends on that the views do not hold: one another job made, and one this operation rejected |
| `reads` | `mach.session.query.Reads` | reads through `views` |

## Functions

### make

```mach
pub fun make(r: *Reading, p: *mach.compile.project.Project, views: *mach.session.query.Views, a: *std.allocator.Allocator)
```

starts the reads of a job

| Parameter | |
| :--- | :--- |
| `r` | where they are kept |
| `p` | the project |
| `views` | the products the job may read |
| `a` | what they are listed in, which any thread may use |

### dnit

```mach
pub fun dnit(r: *Reading)
```

release the lists of what a job read

| Parameter | |
| :--- | :--- |
| `r` | the reads |

### views_gather

```mach
pub fun views_gather(p: *mach.compile.project.Project, views: *mach.session.query.Views) err[mach.base.fail.Fail]
```

every product a job may read added to `views`, each acquired in this operation

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `views` | the views |
| **returns** | ok, or the refused allocation |

### late_note

```mach
pub fun late_note(r: *Reading, kind: *mach.session.query.Kind, key: u64) err[mach.base.fail.Fail]
```

has the job depend on a product its views do not hold

| Parameter | |
| :--- | :--- |
| `r` | the reads |
| `kind` | the product's row |
| `key` | its key |
| **returns** | ok, or the refused allocation |

### record

```mach
pub fun record(r: *Reading, prepared: mach.session.query.PreparedQuery) err[mach.base.fail.Fail]
```

has the product a job made depend on all the job read, on the owner. a rejected one among it rejects the
product, which its completion answers

| Parameter | |
| :--- | :--- |
| `r` | the job's reads |
| `prepared` | the product, pending |
| **returns** | ok, or the failure of the operation |

