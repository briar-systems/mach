[mach](../README.md) / [compile](README.md) / **cache**

# mach.compile.cache

the persistent object cache. every module the build emits is keyed once per
load, after the load walk and before anything is resolved: its key covers
the build configuration and compiler identity, the module's own source and
embedded files, and the surface of every module it imports, transitively.
an import's surface is its source without any function body, comment or
layout (see compile/surface and key_module), so an edit inside a body or a
comment keys only its own module. what else of another module an object holds
is held to it by the object's record: the instances its module's code
reaches, each under its key (instance_key), and the modules whose offered
bodies its unit read, each under its offer's key (bound_stand), so an edit to
a body rebuilds the objects that took it. a module whose `obj/` object
carries its key and whose record stands is reused: it is not lowered or
compiled, its instances are not typed, and when nothing the build still
compiles imports it, its front end is skipped: its record stands in for its
warnings. only the record of a reused object is read, and the object is read
back when something links it (objects_back).
nothing about a file but its bytes decides anything: every source text load
read is hashed each build, and the digest memo in the cell's `.cache`
directory (compile/cache/memo) keeps only what a text's digest names. an
object is reused only when its bytes hash to what the build that wrote it
recorded (compile/cache/objects)

Source: [`src/compile/cache.mach`](../../../src/compile/cache.mach)

