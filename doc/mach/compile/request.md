[mach](../README.md) / [compile](README.md) / **request**

# mach.compile.request

a build request: what one build is asked to do, from its profile and the command line

`compose` takes the selected profile's levers and sets the command line's overrides over
them, and `semantic_hash` digests the fields that decide what the build produces.

Source: [`src/compile/request.mach`](../../../src/compile/request.mach)

Uses types from [`mach.base.diagnostic.kind`](../base/diagnostic/kind.md), [`mach.base.fail`](../base/fail.md), [`mach.base.intern`](../base/intern.md), [`mach.base.source`](../base/source.md), [`mach.compile.view`](view.md), [`mach.manifest.model`](../manifest/model.md), [`mach.target.facts`](../target/facts.md).

| Type | | |
| :--- | :--- | :--- |
| [`Lever`](#lever) | `def` | a binary profile lever as the command line sets it |
| [`Overrides`](#overrides) | `rec` | what a build-shaped command sets over the profile it builds, already typed |
| [`BuildGoal`](#buildgoal) | `def` | what a build makes of its cells |
| [`LinkToken`](#linktoken) | `rec` | a `-l` value or path operand the build plan links |
| [`Places`](#places) | `rec` | where a build cell writes what its build keeps, borrowed from the cell's plan |
| [`BuildRequest`](#buildrequest) | `rec` | what a host asks of one build: the cell, what it makes of it and how, composed from the manifest and the command line |

| Functions | |
| :--- | :--- |
| [`overrides_init`](#overrides_init) | no override: the profile decides everything, with empty name lists and link inputs growable through `a` |
| [`defaults`](#defaults) | a request with every field at its built-in default: an unoptimized artifact build of no cell |
| [`test_goal`](#test_goal) | whether a goal compiles the tests, to run them or to list them |
| [`goal_name`](#goal_name) | the name a catalogued goal is displayed by |
| [`goal_verb`](#goal_verb) | the verb a catalogued goal's unit is announced with |
| [`validate`](#validate) | refuse a request whose goal or simd mode is outside its catalog |
| [`shows_warnings`](#shows_warnings) | whether a build shows the warnings of a package, the project being built where `root` holds and a dependency otherwise: its own always, a dependency's only under `--dep-warnings` |
| [`is_release`](#is_release) | whether the request optimizes |
| [`compose`](#compose) | the request for a build of `m`: the selected profile's levers with the command line's over them |
| [`target_checks`](#target_checks) | the run-time checks of request `r` on the target whose facts are `f`: those the build states, and where it states none exactly when it does not optimise and the target can trap |
| [`work_apply`](#work_apply) | `work`, a `-w` value, in place of the root manifest `m`'s `[project].work`: a canonical path inside the project root, taken as written |
| [`for_cell`](#for_cell) | a copy of `base` aimed at one build cell |
| [`workers`](#workers) | the workers a run uses: the `--threads` count, or the host's processor count when none was given |
| [`semantic_hash`](#semantic_hash) | the sha-256 of the request fields that decide what the build produces |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LEVER_PROFILE` | `Lever` | `0` | neither `--key` nor `--no-key` was given: the profile decides |
| `LEVER_ON` | `Lever` | `1` | `--key` |
| `LEVER_OFF` | `Lever` | `2` | `--no-key` |
| `GOAL_ARTIFACT` | `BuildGoal` | `0` | the finished artifact of the unit's kind: an executable, a static archive or a shared library |
| `GOAL_OBJECTS` | `BuildGoal` | `1` | the modules' objects, linked into nothing |
| `GOAL_TESTS` | `BuildGoal` | `2` | the test executable, for a run of the tests |
| `GOAL_TEST_LIST` | `BuildGoal` | `3` | the names of the tests, none of them run |
| `GOAL_CHECK` | `BuildGoal` | `4` | `mach check`: load, resolve and check the selected artifacts' reachable source through the frontend and stop |
| `PARALLEL` | `bool` | `capability.HAS_THREADS` | whether a run can have more than one worker: the host has threads to give them |
| `HASH_SIZE` | `usize` | `32` | the bytes of a request's hash |

## Types

### Lever

```mach
pub def Lever: u8
```

a binary profile lever as the command line sets it

### Overrides

```mach
pub rec Overrides {
    output:         *u8;
    work:           *u8;
    views:          mach.compile.view.Set;
    verify:         bool;
    passes:         bool;
    dep_warnings:   bool;
    optimize:       Lever;
    debug:          Lever;
    checks:         Lever;
    threads:        u32;
    include_deps:   bool;
    no_cache:       bool;
    declassified:   bool;
    link_tokens:    Vector[*u8];
    lib_dirs:       Vector[*u8];
    framework_dirs: Vector[*u8];
}
```

what a build-shaped command sets over the profile it builds, already typed.
a lever or value left unset leaves the profile's

| Field | Type | |
| :--- | :--- | :--- |
| `output` | `*u8` | the `-o` path, nil when absent |
| `work` | `*u8` | the `-w` work directory, nil when absent |
| `views` | `mach.compile.view.Set` | the views of each unit `--emit` names, written beside its object |
| `optimize` | `Lever` | whether to optimize, or LEVER_PROFILE |
| `debug` | `Lever` | whether to emit debug information, or LEVER_PROFILE |
| `checks` | `Lever` | whether the run-time checks are on, or LEVER_PROFILE |
| `threads` | `u32` | the worker count, 0 for the host's |

### BuildGoal

```mach
pub def BuildGoal: u8
```

what a build makes of its cells

### LinkToken

```mach
pub rec LinkToken {
    text: str;
}
```

a `-l` value or path operand the build plan links

### Places

```mach
pub rec Places {
    out:     str;
    objects: str;
    cache:   str;
}
```

where a build cell writes what its build keeps, borrowed from the cell's plan. a request no plan
made, as an analysis's, names none of them and keeps nothing

| Field | Type | |
| :--- | :--- | :--- |
| `out` | `str` | the expanded `[project].work`, beneath which the build owns the layout, nil for none |
| `objects` | `str` | where each module's object is written and the object cache reads it back, nil for none |
| `cache` | `str` | the compiler-only state, `<out>/.cache`, nil for none |

### BuildRequest

```mach
pub rec BuildRequest {
    project_root: str;
    owner:        str;

    target:   str;
    profile:  str;
    artifact: str;

    goal: BuildGoal;

    # whether mirl optimises, and the passes the profile turns on or off one by one
    optimise: Optimise;
    # the command line changed a lever of the selected profile, or a `--set` wrote
    # a key of it, so a build that publishes artifacts must say where:
    # presentation only, no part of any hash
    overrides: bool;
    debug:     bool;
    # whether mach and mirl run their verifiers: opt-in, and part of the request hash, so a build that
    # verifies reuses only an object that was verified when it was compiled
    verify: bool;
    # whether mirl reports each optimisation pass that changed each function: presentation only, no part of any
    # hash, and a build that reports compiles every module, as a cached object holds no report
    passes: bool;
    # whether the linker may relax the code, which mirl's relax build option states
    linker_relax: bool;
    # whether the image keeps its symbol table, an executable its section header table, and
    # the image its unwind tables, which the link states
    symbols:  bool;
    sections: bool;
    # where the stated `sections` is written, the zero place for `--set` or none
    sections_at: mach.base.source.Location;
    unwind:      bool;
    # the float relaxations the profile's `relax` permits, which mirl's floats build option states
    floats: mirl.ir.relaxation.Relaxations;
    # the artifact's declared subsystem, none for the host's
    subsystem: opt[*mink.catalog.subsystem.Subsystem];
    simd:      mach.manifest.model.SimdMode;
    # how far the link folds identical code: the profile's `fold`, else `safe` for a build that
    # optimises and `none` for one that does not
    fold: *mink.link.options.Folding;
    # the run-time checks the profile or a lever states, none where nothing does
    checks_stated: opt[bool];
    # where the stated `checks` is written, the zero place for a lever, `--set` or none
    checks_at: mach.base.source.Location;
    # whether the selected target gets the run-time checks, set only by `target_checks`
    checks: bool;
    # the warning kinds the profile silences: presentation only, so no part of the request hash
    allow: mach.base.diagnostic.kind.KindSet;
    # the build shows its dependencies' warnings too, each under that dependency's own `allow`:
    # presentation only, so no part of the request hash
    dep_warnings: bool;
    threads:      u32;

    # the views of each unit written beside its object (compile/view)
    views: mach.compile.view.Set;
    out:   str;
    # where the cell writes what the build keeps, no part of the request hash
    places: Places;
    # `-w`, the root manifest's work directory in place of its `[project].work`.
    # "" for none
    work: str;

    link_tokens:    Vector[LinkToken];
    lib_dirs:       Vector[str];
    framework_dirs: Vector[str];

    include_deps: bool;
    no_cache:     bool;
    object_cache: bool;
    # a test run's selection: the tests whose qualified name contains it, all when empty.
    # it shapes the dispatcher and never an object
    test_filter: str;
    # a check lists the source's declassifications: presentation only, so no part of the request hash
    declassified: bool;
    # MACH_CONVENTION_REPORT is set, so the build shows its `convention.address` notes: presentation only,
    # so no part of the request hash
    convention_audit: bool;
}
```

what a host asks of one build: the cell, what it makes of it and how, composed from the manifest
and the command line. a phase reads what the build is from here and the manifest alone

| Field | Type | |
| :--- | :--- | :--- |
| `owner` | `str` | "" for a cell of the root manifest, or the id of the closure dependency whose export library requires the cell. `target` and `artifact` then name that dependency's declarations |

## Functions

### overrides_init

```mach
pub fun overrides_init(a: *std.allocator.Allocator) Overrides
```

no override: the profile decides everything, with empty name lists and link
inputs growable through `a`

### defaults

```mach
pub fun defaults() BuildRequest
```

a request with every field at its built-in default: an unoptimized artifact build of no cell

| Parameter | |
| :--- | :--- |
| **returns** | the request, its link token and library directory lists empty with no allocator |

### test_goal

```mach
pub fun test_goal(g: BuildGoal) bool
```

whether a goal compiles the tests, to run them or to list them

| Parameter | |
| :--- | :--- |
| `g` | the goal |
| **returns** | true for GOAL_TESTS and GOAL_TEST_LIST |

### goal_name

```mach
pub fun goal_name(goal: BuildGoal) str
```

the name a catalogued goal is displayed by

### goal_verb

```mach
pub fun goal_verb(goal: BuildGoal) str
```

the verb a catalogued goal's unit is announced with

### validate

```mach
pub fun validate(a: *std.allocator.Allocator, r: *BuildRequest) err[mach.base.fail.Fail]
```

refuse a request whose goal or simd mode is outside its catalog

| Parameter | |
| :--- | :--- |
| `a` | allocator for the refusal's message |
| `r` | the request to check |
| **returns** | ok, or the refusal naming the catalog and the value |

### shows_warnings

```mach
pub fun shows_warnings(r: *BuildRequest, root: bool) bool
```

whether a build shows the warnings of a package, the project being built where `root` holds
and a dependency otherwise: its own always, a dependency's only under `--dep-warnings`. the one
statement of the rule, which the store's governance and every pass whose only product is a
warning read through the module registry

### is_release

```mach
pub fun is_release(r: *BuildRequest) bool
```

whether the request optimizes

| Parameter | |
| :--- | :--- |
| `r` | the request |
| **returns** | true when its optimisation setting is on |

### compose

```mach
pub fun compose(a: *std.allocator.Allocator, itn: *mach.base.intern.Interner, m: *mach.manifest.model.Manifest,
    o: *Overrides, root: str, goal: BuildGoal, profile: str) res[BuildRequest, mach.base.fail.Fail]
```

the request for a build of `m`: the selected profile's levers with the command line's over them

| Parameter | |
| :--- | :--- |
| `a` | allocator for refusals and the request's link token and library directory lists |
| `itn` | interner holding the manifest's names |
| `m` | the root manifest, every profile of which is checked |
| `o` | what the command line sets over the profile |
| `root` | the project root |
| `goal` | what the build is asked to produce |
| `profile` | the profile to select, "" for the manifest's default |
| **returns** | the request, its lists owned through `a` and its strings borrowed from `o`, or the refusal of the goal, the profile, a profile's `relax` list or an allocation |

### target_checks

```mach
pub fun target_checks(r: *BuildRequest, f: *mach.target.facts.Facts) err[mach.base.fail.Fail]
```

the run-time checks of request `r` on the target whose facts are `f`: those the build states,
and where it states none exactly when it does not optimise and the target can trap. a check
that fails runs the target's trap, so a target with no trap that ends execution takes
none, and a build stating them for it is refused where it states them

| Parameter | |
| :--- | :--- |
| `r` | the request, whose `checks` is set |
| `f` | the selected target's facts |
| **returns** | ok, or the refusal of checks stated for a target that cannot trap |

### work_apply

```mach
pub fun work_apply(itn: *mach.base.intern.Interner, work: str, m: *mach.manifest.model.Manifest) err[mach.base.fail.Fail]
```

`work`, a `-w` value, in place of the root manifest `m`'s `[project].work`: a
canonical path inside the project root, taken as written

### for_cell

```mach
pub fun for_cell(base: *BuildRequest, owner: str, target: str, artifact: str,
    subsystem: opt[*mink.catalog.subsystem.Subsystem], goal: BuildGoal) BuildRequest
```

a copy of `base` aimed at one build cell

| Parameter | |
| :--- | :--- |
| `base` | the composed request |
| `owner` | "" for a cell of the root manifest, or the dependency whose export library requires it |
| `target` | the cell's target name |
| `artifact` | the cell's artifact name |
| `subsystem` | the artifact's declared subsystem, none for the host's |
| `goal` | the cell's goal |
| **returns** | the copy, sharing every list and string with `base` |

### workers

```mach
pub fun workers(asked: u32) u32
```

the workers a run uses: the `--threads` count, or the host's processor count when none was given.
a host with no threads runs one, and a count above one is refused there where it is parsed

| Parameter | |
| :--- | :--- |
| `asked` | the count, 0 when none was given |
| **returns** | at least 1 |

### semantic_hash

```mach
pub fun semantic_hash(a: *std.allocator.Allocator, r: *BuildRequest, digest: *u8) err[mach.base.fail.Fail]
```

the sha-256 of the request fields that decide what the build produces

| Parameter | |
| :--- | :--- |
| `a` | allocator for the hashed bytes and any refusal |
| `r` | the request, validated first |
| `digest` | where the HASH_SIZE bytes of the digest go |
| **returns** | ok, or the refusal of validation or of writing the fields |