Uses types from [`mach.base.diagnostic`](../base/diagnostic.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.compile.backend`](backend.md), [`mach.compile.cache.compiler`](cache/compiler.md), [`mach.compile.project`](project.md), [`mach.host.output`](../host/output.md), [`mach.lower.testrunner`](../lower/testrunner.md), [`mach.session.module`](../session/module.md), [`mach.session.query`](../session/query.md).

| Type | | |
| :--- | :--- | :--- |
| [`ObjectWrite`](#objectwrite) | `rec` | an object to write |
| [`Took`](#took) | `rec` | what a compiled object took from its lowering and its run, borrowed from its codegen product |

| Functions | |
| :--- | :--- |
| [`configuration`](#configuration) | what every module's key shares: the compiler identity, the configuration bytes the driver captured (target, platform, project identity), the request, the realized dependency closure and the link requirements |
| [`test_object_path`](#test_object_path) | where the build writes module m's test object: `obj/<project>/<module path>.test.<ext>` |
| [`has_test_object`](#has_test_object) | the module gets a test object in this build: a test build, and a module whose source declares a test or a `#[testing]` declaration |
| [`early_restore_enabled`](#early_restore_enabled) | an object is restored from the cache only when no view is named: each view is written as a module compiles, so under any `--emit` view every module compiles |
| [`restored`](#restored) | the module's codegen product is its cached object under the key this load built, whether it is still staged or a query already took it |
| [`staged_restored`](#staged_restored) | restored and still staged, which is what the codegen query publishes |
| [`test_restored`](#test_restored) | the module's test object is its cached object under the key this load built |
| [`test_staged_restored`](#test_staged_restored) | the test object is restored and still staged for the codegen query to publish |
| [`types_instances`](#types_instances) | the build types the instances module `m` asks for: its front end runs, and it lowers one of the module's units, its normal object or its test object, which reads them where no restored object holds them, or the build settles who owns the instances its modules share, which every module's demand decides |
| [`skips_lowering`](#skips_lowering) | the module is restored and nothing needs its lowered ir |
| [`lowered_count`](#lowered_count) | the units the build lowers |
| [`generated_count`](#generated_count) | the units the build generates code for |
| [`frontend_count`](#frontend_count) | the modules the front end still processes |
| [`forget`](#forget) | every key, skip decision and record of the previous load is dropped: the next load keys again, and a project that is not keyed processes every module |
| [`store_written`](#store_written) | store the digests of the objects this build wrote, once they are in place |
| [`object_written`](#object_written) | a completed unit's object reaches its `obj/` file through a sibling temporary, carrying its record, since the object cache reads it back, and the build holds no form of it after: a link reads it back from there (objects_back) |
| [`test_object_written`](#test_object_written) | the same for the module's test object, read out as `<module path>#tests` |
| [`object_write`](#object_write) | the object's bytes, its record in the section the target carries it in, fill `t`, and their digest is left in `w` and noted, with where the record is among them, for what reached `obj/` |
| [`objects_back`](#objects_back) | the objects of the units in the link's order, each read back from the file it was written to when its unit completed, or the cache restored it from, into the slot it left, so a link reads the one form whether the object was made now or restored |
| [`test_objects_back`](#test_objects_back) | the same for the test objects of the emitted modules, in their order |
| [`object_bytes_back`](#object_bytes_back) | the bytes of the object file `from`, which this build wrote or restored |
| [`object_reread`](#object_reread) | `o` replaced by the object the file `from` holds, which the build wrote from it with the sha-256 `digest` |
| [`test_input_key`](#test_input_key) | the query key of a module's test object products and its object key input |
| [`instance_key`](#instance_key) | the key of an instance: the configuration, its symbol and what it reads |
| [`prepare`](#prepare) | once per load, after the load walk and the embedded inputs, before anything is resolved: key every module, read the record of each emitted module's `obj/` object under its key and mark the modules the front end skips |
| [`owners_settled`](#owners_settled) | the build settled who owns the instances its modules share (compile/ownership): each restored object that was not built to those owners is dropped, so the build compiles it, and the rest are recorded as held to them and report the warnings their records hold |
| [`take_staged`](#take_staged) | the staged object goes to the query that publishes it, which holds nothing of it: it is in the file it was restored from until a link reads it back |
| [`collect_tests`](#collect_tests) | a module's tests, from its lowered test unit or from the facts its restored test object carries |
| [`source_table`](#source_table) | the session's files named by path, as a recorded store names them |
| [`publish`](#publish) | a generated object carries its record into `obj/`: its key, its warnings and where they are placed, what it took of other modules and, for a module that declares tests, the symbols it defines, which its test object declares |
| [`publish_test`](#publish_test) | the same for the module's test object, which records only its own back half's warnings: the normal object carries the front end's |
| [`link_stands`](#link_stands) | the link that would write `artifact` need not run, and its recorded diagnostics are reported again into the project's: this build compiled nothing, the link reads no input found by name and its last run read no file a search found, its key and the files that run read beyond its keyed inputs key it as the record of the artifact's path does, and the file there hashes to the digest that record holds |
| [`note_link`](#note_link) | record the link that wrote an artifact under its key and the files it depends on |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `TEST_KEY_BIT` | `u64` | `0x100000000` | a module's test object is keyed in the query database by its stable id and this bit |
| `OBJECT_KEY` | `mach.session.query.Kind` | `query.Kind{...}` | what a module's reused object is, the digest of its bytes, and otherwise the key it is built under, keyed by its stable id and the test bit |

## Types

### ObjectWrite

```mach
pub rec ObjectWrite {
    p:      *mach.compile.project.Project;
    o:      *Object;
    record: *mach.compile.project.Record;
    digest: [32]u8;
}
```

an object to write

| Field | Type | |
| :--- | :--- | :--- |
| `p` | `*mach.compile.project.Project` | the project whose target the object is laid out for |
| `o` | `*Object` | the object |
| `record` | `*mach.compile.project.Record` | the record it carries, nil for none |
| `digest` | `[32]u8` | receives the sha-256 of the bytes written, which a read back is held to |

### Took

```mach
pub rec Took {
    defined: Slice[mach.base.intern.StrId];
    copied:  Slice[mach.base.intern.StrId];
    read:    Slice[u32];
}
```

what a compiled object took from its lowering and its run, borrowed from its codegen product

| Field | Type | |
| :--- | :--- | :--- |
| `defined` | `Slice[mach.base.intern.StrId]` | the symbols it defines, for a module that declares tests, none for a test object |
| `copied` | `Slice[mach.base.intern.StrId]` | the symbols of the instances whose code it holds a copy of |
| `read` | `Slice[u32]` | the modules whose offers its unit read, ascending |

## Functions

### configuration

```mach
pub fun configuration(scratch: *std.allocator.Allocator, p: *mach.compile.project.Project, config: *u8, config_len: usize,
    compiler_id: *mach.compile.cache.compiler.Identity, digest: *[32]u8) err[mach.base.fail.Fail]
```

what every module's key shares: the compiler identity, the configuration
bytes the driver captured (target, platform, project identity), the request,
the realized dependency closure and the link requirements.
a step's output reaches a module only as a file it embeds or a source it
loads, each keyed by its bytes, so no step is part of the configuration

| Parameter | |
| :--- | :--- |
| `scratch` | holds what keying alone needs |
| `p` | the project, loaded |
| `config` | the configuration the driver captured |
| `config_len` | length of `config` |
| `compiler_id` | the identity of the running compiler |
| `digest` | receives the digest |
| **returns** | ok, or why it could not be made |

### test_object_path

```mach
pub fun test_object_path(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry, a: *std.allocator.Allocator) res[str, mach.base.fail.Fail]
```

where the build writes module m's test object: `obj/<project>/<module path>.test.<ext>`

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| `a` | holds the path |
| **returns** | the path, the caller's, or the failure |

### has_test_object

```mach
pub fun has_test_object(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the module gets a test object in this build: a test build, and a module whose
source declares a test or a `#[testing]` declaration

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module, parsed |
| **returns** | true when it does |

### early_restore_enabled

```mach
pub fun early_restore_enabled(p: *mach.compile.project.Project) bool
```

an object is restored from the cache only when no view is named: each view is written as a
module compiles, so under any `--emit` view every module compiles

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | true when one may be |

### restored

```mach
pub fun restored(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the module's codegen product is its cached object under the key this load
built, whether it is still staged or a query already took it

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | true when it is |

### staged_restored

```mach
pub fun staged_restored(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

restored and still staged, which is what the codegen query publishes

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | true when it is |

### test_restored

```mach
pub fun test_restored(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the module's test object is its cached object under the key this load built

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | true when it is |

### test_staged_restored

```mach
pub fun test_staged_restored(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the test object is restored and still staged for the codegen query to publish

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | true when it is |

### types_instances

```mach
pub fun types_instances(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the build types the instances module `m` asks for: its front end runs, and it lowers one of the module's units, its
normal object or its test object, which reads them where no restored object holds them, or the build settles who owns
the instances its modules share, which every module's demand decides

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | true when it does |

### skips_lowering

```mach
pub fun skips_lowering(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) bool
```

the module is restored and nothing needs its lowered ir

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | true when it is |

### lowered_count

```mach
pub fun lowered_count(p: *mach.compile.project.Project) u32
```

the units the build lowers

| Parameter | |
| :--- | :--- |
| `p` | the project, prepared |
| **returns** | how many |

### generated_count

```mach
pub fun generated_count(p: *mach.compile.project.Project) u32
```

the units the build generates code for

| Parameter | |
| :--- | :--- |
| `p` | the project, prepared |
| **returns** | how many |

### frontend_count

```mach
pub fun frontend_count(p: *mach.compile.project.Project) u32
```

the modules the front end still processes

| Parameter | |
| :--- | :--- |
| `p` | the project, prepared |
| **returns** | how many |

### forget

```mach
pub fun forget(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

every key, skip decision and record of the previous load is dropped: the next load
keys again, and a project that is not keyed processes every module

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | ok |

### store_written

```mach
pub fun store_written(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

store the digests of the objects this build wrote, once they are in place

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | ok, also for a build that keeps none, or why they could not be stored |

### object_written

```mach
pub fun object_written(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) err[mach.base.fail.Fail]
```

a completed unit's object reaches its `obj/` file through a sibling temporary, carrying its
record, since the object cache reads it back, and the build holds no form of it after: a link
reads it back from there (objects_back). a module the cache restored is there already, and one
with nowhere to go keeps its object. the time is the write row's, carved out of prepare's

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | ok, or the failure |

### test_object_written

```mach
pub fun test_object_written(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry) err[mach.base.fail.Fail]
```

the same for the module's test object, read out as `<module path>#tests`

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| **returns** | ok, or the failure |

### object_write

```mach
pub fun object_write(w: *ObjectWrite, t: *mach.host.output.Temporary) err[mach.base.fail.Fail]
```

the object's bytes, its record in the section the target carries it in, fill `t`, and their
digest is left in `w` and noted, with where the record is among them, for what reached `obj/`

| Parameter | |
| :--- | :--- |
| `w` | the object |
| `t` | the temporary its bytes fill |
| **returns** | ok, or why it could not be laid out or written |

### objects_back

```mach
pub fun objects_back(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

the objects of the units in the link's order, each read back from the file it was written to
when its unit completed, or the cache restored it from, into the slot it left, so a link reads the
one form whether the object was made now or restored. what the format writes and reads back
otherwise is not the object's and never reaches a link. the units before the first without an
object, which a link refuses, are read, and an object held in memory is left as it is. on more
than one thread the reads run on a crew, and what they make and the failure returned are the
same as reading them in order

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | ok, or the failure |

### test_objects_back

```mach
pub fun test_objects_back(p: *mach.compile.project.Project) err[mach.base.fail.Fail]
```

the same for the test objects of the emitted modules, in their order

| Parameter | |
| :--- | :--- |
| `p` | the project |
| **returns** | ok, or the failure |

### object_bytes_back

```mach
pub fun object_bytes_back(a: *std.allocator.Allocator, from: str, digest: *[32]u8) res[Vector[u8], mach.base.fail.Fail]
```

the bytes of the object file `from`, which this build wrote or restored. two builds of one
target and profile write the same `obj/` files, so another build may have replaced the file
since, and an object of another build must never reach this build's output

| Parameter | |
| :--- | :--- |
| `a` | allocates the bytes, which the caller owns, and a refusal's text |
| `from` | the object file |
| `digest` | the sha-256 of the bytes this build wrote or restored |
| **returns** | the bytes, err when the file cannot be read or holds any others |

### object_reread

```mach
pub fun object_reread(p: *mach.compile.project.Project, o: *Object, from: str, digest: *[32]u8) err[mach.base.fail.Fail]
```

`o` replaced by the object the file `from` holds, which the build wrote from it with the
sha-256 `digest`

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `o` | the object, emptied when it was written |
| `from` | the file it was written to |
| `digest` | the sha-256 of the bytes written |
| **returns** | ok, or the failure, a file that holds other bytes among them |

### test_input_key

```mach
pub fun test_input_key(m: *mach.compile.project.ModuleEntry) u64
```

the query key of a module's test object products and its object key input

| Parameter | |
| :--- | :--- |
| `m` | the module |
| **returns** | its stable id with TEST_KEY_BIT |

### instance_key

```mach
pub fun instance_key(p: *mach.compile.project.Project, name: mach.base.intern.StrId, reads: *mach.session.module.ModuleId, count: usize, out: *[32]u8) res[bool, mach.base.fail.Fail]
```

the key of an instance: the configuration, its symbol and what it reads. an object holding a
copy of it lists it under it. false when a module it reads is not keyed

| Parameter | |
| :--- | :--- |
| `p` | the project, its modules keyed |
| `name` | the instance's symbol |
| `reads` | the modules it reads, its declaring module first |
| `count` | how many |
| `out` | receives the key |
| **returns** | whether it has one, err only when the key is refused |

### prepare

```mach
pub fun prepare(p: *mach.compile.project.Project, config: *u8, config_len: usize, shares: bool) err[mach.base.fail.Fail]
```

once per load, after the load walk and the embedded inputs, before anything
is resolved: key every module, read the record of each emitted module's
`obj/` object under its key and mark the modules the front end skips. config is the
captured configuration identity. its items are reported under the readout
phase CACHE

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `config` | the captured configuration identity |
| `config_len` | length of `config` |
| `shares` | the build's objects share instances (ownership.applies), so one that compiles anything settles their owners before it holds the restored objects to them (owners_settled) |
| **returns** | ok, or the failure |

### owners_settled

```mach
pub fun owners_settled(p: *mach.compile.project.Project, owners: *[32]u8) err[mach.base.fail.Fail]
```

the build settled who owns the instances its modules share (compile/ownership): each restored object that was not
built to those owners is dropped, so the build compiles it, and the rest are recorded as held to them and report the
warnings their records hold

| Parameter | |
| :--- | :--- |
| `p` | the project, between query operations |
| `owners` | the digest of the owners settled |
| **returns** | ok, or the failure |

### take_staged

```mach
pub fun take_staged(b: *mach.compile.project.Built) bool
```

the staged object goes to the query that publishes it, which holds nothing of it: it is in the file
it was restored from until a link reads it back

| Parameter | |
| :--- | :--- |
| `b` | the object |
| **returns** | whether it was staged |

### collect_tests

```mach
pub fun collect_tests(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry, mid: u32, c: *mach.lower.testrunner.Collected) err[mach.base.fail.Fail]
```

a module's tests, from its lowered test unit or from the facts its restored test object carries

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module, its test object compiled or restored |
| `mid` | its module number |
| `c` | receives the tests |
| **returns** | ok, or the allocator's refusal |

### source_table

```mach
pub fun source_table(p: *mach.compile.project.Project) mach.base.diagnostic.SourceTable
```

the session's files named by path, as a recorded store names them

| Parameter | |
| :--- | :--- |
| `p` | the project, which outlives the table |
| **returns** | the table |

### publish

```mach
pub fun publish(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry, o: *Object, took: *Took, object: mach.session.query.QueryKey) err[mach.base.fail.Fail]
```

a generated object carries its record into `obj/`: its key, its warnings and where they are
placed, what it took of other modules and, for a module that declares tests, the symbols it
defines, which its test object declares

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| `o` | its object, not yet written |
| `took` | what it took from its lowering and its run |
| `object` | its codegen product's key, whose warnings the record carries |
| **returns** | ok with the record waiting on the module until the object is written, or nothing to do for a module that is restored or not keyed, or why the record could not be made |

### publish_test

```mach
pub fun publish_test(p: *mach.compile.project.Project, m: *mach.compile.project.ModuleEntry, o: *Object, took: *Took, object: mach.session.query.QueryKey) err[mach.base.fail.Fail]
```

the same for the module's test object, which records only its own back half's warnings:
the normal object carries the front end's

| Parameter | |
| :--- | :--- |
| `p` | the project |
| `m` | the module |
| `o` | its test object, not yet written |
| `took` | what it took from its lowering and its run |
| `object` | its codegen product's key, whose warnings the record carries |
| **returns** | as publish |

### link_stands

```mach
pub fun link_stands(p: *mach.compile.project.Project, artifact: str) res[bool, mach.base.fail.Fail]
```

the link that would write `artifact` need not run, and its recorded diagnostics are reported
again into the project's: this build compiled nothing, the link reads
no input found by name and its last run read no file a search found, its key and the files that
run read beyond its keyed inputs key it as the record of the artifact's path does, and the file
there hashes to the digest that record holds. every file is read and hashed every time, never
trusted from its metadata

| Parameter | |
| :--- | :--- |
| `p` | the project being linked |
| `artifact` | the path the link would write |
| **returns** | whether the link stands, its diagnostics then reported |

### note_link

```mach
pub fun note_link(p: *mach.compile.project.Project, artifact: str, digest: *[32]u8, read: *mach.compile.backend.LinkRead,
    reports: *mach.base.diagnostic.DiagnosticStore) err[mach.base.fail.Fail]
```

record the link that wrote an artifact under its key and the files it depends on

a later build that compiles nothing, keys its link the same and finds those files holding the
same bytes leaves the artifact as it is. a link that read a file a search found is recorded as
one that always runs

| Parameter | |
| :--- | :--- |
| `p` | the project the artifact was linked for |
| `artifact` | the artifact's path |
| `digest` | the sha-256 of the bytes the link wrote |
| `read` | what the link read beyond its keyed inputs |
| `reports` | the diagnostics it reported |
| **returns** | ok once the record is stored, or when the link has no key or the build keeps no records, or why it could not be stored |

